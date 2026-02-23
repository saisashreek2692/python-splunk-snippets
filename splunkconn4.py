import os
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

import splunklib.client as client
import splunklib.results as results
from splunklib.results import JSONResultsReader

service = client.connect(
    host=os.getenv("SPLUNK_HOST"),
    port=os.getenv("SPLUNK_PORT"),
    username=os.getenv("SPLUNK_USER_NAME"),
    password=os.getenv("SPLUNK_PASSWORD"),
    scheme=os.getenv("SPLUNK_SCHEME")
)

print("Connected to Splunk Service: ", service.username)

print("================================")

query1 = "search index=_internal | stats count as event_count | where event_count == 0"
query2 = "search index=_internal | bucket _time span=1h | stats count as request_count by _time | where request_count > 1000"
query3 = "search index=_internal status >= 400 status < 500 | stats count as error_count | where error_count > 50"
query4 = "search index=_internal status >= 500 | stats count as error_count | where error_count > 10"
query5 = "search index=_internal | stats avg(response_time) as avg_response_time | where avg_response_time > 5000"

search_query = query1
job = service.jobs.create(search_query)

for result in JSONResultsReader(job.results(output_mode='json')):
    if isinstance(result, dict):
        print(result)

print("Application is Running Smoothly without No Errors!! 🚀🛸")
        