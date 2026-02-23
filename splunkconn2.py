import os
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

import requests # type: ignore
import xml.etree.ElementTree as ET
from urllib3.exceptions import InsecureRequestWarning # type: ignore
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

import splunklib.client as client

service = client.connect(
    host=os.getenv("SPLUNK_HOST"),
    port=os.getenv("SPLUNK_PORT"),
    username=os.getenv("SPLUNK_USER_NAME"),
    password=os.getenv("SPLUNK_PASSWORD"),
    scheme=os.getenv("SPLUNK_SCHEME")
)

auth_url = f"{service.host}:{service.port}/services/auth/login"

print("Connected to Splunk Service: ", service.username)

response = requests.post(
    auth_url,
    data={
        "username": service.username,
        "password": service.password
    },
    headers={
        "Content-Type": "application/x-www-form-urlencoded"
    },
    verify=False
)

print("Status Code:", response.status_code)
print("Raw Response:\n", response.text)

if response.status_code != 200:
    raise Exception("Login request failed")

root = ET.fromstring(response.text)
session_key_elem = root.find(".//sessionKey")

if session_key_elem is None:
    raise Exception("Authentication failed: No sessionKey returned")

session_key = session_key_elem.text
print("Session Key:", session_key)

# Create search job
search_query = "search index=_internal | head 5"
job_response = requests.post(
    f"{service.host}:{service.port}/services/search/jobs",
    headers=response.headers,
    data={"search": search_query},
    verify=False
)

sid = ET.fromstring(job_response.text).find(".//sid").text

# Get results
results_response = requests.get(
    f"{service.host}:{service.port}/services/search/jobs/{sid}/results",
    headers=response.headers,
    params={"output_mode": "json"},
    verify=False
)

print(results_response.json())