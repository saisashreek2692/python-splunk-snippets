import os
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

import requests
import xml.etree.ElementTree as ET
import time
from urllib3.exceptions import InsecureRequestWarning

# ===============================
# Disable SSL warnings (for dev)
# ===============================
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

# ===============================
# Configuration
# ===============================
SPLUNK_HOST = os.getenv("SPLUNK_HOST")  # Replace with your Splunk host
USERNAME = os.getenv("SPLUNK_USER_NAME")
PASSWORD = os.getenv("SPLUNK_PASSWORD")

# ===============================
# Step 1: Login and get session key (XML)
# ===============================
auth_url = f"{SPLUNK_HOST}/services/auth/login"

login_response = requests.post(
    auth_url,
    data={"username": USERNAME, "password": PASSWORD},
    headers={"Content-Type": "application/x-www-form-urlencoded"},
    verify=False
)

print("Login Status Code:", login_response.status_code)
print("Login Response:")
print(login_response.text)

# Parse sessionKey from XML
try:
    root = ET.fromstring(login_response.text)
    session_key_elem = root.find(".//sessionKey")
    if session_key_elem is None:
        raise Exception("Authentication failed: No sessionKey returned")
    session_key = session_key_elem.text
except ET.ParseError:
    raise Exception("Failed to parse login response XML")

print("✅ Session Key:", session_key)

# ===============================
# Step 2: Create a search job (JSON)
# ===============================
search_query = "search index=_internal | head 5"
search_url = f"{SPLUNK_HOST}/services/search/jobs"

headers = {
    "Authorization": f"Splunk {session_key}",
    "Content-Type": "application/x-www-form-urlencoded",
    "Accept": "application/json"
}

job_response = requests.post(
    search_url,
    headers=headers,
    data={"search": search_query},
    verify=False
)

if job_response.status_code != 201:
    raise Exception(f"Failed to create search job. Status: {job_response.status_code}, Response: {job_response.text}")

# 🔑 Parse SID from XML (THIS FIXES YOUR ISSUE)
root = ET.fromstring(job_response.text)
sid_elem = root.find(".//sid")
if sid_elem is None:
    raise Exception(f"No SID returned. Response:\n{job_response.text}")

sid = sid_elem.text
print("✅ Search Job SID:", sid)

# ===============================
# Step 3: Wait for search job to complete
# ===============================
status_url = f"{SPLUNK_HOST}/services/search/jobs/{sid}"

while True:
    status_response = requests.get(
        status_url,
        headers=headers,
        params={"output_mode": "json"},
        verify=False
    )
    content = status_response.json()
    entry = content.get("entry", [{}])[0]
    dispatch_state = entry.get("content", {}).get("dispatchState")
    
    print("Search job state:", dispatch_state)
    
    if dispatch_state == "DONE":
        break
    time.sleep(1)

print("✅ Search job completed!")

# ===============================
# Step 4: Fetch search results (JSON)
# ===============================
results_url = f"{SPLUNK_HOST}/services/search/jobs/{sid}/results"

results_response = requests.get(
    results_url,
    headers=headers,
    params={"output_mode": "json"},
    verify=False
)

if results_response.status_code != 200:
    raise Exception(f"Failed to fetch results. Status: {results_response.status_code}, Response: {results_response.text}")

results_json = results_response.json()

print("\n✅ Search Results:")
for r in results_json.get("results", []):
    print(r)
