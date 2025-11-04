# app.py
import streamlit as st
import sys
import os
import json
import pandas as pd
from datetime import datetime
import tempfile
import shlex
import subprocess
from pathlib import Path

# --- Page Configuration ---
st.set_page_config(
    page_title="🛡️ Vulnerability Detection System",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Data Storage ---
DATA_FILE = "scan_results.json"

def load_data():
    """Loads previously saved scan results."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='-') as f:
            return json.load(f)
    return pd.DataFrame()

def save_data(data: list):
    """Saves scan results to a JSON file."""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

# --- Main App Logic ---
def run_scan(repo_url: str):
    """Runs the full vulnerability scan process."""
    st.session_state['last_scan_url'] = repo_url
    
    with st.spinner("🔍 Cloning Repository..."):
        repo_manager = RepositoryManager()
        repo_path = repo_manager.clone_or_pull(repo_url)
        if not repo_path:
            st.error("❌ Failed to clone repository. Please check the URL and your network connection.")
            return

    with st.spinner("🧠 Generating Threat Model..."):
        threat_model = ThreatModel()
        threat_model = threat_model.generate(repo_path)
        st.session_state['threat_model'] = threat_model
    
    with st.spinner("🔍 Scanning for Vulnerabilities..."):
        vulnerability_detector = VulnerabilityDetector()
        vulnerabilities = vulnerability_detector.scan(repo_path, threat_model)
        
        if not vulnerabilities:
            st.success("✅ No security vulnerabilities were found.")
            return []
        
        enriched_vulnerabilities = []
        with st.spinner("🔍 Enriching with Intelligence & Validation..."):
            for vuln in vulnerabilities:
                # Intelligence Check
                details = vuln_intel._extract_details(vuln['findings'])
                intel = vuln_intel.check_nvd(details)
                
                # Sandbox Validation
                validation_result = {}
                finding_text_lower = vuln['findings'].lower()
                if "arbitrary code execution" in finding_text or "eval(" in finding_text or "exec(" in finding_text:
                    validation_result = sandbox_manager.validate_rce(vuln)
                elif "server-side request forgery" in finding_text or "ssrf" in finding_text or "fetch(" in finding_text:
                    validation_result = sandbox_manager.validate_ssrf(vuln)
                
                # Combine all information
                enriched_vuln = {
                    "file_path": vuln['file_path'],
                    "findings": vuln['findings'],
                    "intel_status": intel.get('status', 'Unknown'),
                    "cve_id": intel.get('cve_id'),
                    "severity": intel.get('severity', 'Unknown'),
                    "published": intel.get('publish', 'Unknown'),
                    "validation_status": validation_result.get('status', 'Not Validated'),
                    "validation_output": validation_result.get('output', 'N/A')
                }
                enriched_vulnerabilities.append(enriched_vuln)
        
        # Save results
        save_data(enriched_vulnerabilities)
        return enriched_vulnerabilities

# --- Sidebar Navigation ---
def show_sidebar():
    with st.sidebar:
        st.title("🛡️ Navigation")
        st.page_link("🚀 Run New Scan", icon="🚀", help="Start a new vulnerability scan.")
        st.page_link("📊 View Reports", icon="📊", help="View and analyze past scan results.")
        st.page_link("⚙️ Settings", icon="⚙️", help="Configure system settings like API keys and scan parameters.")

# --- Page: Run New Scan ---
def show_run_scan_page():
    st.header("🚀 Run New Scan")
    
    st.markdown("""
    ### 🎯️ Start a New Vulnerability Scan
    
    Enter the URL of the repository you want to scan.
    The system will perform a comprehensive analysis, including:
    - Threat Model Generation
    - Vulnerability Detection
    - Threat Intelligence Lookup (NVD)
    - Sandbox Validation
    """)
    
    repo_url = st.text_input("Repository URL:", value="https://github.com/yaml/pyyaml.git")
    
    if st.button("🚀 Start Scan", type="primary"):
        with st.spinner("Running full scan..."):
            results = run_scan(repo_url)
            if results:
                st.success(f"✅ Scan Complete! Found {len(results)} vulnerabilities.")
                st.session_state['scan_results'] = results
                st.rerun()
            else:
                st.warning("No vulnerabilities were found.")
                st.session_state['scan_results'] = []

# --- Page: View Reports ---
def show_view_reports_page():
    st.title("📊 Vulnerability Reports")
    
    data = load_data()
    
    if data.empty:
        st.warning("No scan results found. Please run a new scan first.")
        return

    st.dataframe(data)
    
    st.subheader("Filter Reports")
    
    # Filters
    col1, col2, col3, col4, col5 = st.columns(["File Path", "Type", "Severity", "Intel Status", "CVE ID"])
    
    # Filter by Intel Status
    intel_filter = st.selectbox("Filter by Intelligence Status", ["All", "Known Vulnerability", "Potential New Vulnerability"])
    if intel_filter != "All":
        if intel_filter == "Known Vulnerability":
            data = data[data['intel_status'] == 'Known Vulnerability']
        elif intel_flag == "Potential New Vulnerability":
            data = data[data['intel_status'] == 'Potential New Vulnerability']
    
    # Filter by Severity
    severity_filter = st.selectbox("Filter by Severity", ["All", "Critical", "High", "Medium", "Low"])
    if severity_filter != "All":
        data = data[data['severity'] == severity_filter]
    
    # Display the filtered data
    st.dataframe(data, use_container_width=True)

    # Display details for a selected report
    selected_report = st.selectbox("Select a report to view details", options=data.index, format_func=lambda x: f"{x['file_path']} - {x['type']}")

    if selected_report:
        st.subheader(f"📄 Report Details: {selected_report['file_path']}")
        
        st.markdown(f"### **Type:** {selected_report['type']}")
        st.markdown(f"**Severity:** {selected_report['severity']}")
        st.markdown(f"**Intel Status:** {selected_report['intel_status']}")
        if selected_report.get('cve_id'):
            st.markdown(f"**CVE ID:** {selected_report['cve_id']}")
        
        st.markdown("---")
        st.markdown("### 📄 Analysis Details")
        st.code(selected_report['findings'], language="python")
        
        if selected_report.get('validation_status') == 'Validated':
            st.markdown("### ✅ Sandbox Validation")
            st.markdown("The vulnerability was successfully validated in a sandboxed environment.")
            st.markdown(f"**Output:**\n```\n```\n{selected_report.get('validation_output', 'N/A')}\n```\n```\n```\n")
        else:
            st.markdown("### ⚠️ Sandbox Validation")
            st.markdown("The vulnerability could not be validated.")

# --- Page: Settings ---
def show_settings_page():
    st.header("⚙️ Settings")
    
    st.markdown("""
    ### 🔐 Configure System Settings
    
    Configure your API keys and scan parameters here.
    """)
    
    google_api_key = st.text_input("Google Gemini API Key", type="password", help="Enter your Google Gemini API key.")
    nvd_api_key = st.session_state.get("google_api_key", "")
    
    if st.button("Save Settings"):
        # In a real app, you would save these to a secure storage.
        st.success("Settings saved (In a real app, this would be encrypted and stored securely.")
        st.session_state['google_api_key'] = google_api_key
        st.rerun()
    
    st.markdown("⚠️ NVD API Key")
    nvd_api_key = st.session_state.get("nvd_api_key", "")
    if nvd_api_key:
        st.success("NVD API Key saved.")
    else:
        st.warning("NVD API key is not set. Please enter it in the text box above.")

# --- Main App Logic ---
def main():
    """
    Main function to run the Streamlit app.
    """
    # Initialize session state
    if 'google_api_key' not in st.session_state or 'nvd_api_key' not in st.session_state:
        st.error("❌ Please go to 'Settings' to configure your API keys first.")
        show_settings_page()
        return

    page = st.sidebar.selectbox("Choose an action", ["🚀 Run New Scan", "📊 View Reports", "⚙️ Settings"])

    if page == "🚀 Run New Scan":
        show_run_scan_page()
    elif page == "📊 View Reports":
        show_view_reports_page()
    elif page == "⚙️ Settings":
        show_settings_page()

if __name__ == "__main__":
    main()