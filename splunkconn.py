import splunklib.client as client
import splunklib.results as results
from splunklib.results import JSONResultsReader

service = client.connect(
    host="localhost",
    port=8089,
    username="",
    password="",
    scheme="https"
)

print("Connected to Splunk Service: ", service.username)

# search_query = "search index=_internal | head 5"
# job = service.jobs.create(search_query)

# for result in results.ResultsReader(job.results()):
#     if isinstance(result, dict):
#         print(result)

print("================================")     

# kwargs = {
#     "earliest_time": "-1h",
#     "latest_time": "now"
# }

# job1 = service.jobs.oneshot(
#     "search index=_internal | stats count",
#     **kwargs
# )

# for result in JSONResultsReader(job1):
#     if isinstance(result, dict):
#         print(result)


search_query2 = "search index=_internal sourcetype=app_log | stats count"
job2 = service.jobs.create(search_query2)

for result in JSONResultsReader(job2.results(output_mode='json')):
    if isinstance(result, dict):
        print(result)