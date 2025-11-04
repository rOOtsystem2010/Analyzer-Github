# src/analysis/threat_model.py
import os
from loguru import logger
from src.utils.llm_client import llm_client

class ThreatModel:
    """
    Analyzes the project to generate an initial threat model.
    """
    def generate(self, repo_path: str) -> str:
        """
        Analyzes key project files (like README, requirements) to generate a threat model.
        """
        logger.info("Starting threat model generation...")
        
        readme_content = self._read_file(repo_path, "README.md")
        requirements_content = self._read_file(repo_path, "requirements.txt")
        
        prompt = f"""
        Based on the following project information, generate a high-level security threat model.
        Identify key assets, potential entry points for attackers, and primary security goals.
        Keep it concise and structured.

        Project README:
        ---
        {readme_content}
        ---

        Project Dependencies:
        ---
        {requirements_content}
        ---
        """
        
        system_role = "You are a senior security architect tasked with creating a threat model for a new software project."
        threat_model = llm_client.get_completion(prompt, system_role)
        
        if threat_model:
            logger.info("Successfully generated threat model.")
            return threat_model
        else:
            logger.error("Failed to generate threat model.")
            return "Could not generate threat model."

    def _read_file(self, repo_path: str, filename: str) -> str:
        """Reads a file's content if it exists."""
        file_path = os.path.join(repo_path, filename)
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        return "File not found."