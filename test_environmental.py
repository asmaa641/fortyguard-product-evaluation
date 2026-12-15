
import os
import time
import json
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FORTYGUARD_API_KEY")

if not API_KEY:
    raise ValueError("API key not found. Check your .env file.")

BASE_URL = "https://api.fortyguard.com/v1"

headers = {
    "api-key": API_KEY,
    "Content-Type": "application/json"
}

# Dashboard location: Los Angeles
latitude = 34.062070
longitude = -118.227564

# Convert dashboard temperature from Fahrenheit to Celsius
temperature_f = 88.30
temperature_c = (temperature_f - 32) * 5 / 9

# Environmental parameters (Basic plan: maximum 3)
payload = {
    "latitude": latitude,
    "longitude": longitude,
    "temperature": temperature_c,
    "date_time": {
    "start_date": "2024-07-15",
    "start_time": "14:00",
    "filter_type": 1
},
    "analysis": [
        "heat_index_celsius",
        "relative_humidity_percent",
        "precipitation_mm"
    ]
}

# STEP 1: Submit the task
print("\nSubmitting environmental parameters request...")

response = requests.post(
    f"{BASE_URL}/env_params",
    headers=headers,
    json=payload,
    timeout=60
)

print("Submission HTTP Status:", response.status_code)

try:
    submission = response.json()
    print(json.dumps(submission, indent=4))
except ValueError:
    print(response.text)
    raise SystemExit("Response was not valid JSON.")

if response.status_code != 200:
    raise SystemExit("Request failed. Check the response above.")

activity_id = submission.get("data", {}).get("activity_id")

if not activity_id:
    raise SystemExit("No activity_id found in response.")

print("\nActivity ID:", activity_id)

# STEP 2: Poll for task completion
print("\nChecking task status...")

for attempt in range(120):

    status_response = requests.get(
        f"{BASE_URL}/status/{activity_id}",
        headers=headers,
        timeout=30
    )

    print("Status HTTP:", status_response.status_code)

    if status_response.status_code != 200:
        print(status_response.text)
        break

    status_data = status_response.json()
    data = status_data.get("data", {})
    status = data.get("status", "").lower()

    print(f"Attempt {attempt + 1}: {status}")

    if status in ("completed", "succeeded"):
        print("\nTASK COMPLETED!")
        print("\nFinal Results:")
        print(json.dumps(status_data, indent=4))
        break

    elif status in ("failed", "error"):
        print("\nTASK FAILED!")
        print(json.dumps(status_data, indent=4))
        break

    time.sleep(5)

else:
    print("\nTimeout: Task did not complete within the polling period.")
