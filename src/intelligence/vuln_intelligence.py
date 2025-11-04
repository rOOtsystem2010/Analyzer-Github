# src/intelligence/vuln_intelligence.py
import requests
import json
import re
from loguru import logger
from config.settings import settings
from src.utils.llm_client import llm_client

class VulnerabilityIntelligence:
    """
    Checks discovered vulnerabilities against known databases like NVD.
    """
    def __init__(self):
        self.nvd_api_key = settings.nvd_api_key
        self.nvd_url = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    def _extract_details(self, finding_text: str) -> dict:
        """
        Uses LLM to extract structured data from the finding, with robust JSON parsing.
        """
        prompt = f"""
        From the following vulnerability report, extract the key information as a JSON object.
        The JSON should have these keys: "library", "type", "components", "keywords".
        If a piece of information is not available, use null.
        Your entire response must be a single valid JSON object. Do not include any text before or after the JSON.

        Vulnerability Report:
        ---
        {finding_text}
        ---

        Example JSON output:
        {{
            "library": "PyYAML",
            "type": "Insecure Deserialization",
            "components": ["CUnsafeLoader"],
            "keywords": ["unsafe loader", "yaml.load"]
        }}
        """
        system_role = "You are an expert in information extraction and vulnerability analysis. Output only valid JSON."
        response = llm_client.get_completion(prompt, system_role)
        
        if not response:
            logger.warning("LLM returned an empty response for detail extraction.")
            return {}

        # Robustly find a JSON object in the response
        try:
            # Use regex to find the first JSON object in the string
            match = re.search(r'\{.*?\}', response, re.DOTALL)
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
        except (json.JSONDecodeError, AttributeError) as e:
            logger.error(f"Failed to parse LLM response as JSON even with regex. Error: {e}")
            logger.warning(f"LLM Response was: {response[:200]}...") # Log a snippet for debugging
            
        return {}

    def check_nvd(self, details: dict) -> dict:
        """Queries the NVD database for related CVEs."""
        if not self.nvd_api_key or not details.get("keywords"):
            return {"status": "No API key or no keywords to search."}

        # Create a search string from keywords
        search_term = " ".join(details.get("keywords", []))
        if details.get("library"):
            search_term = f"{details.get('library')} {search_term}"
        
        params = {
            'apiKey': self.nvd_api_key,
            'keywordSearch': search_term
        }
        
        try:
            logger.info(f"Querying NVD for: {search_term}")
            response = requests.get(self.nvd_url, params=params, timeout=20)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('totalResults', 0) > 0:
                # Get the most relevant CVE
                cve_item = data['vulnerabilities'][0]['cve']
                return {
                    "status": "Known Vulnerability",
                    "cve_id": cve_item['id'],
                    "description": cve_item['descriptions'][0]['value'],
                    "severity": self._get_severity(cve_item),
                    "published": cve_item['published'],
                    "last_modified": cve_item['lastModified']
                }
            else:
                return {"status": "Potential New Vulnerability"}
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to query NVD API: {e}")
            return {"status": "API Error"}
        except Exception as e:
            logger.error(f"An error occurred during NVD check: {e}")
            return {"status": "Processing Error"}

    def _get_severity(self, cve_item: dict) -> str:
        """Extracts the highest severity from the CVE item."""
        try:
            if 'cvssMetricV31' in cve_item['metrics']:
                return cve_item['metrics']['cvssMetricV31'][0]['cvssData']['baseSeverity']
            if 'cvssMetricV30' in cve_item['metrics']:
                return cve_item['metrics']['cvssMetricV30'][0]['cvssData']['baseSeverity']
            if 'cvssMetricV2' in cve_item['metrics']:
                severity_score = cve_item['metrics']['cvssMetricV2'][0]['cvssV2']['baseScore']
                if severity_score >= 7.0:
                    return "HIGH"
                elif severity_score >= 4.0:
                    return "MEDIUM"
                else:
                    return "LOW"
        except (KeyError, IndexError):
            pass
        return "UNKNOWN"

# Create a single instance
vuln_intel = VulnerabilityIntelligence()