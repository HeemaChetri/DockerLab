import requests
import subprocess
import time
from pathlib import Path

# Prometheus configuration path
config_path = (
    Path(__file__).resolve().parent.parent
    / "Prometheus"
    / "prometheus.yml"
)

# Docker setup commands
docker_commands = [
    [
        "docker", "network", "create",
        "monitoring"
    ],
    [
        "docker", "run", "-d",
        "--name", "node_exporter",
        "--network", "monitoring",
        "prom/node-exporter"
    ],
    [
        "docker", "run", "-d",
        "--name", "prometheus",
        "--network", "monitoring",
        "-p", "127.0.0.1:9090:9090",
        "-v",
        f"{config_path}:/etc/prometheus/prometheus.yml:ro",
        "prom/prometheus"
    ],
    [
        "docker", "run", "-d",
        "--name", "grafana",
        "--network", "monitoring",
        "-p", "127.0.0.1:3000:3000",
        "grafana/grafana"
    ],
    [
        "docker", "run", "-d",
        "--name", "loki",
        "--network", "monitoring",
        "-p", "127.0.0.1:3100:3100",
        "grafana/loki:2.8.2"
    ]
]

print("Starting Docker containers...")

for cmd in docker_commands:
    subprocess.run(cmd, check=True)

# Grafana API configuration
grafana_url = "http://localhost:3000"
auth = ("admin", "admin")

# Wait for Grafana
print("Waiting for Grafana to start...")

for attempt in range(60):
    try:
        response = requests.get(
            f"{grafana_url}/api/health",
            timeout=5
        )
        if response.status_code == 200:
            break
    except requests.RequestException:
        pass

    time.sleep(2)
else:
    raise RuntimeError("Grafana failed to start")

# Configure Prometheus data source
prometheus_ds = {
    "name": "Prometheus",
    "uid": "prometheus",
    "type": "prometheus",
    "url": "http://prometheus:9090",
    "access": "proxy",
    "isDefault": True
}

response = requests.post(
    f"{grafana_url}/api/datasources",
    auth=auth,
    json=prometheus_ds
)

response.raise_for_status()
print("Prometheus data source created")

# Configure Loki data source
loki_ds = {
    "name": "Loki",
    "uid": "loki",
    "type": "loki",
    "url": "http://loki:3100",
    "access": "proxy"
}

response = requests.post(
    f"{grafana_url}/api/datasources",
    auth=auth,
    json=loki_ds
)

response.raise_for_status()
print("Loki data source created")

# Create Grafana dashboard
dashboard = {
    "dashboard": {
        "id": None,
        "title": "Monitoring Lab Dashboard",
        "refresh": "10s",
        "panels": [
            {
                "id": 1,
                "title": "CPU Usage (%)",
                "type": "timeseries",
                "datasource": {
                    "type": "prometheus",
                    "uid": "prometheus"
                },
                "targets": [
                    {
                        "refId": "A",
                        "expr": '100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[1m])))'
                    }
                ],
                "gridPos": {
                    "x": 0, "y": 0,
                    "w": 12, "h": 8
                }
            },
            {
                "id": 2,
                "title": "Memory Usage (%)",
                "type": "timeseries",
                "datasource": {
                    "type": "prometheus",
                    "uid": "prometheus"
                },
                "targets": [
                    {
                        "refId": "A",
                        "expr": "100 * (1 - node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)"
                    }
                ],
                "gridPos": {
                    "x": 12, "y": 0,
                    "w": 12, "h": 8
                }
            },
            {
                "id": 3,
                "title": "Disk I/O",
                "type": "timeseries",
                "datasource": {
                    "type": "prometheus",
                    "uid": "prometheus"
                },
                "targets": [
                    {
                        "refId": "A",
                        "expr": "rate(node_disk_io_time_seconds_total[1m])"
                    }
                ],
                "gridPos": {
                    "x": 0, "y": 8,
                    "w": 12, "h": 8
                }
            },
            {
                "id": 4,
                "title": "Application Errors",
                "type": "logs",
                "datasource": {
                    "type": "loki",
                    "uid": "loki"
                },
                "targets": [
                    {
                        "refId": "A",
                        "expr": '{app="myapp"} |= "ERROR"'
                    }
                ],
                "gridPos": {
                    "x": 12, "y": 8,
                    "w": 12, "h": 8
                }
            }
        ]
    },
    "overwrite": True
}

response = requests.post(
    f"{grafana_url}/api/dashboards/db",
    auth=auth,
    json=dashboard
)

response.raise_for_status()

print("Dashboard created:",
      response.status_code,
      response.text)