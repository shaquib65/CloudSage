# CloudSage Backend - Setup and Testing Guide

## Overview

CloudSage is a microservices-based API monitoring and alerting system. The backend consists of 7 FastAPI services that work together to monitor APIs, detect anomalies, and send alerts.

### Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Config    │────▶│    Probe     │────▶│   Metrics    │────▶│   Anomaly    │
│  Service    │     │   Service    │     │   Service    │     │   Service    │
│  (Port 8001)│     │  (Port 8002) │     │  (Port 8003) │     │  (Port 8004) │
└─────────────┘     └──────────────┘     └──────────────┘     └──────────────┘
      │                    │                     │                     │
      │                    │                     │                     │
      ▼                    ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Kafka (Message Broker)                              │
└─────────────────────────────────────────────────────────────────────────────┘
      │                                                                        │
      ▼                                                                        ▼
┌──────────────┐                                                      ┌──────────────┐
│    Alert     │                                                      │   Insight    │
│   Service    │                                                      │   Service    │
│  (Port 8005) │                                                      │  (Port 8006) │
└──────────────┘                                                      └──────────────┘
      │
      ▼
┌──────────────┐
│   Gateway    │
│   Service    │
│  (Port 8010) │
└──────────────┘
```

**Service Responsibilities:**
- **Config Service**: Manages monitored APIs and alert rules
- **Probe Service**: Periodically probes APIs and publishes metrics to Kafka
- **Metrics Service**: Consumes metrics from Kafka, stores them, and exposes REST API
- **Anomaly Service**: Detects anomalies in metrics (latency-based) and publishes to Kafka
- **Alert Service**: Processes anomalies, matches alert rules, and sends notifications (Slack/Email)
- **Insight Service**: Generates insights from anomalies using LLM
- **Gateway Service**: API gateway aggregating all services

## Prerequisites

- **Docker** (version 20.10+) and **Docker Compose** (version 2.0+)
- **curl** (for API testing)
- **jq** (optional, for pretty JSON output)

## Quick Start

### 1. Navigate to Repository Root

```bash
cd /path/to/CloudSage
```

The `docker-compose.yml` file should be in the root directory.

### 2. Create Environment File

Create a `.env` file in the `Backend/` directory with the following variables:

```bash
# Database Configuration
DATABASE_URL=postgresql+psycopg://cloudsage:cloudsage_password@postgres:5432/cloudsage_db

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS=kafka:9092

# Config Service (for other services to connect)
CONFIG_SERVICE_BASE_URL=http://config-service:8001

# Alert Service (optional - for Slack notifications)
SLACK_WEBHOOK_URL=  # Leave empty if not using Slack

# Insight Service (optional - for LLM insights)
GEMINI_API_KEY=  # Leave empty if not using Gemini
```

**Note**: For local development outside Docker, use:
- `DATABASE_URL=postgresql+psycopg://cloudsage:cloudsage_password@localhost:5432/cloudsage_db`
- `KAFKA_BOOTSTRAP_SERVERS=localhost:29092`
- `CONFIG_SERVICE_BASE_URL=http://localhost:8001`

### 3. Build and Start Services

```bash
# Stop any existing containers and clean up
docker compose down -v

# Build all service images
docker compose build

# Start all services in detached mode
docker compose up -d

# Check service status
docker compose ps
```

### 4. Verify Services are Running

Wait about 10-15 seconds for services to fully start, then check health endpoints:

```bash
# Config Service
curl http://localhost:8001/health

# Probe Service
curl http://localhost:8002/health

# Metrics Service
curl http://localhost:8003/health

# Anomaly Service
curl http://localhost:8004/health

# Alert Service
curl http://localhost:8005/health

# Insight Service
curl http://localhost:8006/health

# Gateway Service
curl http://localhost:8010/health
```

All should return `{"status": "ok", "service": "<service-name>"}`.

### 5. Check Service Logs

If any service fails to start, check logs:

```bash
# View logs for all services
docker compose logs

# View logs for a specific service
docker compose logs config-service
docker compose logs probe-service
docker compose logs metrics-service
docker compose logs anomaly-service
docker compose logs alert-service

# Follow logs in real-time
docker compose logs -f probe-service
```

