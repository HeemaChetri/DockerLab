import requests
import time

url = "http://localhost:3100/loki/api/v1/push"

logs = {
    "streams": [
        {
            "stream": {
                "app": "myapp"
            },
            "values": [
                [
                    str(time.time_ns()),
                    "ERROR: Database connection failed"
                ],
                [
                    str(time.time_ns()),
                    "ERROR: Application request timeout"
                ],
                [
                    str(time.time_ns()),
                    "ERROR: Service unavailable"
                ]
            ]
        }
    ]
}

response = requests.post(url, json=logs)

print("Loki response:", response.status_code)

if response.status_code == 204:
    print("Application logs sent successfully")
else:
    print(response.text)