## End-to-End Testing Guide

This guide walks through testing the complete flow: registering APIs → probing → metrics → anomalies → alerts.

### Step 1: Register Monitored APIs

Register two test APIs (one healthy, one broken):

```bash
# Register healthy API
curl -X POST "http://localhost:8001/apis" \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": "httpbin-healthy",
    "endpoint": "/status/200",
    "environment": "dev",
    "url": "https://httpbin.org/status/200",
    "http_method": "GET",
    "headers": {},
    "body_template": null,
    "probe_interval_seconds": 30,
    "timeout_ms": 3000,
    "domain": "external",
    "category": "status_ok",
    "is_active": true
  }'

# Register broken API
curl -X POST "http://localhost:8001/apis" \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": "httpbin-broken",
    "endpoint": "/status/500",
    "environment": "dev",
    "url": "https://httpbin.org/status/500",
    "http_method": "GET",
    "headers": {},
    "body_template": null,
    "probe_interval_seconds": 30,
    "timeout_ms": 3000,
    "domain": "external",
    "category": "status_error",
    "is_active": true
  }'

# Verify APIs are registered
curl -X GET "http://localhost:8001/apis" | jq .
```

### Step 2: Reload Probe Service Configuration

The probe service loads configuration at startup. After registering new APIs, reload:

```bash
curl -X POST "http://localhost:8002/probe/reload-config"
```

Expected response: `{"status": "reloaded", "count": 2}`

### Step 3: Monitor Probe Execution

Watch probe service logs to see probes executing:

```bash
docker compose logs probe-service --tail=50 -f
```

You should see logs like:
```
Probe completed for httpbin-healthy /status/200: status=200, latency=961ms, success=True
Probe completed for httpbin-broken /status/500: status=500, latency=2911ms, success=False
```

Wait 30-60 seconds for at least one probe cycle to complete.

### Step 4: Verify Metrics are Stored

Check that metrics are being stored in the database:

```bash
# Get recent metrics for healthy API
curl -X GET "http://localhost:8003/metrics/recent?service_name=httpbin-healthy&environment=dev&limit=10" | jq .

# Get recent metrics for broken API
curl -X GET "http://localhost:8003/metrics/recent?service_name=httpbin-broken&environment=dev&limit=10" | jq .
```

Expected: JSON array with metric entries showing status codes, latencies, and success flags.

### Step 5: Verify Anomalies are Detected

Check for detected anomalies:

```bash
# Get recent anomalies
curl -X GET "http://localhost:8003/anomalies/recent?environment=dev&limit=50" | jq .

# Or check anomaly service directly
curl -X GET "http://localhost:8004/anomalies/recent?environment=dev&limit=50" | jq .
```

**Note**: Anomaly detection requires at least 30 samples (min_sample_size) for latency-based detection. You may need to wait several minutes for enough data points.

### Step 6: Create Alert Rule

Create an alert rule to trigger notifications:

```bash
curl -X POST "http://localhost:8001/alert-rules" \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": null,
    "endpoint": null,
    "metric_type": "latency",
    "min_severity": "low",
    "channels": ["slack", "email"],
    "cooldown_seconds": 60,
    "is_active": true
  }'
```

**Important**: After creating/updating alert rules, restart the alert service:

```bash
docker compose restart alert-service
```

### Step 7: Verify Alerts are Sent

Check alert service logs:

```bash
docker compose logs alert-service --tail=50 | grep -i "alert\|email\|slack"
```

Check recent alerts:

```bash
curl -X GET "http://localhost:8005/alerts/recent?limit=10" | jq .
```

**Email Alerts**: If MailHog is running, check emails at http://localhost:8025

**Slack Alerts**: Requires `SLACK_WEBHOOK_URL` in `.env`. If not configured, alerts will log a warning.

### Step 8: Stop Alerts (Optional)

To stop alerts without stopping probes:

```bash
# Get alert rule ID
ALERT_RULE_ID=$(curl -s "http://localhost:8001/alert-rules" | jq -r '.[0].id')

# Deactivate alert rule
curl -X PATCH "http://localhost:8001/alert-rules/$ALERT_RULE_ID" \
  -H "Content-Type: application/json" \
  -d '{"is_active": false}'

# Restart alert service to reload rules
docker compose restart alert-service
```

## API Endpoints Reference

### Config Service (Port 8001)

**Monitored APIs:**
- `GET /apis` - List all monitored APIs
- `GET /apis/{id}` - Get specific API
- `POST /apis` - Create monitored API
- `PATCH /apis/{id}` - Update monitored API
- `DELETE /apis/{id}` - Deactivate API (soft delete)

**Alert Rules:**
- `GET /alert-rules` - List all alert rules
- `GET /alert-rules/{id}` - Get specific alert rule
- `POST /alert-rules` - Create alert rule
- `PATCH /alert-rules/{id}` - Update alert rule

### Probe Service (Port 8002)

- `POST /probe/reload-config` - Reload monitored APIs from config service
- `POST /probe/now` - Trigger immediate probe for a specific API

### Metrics Service (Port 8003)

- `GET /metrics/recent` - Get recent metrics (query params: `service_name`, `endpoint`, `environment`, `limit`)
- `GET /metrics/summary` - Get metrics summary (query params: `service_name`, `endpoint`, `environment`, `window_minutes`)
- `GET /anomalies/recent` - Get recent anomalies (query params: `service_name`, `environment`, `limit`)

### Anomaly Service (Port 8004)

- `GET /anomalies/recent` - Get recent anomalies (query params: `service_name`, `endpoint`, `environment`, `severity`, `limit`)
- `GET /anomalies/{id}` - Get specific anomaly

### Alert Service (Port 8005)

- `GET /alerts/recent` - Get recent alerts (query params: `severity`, `limit`)
- `GET /alerts/{id}` - Get specific alert

### Gateway Service (Port 8010)

Aggregates endpoints from all services. Check `/docs` for full API documentation.

## Managing Monitored APIs

### List All APIs

```bash
curl -X GET "http://localhost:8001/apis" | jq .
```

### Filter APIs

```bash
# Filter by environment
curl -X GET "http://localhost:8001/apis?environment=dev" | jq .

# Filter by active status
curl -X GET "http://localhost:8001/apis?is_active=true" | jq .

# Filter by service name
curl -X GET "http://localhost:8001/apis?service_name=httpbin-healthy" | jq .
```

### Update API

```bash
# Deactivate an API
curl -X PATCH "http://localhost:8001/apis/{api-id}" \
  -H "Content-Type: application/json" \
  -d '{"is_active": false}'

# Update probe interval
curl -X PATCH "http://localhost:8001/apis/{api-id}" \
  -H "Content-Type: application/json" \
  -d '{"probe_interval_seconds": 60}'
```

### Delete API (Soft Delete)

```bash
curl -X DELETE "http://localhost:8001/apis/{api-id}"
```

## Managing Alert Rules

### List Alert Rules

```bash
curl -X GET "http://localhost:8001/alert-rules" | jq .
```

### Create Alert Rule

Required fields:
- `metric_type`: Type of metric (e.g., "latency", "error_rate")
- `min_severity`: Minimum severity level ("low", "medium", "high", "critical")
- `channels`: List of channels (e.g., `["slack", "email"]`)

Optional fields:
- `service_name`: Filter by service (null = all services)
- `endpoint`: Filter by endpoint (null = all endpoints)
- `cooldown_seconds`: Minimum time between alerts (default: 300)
- `is_active`: Whether rule is active (default: true)

Example:

```bash
curl -X POST "http://localhost:8001/alert-rules" \
  -H "Content-Type: application/json" \
  -d '{
    "service_name": "httpbin-broken",
    "metric_type": "latency",
    "min_severity": "medium",
    "channels": ["email"],
    "cooldown_seconds": 120,
    "is_active": true
  }'
```

**Important**: After creating/updating alert rules, restart the alert service:

```bash
docker compose restart alert-service
```

## Stopping Services

### Stop All Services

```bash
docker compose down
```

### Stop and Remove Volumes (Clean Slate)

```bash
docker compose down -v
```

This removes all data including database and Kafka topics.

### Stop Specific Service

```bash
docker compose stop probe-service
docker compose start probe-service
```

## Troubleshooting

### Services Won't Start

1. **Check logs:**
   ```bash
   docker compose logs <service-name>
   ```

2. **Common issues:**
   - **Database connection errors**: Ensure Postgres is running and `DATABASE_URL` is correct
   - **Kafka connection errors**: Ensure Kafka and Zookeeper are running. Services may need 10-15 seconds after Kafka starts
   - **Port conflicts**: Ensure ports 8001-8006, 8010 are not in use

### Probe Service Not Probing APIs

1. **Check if APIs are registered:**
   ```bash
   curl -X GET "http://localhost:8001/apis?is_active=true"
   ```

2. **Reload probe configuration:**
   ```bash
   curl -X POST "http://localhost:8002/probe/reload-config"
   ```

3. **Check probe service logs:**
   ```bash
   docker compose logs probe-service --tail=50
   ```

### No Metrics Appearing

1. **Verify probes are running:**
   ```bash
   docker compose logs probe-service | grep "Probe completed"
   ```

2. **Check Kafka connectivity:**
   ```bash
   docker compose logs kafka --tail=20
   ```

3. **Check metrics service logs:**
   ```bash
   docker compose logs metrics-service --tail=50
   ```

### No Anomalies Detected

**Important**: Anomaly detection requires at least 30 samples (`min_sample_size`) before detecting latency anomalies. With a 30-second probe interval, this takes about 15 minutes.

1. **Check if enough samples exist:**
   ```bash
   curl -X GET "http://localhost:8003/metrics/recent?service_name=httpbin-broken&limit=50" | jq 'length'
   ```

2. **Check anomaly service logs:**
   ```bash
   docker compose logs anomaly-service | grep -i "anomaly detected"
   ```

### Alerts Not Sending

1. **Verify alert rules exist and are active:**
   ```bash
   curl -X GET "http://localhost:8001/alert-rules?is_active=true"
   ```

2. **Restart alert service after rule changes:**
   ```bash
   docker compose restart alert-service
   ```

3. **Check alert service logs:**
   ```bash
   docker compose logs alert-service | grep -i "alert\|email\|slack"
   ```

4. **For Slack**: Ensure `SLACK_WEBHOOK_URL` is set in `.env`
5. **For Email**: Check MailHog at http://localhost:8025

### Kafka Connection Issues

If services fail to connect to Kafka:

1. **Wait for Kafka to fully start** (can take 10-15 seconds)
2. **Check Kafka logs:**
   ```bash
   docker compose logs kafka --tail=50
   ```
3. **Restart services that failed:**
   ```bash
   docker compose restart probe-service metrics-service anomaly-service alert-service
   ```

## Additional Utilities

### Kafdrop (Kafka UI)

Access at http://localhost:9000 to view Kafka topics and messages.

### MailHog (Email Testing)

Access at http://localhost:8025 to view captured emails.

### PgAdmin (Database UI)

Access at http://localhost:5050
- Email: `admin@admin.admin`
- Password: `admin`

## Development Notes

### Service Ports

- Config Service: 8001
- Probe Service: 8002
- Metrics Service: 8003
- Anomaly Service: 8004
- Alert Service: 8005
- Insight Service: 8006
- Gateway Service: 8010

### Kafka Topics

- `probe.metrics.raw` - Raw probe metrics from probe service
- `anomalies.detected` - Detected anomalies from anomaly service
- `alerts.sent` - Sent alerts from alert service
- `insights.generated` - Generated insights from insight service

### Database

- Host: `postgres` (in Docker) or `localhost` (outside Docker)
- Port: 5432
- Database: `cloudsage_db`
- User: `cloudsage`
- Password: `cloudsage_password`

## Support

For issues or questions, check service logs first:

```bash
docker compose logs <service-name> --tail=100
```

Each service has a `/health` endpoint for quick status checks.

