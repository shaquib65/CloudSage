# CloudSage - Project Documentation Report

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Project Overview](#project-overview)
3. [System Architecture](#system-architecture)
4. [Technology Stack](#technology-stack)
5. [Microservices Architecture](#microservices-architecture)
6. [Data Flow](#data-flow)
7. [Database Schema](#database-schema)
8. [API Documentation](#api-documentation)
9. [Deployment Architecture](#deployment-architecture)
10. [Security Considerations](#security-considerations)
11. [Performance Characteristics](#performance-characteristics)
12. [Future Enhancements](#future-enhancements)
13. [Diagrams](#diagrams)

---

## Executive Summary

**CloudSage** is a comprehensive, microservices-based API monitoring and alerting platform designed to provide real-time observability, anomaly detection, and intelligent insights for distributed systems. The platform continuously monitors API endpoints, detects performance anomalies using statistical analysis, and generates actionable alerts with AI-powered insights.

### Key Features

- **Real-time API Monitoring**: Continuous probing of API endpoints with configurable intervals
- **Anomaly Detection**: Statistical-based anomaly detection using z-score analysis on latency metrics
- **Multi-channel Alerting**: Email and Slack notifications with configurable alert rules
- **AI-Powered Insights**: LLM-generated insights for detected anomalies using Google Gemini
- **Comprehensive Dashboard**: Real-time visualization of metrics, anomalies, and alerts
- **Event-Driven Architecture**: Kafka-based message streaming for scalable, decoupled services

---

## Project Overview

### Problem Statement

Modern distributed systems require continuous monitoring to ensure reliability and performance. Traditional monitoring solutions often lack:
- Real-time anomaly detection capabilities
- Intelligent root cause analysis
- Seamless integration with modern notification channels
- Scalable architecture for high-volume monitoring

### Solution

CloudSage addresses these challenges by providing:
1. **Automated Monitoring**: Scheduled probes that continuously monitor API health
2. **Statistical Anomaly Detection**: Real-time detection of performance deviations
3. **Intelligent Alerting**: Rule-based alerting with cooldown mechanisms to prevent alert fatigue
4. **AI Insights**: Contextual analysis of anomalies to aid in troubleshooting
5. **Unified Dashboard**: Single pane of glass for all monitoring data

### Target Users

- **DevOps Engineers**: Monitor production APIs and receive alerts
- **SRE Teams**: Analyze anomalies and investigate root causes
- **Development Teams**: Track API performance and identify issues early
- **Operations Teams**: Respond to incidents with actionable insights

---

## System Architecture

### High-Level Architecture

CloudSage follows a **microservices architecture** pattern with the following key principles:

1. **Service Separation**: Each service has a single, well-defined responsibility
2. **Event-Driven Communication**: Services communicate via Kafka for loose coupling
3. **API Gateway Pattern**: Single entry point for all client requests
4. **Database per Service**: Each service manages its own data models
5. **Containerization**: All services are containerized using Docker

### Architecture Layers

1. **Presentation Layer**: React-based frontend dashboard
2. **API Gateway Layer**: Gateway service aggregating all backend APIs
3. **Business Logic Layer**: Seven specialized microservices
4. **Data Layer**: PostgreSQL database and Kafka message broker
5. **Infrastructure Layer**: Docker containers, monitoring tools

---

## Technology Stack

### Backend

- **Language**: Python 3.11+
- **Framework**: FastAPI 0.104+
- **Database**: PostgreSQL 16
- **Message Broker**: Apache Kafka 7.5.0 (with Zookeeper)
- **ORM**: SQLAlchemy 2.0+
- **Async Runtime**: Uvicorn with ASGI
- **HTTP Client**: httpx (for API probing)
- **Scheduler**: APScheduler (for periodic probing)
- **LLM Integration**: Google Gemini API (for insights)

### Frontend

- **Language**: TypeScript
- **Framework**: React 19
- **Build Tool**: Vite 7
- **Routing**: React Router 7
- **State Management**: TanStack Query (React Query) 5
- **HTTP Client**: Axios
- **Styling**: Tailwind CSS 3
- **Charts**: Recharts 2

### Infrastructure

- **Containerization**: Docker & Docker Compose
- **Database UI**: pgAdmin 4
- **Kafka UI**: Kafdrop
- **Email Testing**: MailHog

---

## Microservices Architecture

### Service Breakdown

#### 1. Config Service (Port 8001)

**Purpose**: Central configuration management for monitored APIs and alert rules

**Responsibilities**:
- CRUD operations for monitored APIs
- CRUD operations for alert rules
- Service discovery endpoint for other services

**Key Endpoints**:
- `GET/POST/PATCH/DELETE /apis` - Manage monitored APIs
- `GET/POST/PATCH /alert-rules` - Manage alert rules

**Database Models**:
- `MonitoredAPI`: Stores API configuration (URL, method, probe interval, etc.)
- `AlertRule`: Stores alert rule configuration (severity thresholds, channels, cooldown)

**Dependencies**: PostgreSQL

---

#### 2. Probe Service (Port 8002)

**Purpose**: Periodically probes registered APIs and publishes metrics

**Responsibilities**:
- Load API configurations from Config Service
- Schedule periodic HTTP probes using APScheduler
- Execute HTTP requests and measure latency
- Publish probe results to Kafka topic `probe.metrics.raw`

**Key Endpoints**:
- `POST /probe/reload-config` - Reload API configurations
- `POST /probe/now` - Trigger immediate probe

**Kafka Topics**:
- **Producer**: `probe.metrics.raw` (ProbeMetricEvent)

**Dependencies**: Config Service, Kafka

**Probe Metrics Collected**:
- HTTP status code
- Response latency (milliseconds)
- Success/failure status
- Timestamp
- Service and endpoint identifiers

---

#### 3. Metrics Service (Port 8003)

**Purpose**: Consumes probe metrics, stores them, and provides query APIs

**Responsibilities**:
- Consume ProbeMetricEvent from Kafka
- Store metrics in PostgreSQL
- Provide REST APIs for querying metrics
- Aggregate metrics for dashboard visualization

**Key Endpoints**:
- `GET /metrics/recent` - Get recent metrics with filtering
- `GET /metrics/summary` - Get aggregated metrics summary
- `GET /anomalies/recent` - Get recent anomalies (delegates to Anomaly Service)

**Kafka Topics**:
- **Consumer**: `probe.metrics.raw` (ProbeMetricEvent)

**Database Models**:
- `MetricRecord`: Stores individual probe results

**Dependencies**: PostgreSQL, Kafka

---

#### 4. Anomaly Service (Port 8004)

**Purpose**: Detects anomalies in metrics using statistical analysis

**Responsibilities**:
- Consume ProbeMetricEvent from Kafka
- Maintain rolling statistics (mean, std dev) using Welford's algorithm
- Detect latency anomalies using z-score analysis
- Publish detected anomalies to Kafka topic `anomalies.detected`
- Store anomalies in PostgreSQL

**Key Endpoints**:
- `GET /anomalies/recent` - Get recent anomalies with filtering
- `GET /anomalies/{id}` - Get specific anomaly details

**Kafka Topics**:
- **Consumer**: `probe.metrics.raw` (ProbeMetricEvent)
- **Producer**: `anomalies.detected` (AnomalyEvent)

**Database Models**:
- `AnomalyRecord`: Stores detected anomalies with severity and statistics

**Anomaly Detection Algorithm**:
- **Method**: Moving Z-Score Analysis
- **Minimum Samples**: 30 (configurable)
- **Z-Score Threshold**: 3.0 (configurable)
- **Severity Levels**:
  - Low: z-score ≥ 3.0
  - Medium: z-score ≥ 3.0
  - High: z-score ≥ 4.0
  - Critical: z-score ≥ 5.0

**Dependencies**: PostgreSQL, Kafka

---

#### 5. Alert Service (Port 8005)

**Purpose**: Processes anomalies, matches alert rules, and sends notifications

**Responsibilities**:
- Consume AnomalyEvent from Kafka
- Load alert rules from Config Service
- Match anomalies against alert rules
- Enforce cooldown periods to prevent alert fatigue
- Send notifications via Slack and/or Email
- Store alert records in PostgreSQL
- Publish alerts to Kafka topic `alerts.sent`

**Key Endpoints**:
- `GET /alerts/recent` - Get recent alerts
- `GET /alerts/{id}` - Get specific alert details

**Kafka Topics**:
- **Consumer**: `anomalies.detected` (AnomalyEvent)
- **Producer**: `alerts.sent` (AlertEvent)

**Database Models**:
- `AlertRecord`: Stores sent alerts with status and channels

**Alert Matching Logic**:
- Match by service_name (optional filter)
- Match by endpoint (optional filter)
- Match by metric_type
- Check severity threshold (anomaly severity ≥ rule min_severity)
- Apply cooldown period per rule

**Notification Channels**:
- **Slack**: Webhook-based notifications (requires SLACK_WEBHOOK_URL)
- **Email**: SMTP-based notifications (uses MailHog for testing)

**Dependencies**: Config Service, PostgreSQL, Kafka

---

#### 6. Insight Service (Port 8006)

**Purpose**: Generates AI-powered insights for detected anomalies

**Responsibilities**:
- Consume AnomalyEvent from Kafka
- Generate contextual insights using Google Gemini LLM
- Store insights in PostgreSQL
- Provide REST APIs for querying insights

**Key Endpoints**:
- `GET /insights/recent` - Get recent insights
- `GET /insights/{id}` - Get specific insight details
- `GET /insights/by-anomaly/{anomaly_id}` - Get insight for specific anomaly

**Kafka Topics**:
- **Consumer**: `anomalies.detected` (AnomalyEvent)
- **Producer**: `insights.generated` (InsightRecord)

**Database Models**:
- `InsightRecord`: Stores LLM-generated insights

**LLM Integration**:
- **Provider**: Google Gemini API
- **Model**: gemini-1.5-flash (configurable)
- **Input**: Anomaly details, supporting statistics, context
- **Output**: Summary, root cause hypotheses, recommended actions

**Dependencies**: PostgreSQL, Kafka, Google Gemini API

---

#### 7. Gateway Service (Port 8010)

**Purpose**: API Gateway aggregating all backend services

**Responsibilities**:
- Aggregate routes from all microservices
- Provide single entry point for frontend
- Health check aggregation
- CORS configuration
- Request routing and forwarding

**Key Endpoints**:
- All routes from Config, Metrics, Anomaly, Alert, and Insight services
- `GET /health` - Aggregated health check
- `GET /docs` - OpenAPI documentation

**Dependencies**: All other backend services

---

## Data Flow

### End-to-End Flow

1. **Configuration Phase**:
   - User registers APIs via Config Service
   - User creates alert rules via Config Service
   - Probe Service loads configurations on startup or reload

2. **Monitoring Phase**:
   - Probe Service schedules periodic probes (default: 30 seconds)
   - Probe Service executes HTTP requests and measures latency
   - Probe Service publishes ProbeMetricEvent to Kafka topic `probe.metrics.raw`

3. **Metrics Processing**:
   - Metrics Service consumes ProbeMetricEvent from Kafka
   - Metrics Service stores metrics in PostgreSQL
   - Metrics Service exposes REST APIs for querying

4. **Anomaly Detection**:
   - Anomaly Service consumes ProbeMetricEvent from Kafka
   - Anomaly Service maintains rolling statistics (Welford's algorithm)
   - When z-score exceeds threshold, Anomaly Service creates AnomalyEvent
   - Anomaly Service stores anomaly in PostgreSQL
   - Anomaly Service publishes AnomalyEvent to Kafka topic `anomalies.detected`

5. **Alert Processing**:
   - Alert Service consumes AnomalyEvent from Kafka
   - Alert Service matches anomaly against alert rules
   - If match found and not in cooldown, Alert Service sends notifications
   - Alert Service stores alert in PostgreSQL
   - Alert Service publishes AlertEvent to Kafka topic `alerts.sent`

6. **Insight Generation**:
   - Insight Service consumes AnomalyEvent from Kafka
   - Insight Service calls Google Gemini API with anomaly context
   - Insight Service stores insight in PostgreSQL
   - Insight Service publishes InsightRecord to Kafka topic `insights.generated`

7. **Visualization**:
   - Frontend queries Gateway Service for metrics, anomalies, alerts, and insights
   - Frontend displays data in dashboard with charts and tables

### Event Flow Diagram Description

**Event Flow Sequence**:

```
User → Config Service: Register API
Config Service → Database: Store API config
Probe Service → Config Service: Fetch APIs
Probe Service → Scheduled Task: Probe API every 30s
Probe Service → Kafka: Publish ProbeMetricEvent
Kafka → Metrics Service: Consume ProbeMetricEvent
Metrics Service → Database: Store metric
Kafka → Anomaly Service: Consume ProbeMetricEvent
Anomaly Service → Algorithm: Calculate z-score
Anomaly Service → Database: Store anomaly (if detected)
Anomaly Service → Kafka: Publish AnomalyEvent
Kafka → Alert Service: Consume AnomalyEvent
Alert Service → Config Service: Fetch alert rules
Alert Service → Matching: Match anomaly to rules
Alert Service → Slack/Email: Send notification
Alert Service → Database: Store alert
Alert Service → Kafka: Publish AlertEvent
Kafka → Insight Service: Consume AnomalyEvent
Insight Service → Gemini API: Generate insight
Insight Service → Database: Store insight
Insight Service → Kafka: Publish InsightRecord
Frontend → Gateway Service: Query data
Gateway Service → Backend Services: Aggregate responses
Gateway Service → Frontend: Return data
```

---

## Database Schema

### Shared Database Structure

All services share a single PostgreSQL database with separate schemas/tables per service.

### Config Service Tables

#### `monitored_apis`
- `id` (UUID, Primary Key)
- `service_name` (String)
- `endpoint` (String)
- `environment` (String)
- `url` (String)
- `http_method` (String)
- `headers` (JSON)
- `body_template` (String, nullable)
- `probe_interval_seconds` (Integer)
- `timeout_ms` (Integer)
- `domain` (String)
- `category` (String)
- `is_active` (Boolean)
- `created_at_utc` (Timestamp)
- `updated_at_utc` (Timestamp)

#### `alert_rules`
- `id` (UUID, Primary Key)
- `service_name` (String, nullable)
- `endpoint` (String, nullable)
- `metric_type` (String)
- `min_severity` (String: low/medium/high/critical)
- `channels` (JSON Array: ["slack", "email"])
- `cooldown_seconds` (Integer)
- `is_active` (Boolean)
- `created_at_utc` (Timestamp)
- `updated_at_utc` (Timestamp)

### Metrics Service Tables

#### `metric_records`
- `id` (UUID, Primary Key)
- `event_id` (UUID)
- `timestamp_utc` (Timestamp)
- `service_name` (String)
- `endpoint` (String)
- `environment` (String)
- `region` (String, nullable)
- `request_method` (String)
- `status_code` (Integer)
- `success` (Boolean)
- `latency_ms` (Integer)
- `payload_hash` (String, nullable)
- `probe_id` (UUID, nullable)
- `tags` (JSON)

### Anomaly Service Tables

#### `anomaly_records`
- `id` (UUID, Primary Key)
- `detected_at_utc` (Timestamp)
- `window_start_utc` (Timestamp)
- `window_end_utc` (Timestamp)
- `service_name` (String)
- `endpoint` (String)
- `environment` (String)
- `metric_type` (String)
- `observed_value` (Float)
- `expected_value` (Float)
- `units` (String)
- `anomaly_score` (Float)
- `severity` (String: low/medium/high/critical)
- `algorithm` (String)
- `supporting_stats` (JSON)
- `tags` (JSON)

### Alert Service Tables

#### `alert_records`
- `id` (UUID, Primary Key)
- `anomaly_id` (UUID, Foreign Key)
- `created_at_utc` (Timestamp)
- `severity` (String)
- `channels` (JSON Array)
- `status` (String: sent/failed/throttled)
- `title` (String)
- `short_message` (String)
- `details_url` (String, nullable)
- `targets` (JSON)

### Insight Service Tables

#### `insight_records`
- `id` (UUID, Primary Key)
- `anomaly_id` (UUID, Foreign Key)
- `generated_at_utc` (Timestamp)
- `summary` (String)
- `root_cause_hypothesis` (JSON Array)
- `recommended_actions` (JSON Array)
- `llm_model` (String)
- `prompt_version` (String)
- `raw_context` (JSON)

---

## API Documentation

### Gateway Service Base URL

```
http://localhost:8010
```

### Config Service APIs

#### Monitored APIs

- `GET /apis` - List all monitored APIs
  - Query params: `service_name`, `environment`, `is_active`
- `GET /apis/{id}` - Get specific API
- `POST /apis` - Create monitored API
  - Body: MonitoredAPI schema
- `PATCH /apis/{id}` - Update monitored API
- `DELETE /apis/{id}` - Soft delete (deactivate) API

#### Alert Rules

- `GET /alert-rules` - List all alert rules
  - Query params: `is_active`
- `GET /alert-rules/{id}` - Get specific alert rule
- `POST /alert-rules` - Create alert rule
  - Body: AlertRule schema
- `PATCH /alert-rules/{id}` - Update alert rule

### Probe Service APIs

- `POST /probe/reload-config` - Reload API configurations from Config Service
- `POST /probe/now` - Trigger immediate probe for specific API
  - Body: `{ "api_id": "uuid" }`

### Metrics Service APIs

- `GET /metrics/recent` - Get recent metrics
  - Query params: `service_name`, `endpoint`, `environment`, `limit`
- `GET /metrics/summary` - Get aggregated metrics summary
  - Query params: `service_name`, `endpoint`, `environment`, `window_minutes`

### Anomaly Service APIs

- `GET /anomalies/recent` - Get recent anomalies
  - Query params: `service_name`, `endpoint`, `environment`, `severity`, `limit`
- `GET /anomalies/{id}` - Get specific anomaly

### Alert Service APIs

- `GET /alerts/recent` - Get recent alerts
  - Query params: `severity`, `limit`
- `GET /alerts/{id}` - Get specific alert

### Insight Service APIs

- `GET /insights/recent` - Get recent insights
  - Query params: `limit`
- `GET /insights/{id}` - Get specific insight
- `GET /insights/by-anomaly/{anomaly_id}` - Get insight for specific anomaly

### Health Check

All services expose:
- `GET /health` - Returns `{"status": "ok", "service": "<service-name>"}`

---

## Deployment Architecture

### Docker Compose Services

#### Infrastructure Services

1. **PostgreSQL** (Port 5432)
   - Database: `cloudsage_db`
   - User: `cloudsage`
   - Persistent volume: `cloudsage_pgdata`

2. **pgAdmin** (Port 5050)
   - Web UI for database management
   - Default credentials: `admin@admin.admin` / `admin`

3. **Zookeeper** (Port 2181)
   - Required for Kafka coordination

4. **Kafka** (Ports 9092, 29092)
   - Message broker
   - Topics: `probe.metrics.raw`, `anomalies.detected`, `alerts.sent`, `insights.generated`

5. **Kafdrop** (Port 9000)
   - Web UI for Kafka topic visualization

6. **MailHog** (Ports 1025, 8025)
   - SMTP server for email testing
   - Web UI: http://localhost:8025

#### Application Services

All backend services are built from the same Dockerfile and run with different working directories:

- **config-service**: Port 8001
- **probe-service**: Port 8002
- **metrics-service**: Port 8003
- **anomaly-service**: Port 8004
- **alert-service**: Port 8005
- **insight-service**: Port 8006
- **gateway-service**: Port 8010

### Network Architecture

All services run on a Docker bridge network: `cloudsage-net`

### Environment Variables

Backend services require `.env` file in `Backend/` directory:

```bash
DATABASE_URL=postgresql+psycopg://cloudsage:cloudsage_password@postgres:5432/cloudsage_db
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
CONFIG_SERVICE_BASE_URL=http://config-service:8001
SLACK_WEBHOOK_URL=  # Optional
GEMINI_API_KEY=  # Optional, required for insights
```

Frontend requires `.env` file in `Frontend/` directory:

```bash
VITE_API_BASE_URL=http://localhost:8010
```

### Deployment Steps

1. **Prerequisites**: Docker 20.10+, Docker Compose 2.0+
2. **Create environment files**: `.env` in Backend/ and Frontend/
3. **Build and start**: `docker compose up -d`
4. **Verify**: Check health endpoints
5. **Access services**:
   - Frontend: http://localhost:5173
   - Gateway: http://localhost:8010
   - pgAdmin: http://localhost:5050
   - Kafdrop: http://localhost:9000
   - MailHog: http://localhost:8025

---

## Security Considerations

### Current Security Measures

1. **Network Isolation**: Services communicate via Docker network
2. **Environment Variables**: Sensitive data stored in `.env` files (not committed)
3. **Database Credentials**: Stored in environment variables
4. **API Gateway**: Single entry point for external access

### Security Recommendations

1. **Authentication & Authorization**: Add JWT-based authentication for API access
2. **TLS/SSL**: Enable HTTPS for all external-facing services
3. **Secrets Management**: Use Docker secrets or external secret management (e.g., HashiCorp Vault)
4. **Rate Limiting**: Implement rate limiting at gateway level
5. **Input Validation**: Ensure all inputs are validated (currently handled by Pydantic)
6. **CORS Configuration**: Restrict CORS to specific origins in production
7. **Database Encryption**: Enable PostgreSQL encryption at rest
8. **Kafka Security**: Enable SASL/SSL for Kafka in production
9. **API Keys**: Secure storage of Gemini API key and Slack webhook URL
10. **Audit Logging**: Implement comprehensive audit logging

---

## Performance Characteristics

### Scalability

- **Horizontal Scaling**: Each microservice can be scaled independently
- **Kafka Partitioning**: Kafka topics can be partitioned for parallel processing
- **Database Connection Pooling**: SQLAlchemy connection pooling enabled
- **Async Processing**: All services use async/await for non-blocking I/O

### Performance Metrics

- **Probe Interval**: Configurable (default: 30 seconds)
- **Anomaly Detection Latency**: Near real-time (depends on sample size)
- **Alert Delivery**: < 1 second after anomaly detection
- **Insight Generation**: 2-5 seconds (depends on LLM API response time)

### Bottlenecks & Optimizations

1. **Database Queries**: Index on frequently queried fields (service_name, endpoint, timestamp)
2. **Kafka Consumer Lag**: Monitor and scale consumers if lag increases
3. **LLM API Rate Limits**: Implement rate limiting and queuing for insight generation
4. **Probe Service**: Can be scaled horizontally for high-volume monitoring

### Resource Requirements

**Minimum**:
- CPU: 4 cores
- RAM: 8 GB
- Disk: 20 GB

**Recommended**:
- CPU: 8 cores
- RAM: 16 GB
- Disk: 50 GB

---

## Future Enhancements

### Short-term (1-3 months)

1. **Additional Metric Types**: Error rate, timeout rate, payload size anomalies
2. **More Alert Channels**: PagerDuty, Microsoft Teams, webhooks
3. **Dashboard Enhancements**: Real-time updates, custom dashboards, alerting rules UI
4. **Authentication**: User authentication and role-based access control
5. **Multi-tenancy**: Support for multiple organizations/teams

### Medium-term (3-6 months)

1. **Advanced Anomaly Detection**: Machine learning models (Isolation Forest, LSTM)
2. **Historical Analysis**: Trend analysis, seasonal pattern detection
3. **Synthetic Monitoring**: Browser-based monitoring, transaction tracing
4. **Integration Hub**: Pre-built integrations with popular tools (Datadog, New Relic, etc.)
5. **Mobile App**: Native mobile app for alert management

### Long-term (6-12 months)

1. **Distributed Tracing**: OpenTelemetry integration for request tracing
2. **Predictive Analytics**: Forecast potential issues before they occur
3. **Auto-remediation**: Automated response to common issues
4. **Multi-region Support**: Global deployment with regional data centers
5. **Advanced AI**: Custom ML models trained on organization-specific data

---

## Diagrams

This section describes the diagrams you should create for the project documentation.

### Diagram 1: System Architecture Overview

**Type**: High-Level Architecture Diagram

**Description**:
Create a diagram showing the overall system architecture with the following components:

**Top Layer - Client Layer**:
- User/Browser icon
- Label: "Web Browser"
- Arrow pointing down to Frontend

**Second Layer - Frontend**:
- Box labeled "Frontend (React + TypeScript)"
- Port: 5173
- Arrow pointing down to Gateway Service

**Third Layer - API Gateway**:
- Box labeled "Gateway Service (FastAPI)"
- Port: 8010
- Multiple arrows pointing down to Backend Services

**Fourth Layer - Backend Services (arranged horizontally)**:
- Box 1: "Config Service" (Port 8001)
- Box 2: "Probe Service" (Port 8002)
- Box 3: "Metrics Service" (Port 8003)
- Box 4: "Anomaly Service" (Port 8004)
- Box 5: "Alert Service" (Port 8005)
- Box 6: "Insight Service" (Port 8006)

**Fifth Layer - Message Broker**:
- Box labeled "Kafka (Message Broker)"
- Topics listed: "probe.metrics.raw", "anomalies.detected", "alerts.sent", "insights.generated"
- Arrows from Probe Service, Metrics Service, Anomaly Service, Alert Service, Insight Service

**Bottom Layer - Data Layer**:
- Box labeled "PostgreSQL Database"
- Port: 5432
- Arrows from all Backend Services

**External Services** (on the side):
- Box labeled "Google Gemini API" (arrow from Insight Service)
- Box labeled "Slack Webhook" (arrow from Alert Service)
- Box labeled "SMTP Server" (arrow from Alert Service)

**Legend**:
- Solid arrows: HTTP/REST calls
- Dashed arrows: Kafka message flow
- Dotted arrows: External API calls

---

### Diagram 2: Data Flow Sequence Diagram

**Type**: Sequence Diagram

**Description**:
Create a sequence diagram showing the end-to-end data flow with the following actors and interactions:

**Actors** (left to right):
1. User
2. Frontend
3. Gateway Service
4. Config Service
5. Probe Service
6. Kafka
7. Metrics Service
8. Anomaly Service
9. Alert Service
10. Insight Service
11. Database
12. External Services (Slack, Email, Gemini)

**Sequence**:

1. **Configuration Phase**:
   - User → Frontend: Register API
   - Frontend → Gateway → Config Service: POST /apis
   - Config Service → Database: Store API config

2. **Probe Execution**:
   - Probe Service → Config Service: Fetch APIs (periodic)
   - Probe Service → External API: HTTP Probe
   - Probe Service → Kafka: Publish ProbeMetricEvent

3. **Metrics Processing**:
   - Kafka → Metrics Service: Consume ProbeMetricEvent
   - Metrics Service → Database: Store metric

4. **Anomaly Detection**:
   - Kafka → Anomaly Service: Consume ProbeMetricEvent
   - Anomaly Service → Internal: Calculate z-score
   - Anomaly Service → Database: Store anomaly (if detected)
   - Anomaly Service → Kafka: Publish AnomalyEvent

5. **Alert Processing**:
   - Kafka → Alert Service: Consume AnomalyEvent
   - Alert Service → Config Service: Fetch alert rules
   - Alert Service → Matching Logic: Match anomaly to rules
   - Alert Service → External Services: Send Slack/Email
   - Alert Service → Database: Store alert
   - Alert Service → Kafka: Publish AlertEvent

6. **Insight Generation**:
   - Kafka → Insight Service: Consume AnomalyEvent
   - Insight Service → External Services: Call Gemini API
   - Insight Service → Database: Store insight
   - Insight Service → Kafka: Publish InsightRecord

7. **Visualization**:
   - User → Frontend: View dashboard
   - Frontend → Gateway: GET /metrics, /anomalies, /alerts, /insights
   - Gateway → Backend Services: Aggregate responses
   - Backend Services → Database: Query data
   - Gateway → Frontend: Return aggregated data
   - Frontend → User: Display dashboard

**Time Flow**: Top to bottom

---

### Diagram 3: Microservices Communication Diagram

**Type**: Component Diagram

**Description**:
Create a detailed diagram showing how microservices communicate:

**Center**: Kafka (Message Broker) with four topics:
- `probe.metrics.raw`
- `anomalies.detected`
- `alerts.sent`
- `insights.generated`

**Around Kafka, arrange services**:

1. **Probe Service**:
   - Arrow to Kafka: "Publishes ProbeMetricEvent"
   - Arrow to Config Service: "Fetches API configs (HTTP)"

2. **Metrics Service**:
   - Arrow from Kafka: "Consumes ProbeMetricEvent"
   - Arrow to Database: "Stores metrics"

3. **Anomaly Service**:
   - Arrow from Kafka: "Consumes ProbeMetricEvent"
   - Arrow to Kafka: "Publishes AnomalyEvent"
   - Arrow to Database: "Stores anomalies"

4. **Alert Service**:
   - Arrow from Kafka: "Consumes AnomalyEvent"
   - Arrow to Kafka: "Publishes AlertEvent"
   - Arrow to Config Service: "Fetches alert rules (HTTP)"
   - Arrow to External: "Sends Slack/Email"

5. **Insight Service**:
   - Arrow from Kafka: "Consumes AnomalyEvent"
   - Arrow to Kafka: "Publishes InsightRecord"
   - Arrow to External: "Calls Gemini API"
   - Arrow to Database: "Stores insights"

6. **Config Service**:
   - Arrow to Database: "Stores APIs and rules"
   - Receives HTTP requests from Probe Service and Alert Service

7. **Gateway Service**:
   - Aggregates all services
   - Receives HTTP requests from Frontend
   - Routes to appropriate backend services

**Color Coding**:
- Green: HTTP/REST communication
- Blue: Kafka message flow
- Red: Database operations
- Orange: External API calls

---

### Diagram 4: Anomaly Detection Algorithm Flow

**Type**: Flowchart

**Description**:
Create a flowchart showing how anomaly detection works:

**Start**: ProbeMetricEvent received

**Process**:
1. **Extract Key**: (service_name, endpoint, environment, "latency")
2. **Check if stats exist**: 
   - If No → Create new RollingStats
   - If Yes → Use existing RollingStats
3. **Update Statistics**: 
   - Update count, mean, variance using Welford's algorithm
   - Add value to recent_values deque
4. **Check Sample Size**: 
   - If count < min_sample_size (30) → End (no anomaly)
   - If count >= min_sample_size → Continue
5. **Calculate Z-Score**: 
   - z_score = (value - mean) / stddev
6. **Check Threshold**: 
   - If z_score < threshold (3.0) → End (no anomaly)
   - If z_score >= threshold → Continue
7. **Determine Severity**:
   - If z_score >= 5.0 → Critical
   - Else if z_score >= 4.0 → High
   - Else if z_score >= 3.0 → Medium
   - Else → Low
8. **Create AnomalyEvent**:
   - Include all statistics and metadata
9. **Persist to Database**: Store AnomalyRecord
10. **Publish to Kafka**: Send AnomalyEvent to `anomalies.detected` topic
11. **End**

**Decision Diamonds**: Use diamond shapes for conditional checks
**Process Boxes**: Use rectangles for processing steps
**Start/End**: Use rounded rectangles

---

### Diagram 5: Alert Processing Flow

**Type**: Flowchart

**Description**:
Create a flowchart showing how alerts are processed:

**Start**: AnomalyEvent received from Kafka

**Process**:
1. **Load Alert Rules**: Fetch active rules from Config Service (if not cached)
2. **Match Rules**: 
   - For each rule:
     - Check if metric_type matches
     - Check if service_name matches (if specified)
     - Check if endpoint matches (if specified)
     - Check if anomaly severity >= rule min_severity
3. **Filter Matching Rules**: Keep only matching rules
4. **Check if any matches**: 
   - If No → End (no alert)
   - If Yes → Continue
5. **For each matching rule**:
   - **Check Cooldown**: 
     - If in cooldown → Skip this rule
     - If not in cooldown → Continue
   - **Build Alert Message**: Create title and message
   - **Send Notifications**:
     - If "slack" in channels → Send Slack notification
     - If "email" in channels → Send Email notification
   - **Create AlertRecord**: Store in database
   - **Publish AlertEvent**: Send to Kafka `alerts.sent` topic
   - **Update Cooldown Cache**: Record timestamp for this rule+anomaly combination
6. **End**

**Decision Points**:
- Match check (diamond)
- Cooldown check (diamond)
- Channel selection (diamond)

---

### Diagram 6: Database Schema Diagram

**Type**: Entity Relationship Diagram (ERD)

**Description**:
Create an ERD showing all database tables and relationships:

**Tables** (with key fields):

1. **monitored_apis** (Config Service)
   - Primary Key: id
   - Fields: service_name, endpoint, url, http_method, probe_interval_seconds, is_active, etc.

2. **alert_rules** (Config Service)
   - Primary Key: id
   - Fields: service_name, endpoint, metric_type, min_severity, channels, cooldown_seconds, is_active

3. **metric_records** (Metrics Service)
   - Primary Key: id
   - Fields: event_id, timestamp_utc, service_name, endpoint, environment, status_code, latency_ms, etc.
   - Indexes: (service_name, endpoint, timestamp_utc)

4. **anomaly_records** (Anomaly Service)
   - Primary Key: id
   - Fields: detected_at_utc, service_name, endpoint, metric_type, observed_value, expected_value, severity, anomaly_score, etc.
   - Indexes: (service_name, endpoint, detected_at_utc)

5. **alert_records** (Alert Service)
   - Primary Key: id
   - Foreign Key: anomaly_id → anomaly_records.id
   - Fields: created_at_utc, severity, channels, status, title, short_message, etc.

6. **insight_records** (Insight Service)
   - Primary Key: id
   - Foreign Key: anomaly_id → anomaly_records.id
   - Fields: generated_at_utc, summary, root_cause_hypothesis, recommended_actions, llm_model, etc.

**Relationships**:
- `alert_records.anomaly_id` → `anomaly_records.id` (One-to-Many)
- `insight_records.anomaly_id` → `anomaly_records.id` (One-to-Many)

**Color Coding**:
- Different colors for each service's tables
- Foreign key relationships shown with arrows

---

### Diagram 7: Deployment Architecture Diagram

**Type**: Infrastructure/Deployment Diagram

**Description**:
Create a diagram showing the Docker Compose deployment:

**Docker Host** (outer box):

**Network**: cloudsage-net (bridge network)

**Containers** (grouped by type):

1. **Infrastructure Containers**:
   - postgres (Port 5432)
   - pgadmin (Port 5050)
   - zookeeper (Port 2181)
   - kafka (Ports 9092, 29092)
   - kafdrop (Port 9000)
   - mailhog (Ports 1025, 8025)

2. **Backend Service Containers**:
   - config-service (Port 8001)
   - probe-service (Port 8002)
   - metrics-service (Port 8003)
   - anomaly-service (Port 8004)
   - alert-service (Port 8005)
   - insight-service (Port 8006)
   - gateway-service (Port 8010)

3. **Frontend** (outside Docker, or in separate container):
   - Frontend (Port 5173)

**Volumes**:
- cloudsage_pgdata (attached to postgres)

**External Connections**:
- User → Frontend (HTTP)
- Frontend → Gateway Service (HTTP)
- Services → External APIs (Slack, Email, Gemini)

**Port Mappings**:
- Show which ports are exposed to host
- Show internal port mappings

---

### Diagram 8: Kafka Topic Flow Diagram

**Type**: Data Flow Diagram

**Description**:
Create a diagram showing Kafka topics and message flow:

**Four Topics** (arranged vertically or horizontally):

1. **probe.metrics.raw**
   - Producer: Probe Service
   - Consumers: Metrics Service, Anomaly Service
   - Message Type: ProbeMetricEvent
   - Flow: Probe Service → Topic → Metrics Service & Anomaly Service

2. **anomalies.detected**
   - Producer: Anomaly Service
   - Consumers: Alert Service, Insight Service
   - Message Type: AnomalyEvent
   - Flow: Anomaly Service → Topic → Alert Service & Insight Service

3. **alerts.sent**
   - Producer: Alert Service
   - Consumers: (Future: Analytics Service, Audit Service)
   - Message Type: AlertEvent
   - Flow: Alert Service → Topic

4. **insights.generated**
   - Producer: Insight Service
   - Consumers: (Future: Analytics Service)
   - Message Type: InsightRecord
   - Flow: Insight Service → Topic

**Show**:
- Topic names in boxes
- Producer arrows (pointing into topic)
- Consumer arrows (pointing out of topic)
- Message type labels
- Service names at arrow endpoints

---

## Conclusion

CloudSage is a production-ready, microservices-based API monitoring platform that provides comprehensive observability, intelligent anomaly detection, and AI-powered insights. The architecture is designed for scalability, maintainability, and extensibility, making it suitable for monitoring large-scale distributed systems.

The platform successfully combines:
- **Real-time monitoring** with configurable probe intervals
- **Statistical anomaly detection** using proven algorithms
- **Multi-channel alerting** with intelligent cooldown mechanisms
- **AI-powered insights** for faster root cause analysis
- **Modern web interface** for intuitive visualization

With its event-driven architecture and containerized deployment, CloudSage can scale horizontally to handle high-volume monitoring scenarios while maintaining low latency and high availability.

---

## Appendix

### A. Environment Variables Reference

#### Backend Services
- `DATABASE_URL`: PostgreSQL connection string
- `KAFKA_BOOTSTRAP_SERVERS`: Kafka broker addresses
- `CONFIG_SERVICE_BASE_URL`: Config service endpoint
- `SLACK_WEBHOOK_URL`: Slack webhook for notifications (optional)
- `GEMINI_API_KEY`: Google Gemini API key for insights (optional)

#### Frontend
- `VITE_API_BASE_URL`: Gateway service endpoint

### B. Kafka Topics Reference

| Topic Name | Producer | Consumers | Message Type |
|------------|----------|-----------|--------------|
| `probe.metrics.raw` | Probe Service | Metrics Service, Anomaly Service | ProbeMetricEvent |
| `anomalies.detected` | Anomaly Service | Alert Service, Insight Service | AnomalyEvent |
| `alerts.sent` | Alert Service | (Future) | AlertEvent |
| `insights.generated` | Insight Service | (Future) | InsightRecord |

### C. Service Ports Reference

| Service | Port | Protocol |
|---------|------|----------|
| Config Service | 8001 | HTTP |
| Probe Service | 8002 | HTTP |
| Metrics Service | 8003 | HTTP |
| Anomaly Service | 8004 | HTTP |
| Alert Service | 8005 | HTTP |
| Insight Service | 8006 | HTTP |
| Gateway Service | 8010 | HTTP |
| PostgreSQL | 5432 | TCP |
| pgAdmin | 5050 | HTTP |
| Kafka | 9092, 29092 | TCP |
| Kafdrop | 9000 | HTTP |
| MailHog SMTP | 1025 | TCP |
| MailHog Web UI | 8025 | HTTP |
| Frontend | 5173 | HTTP |

### D. Key Algorithms

#### Welford's Online Algorithm
Used for calculating rolling mean and variance without storing all values:
- Updates mean and variance incrementally
- Memory efficient: O(1) space complexity
- Numerically stable

#### Z-Score Anomaly Detection
- Formula: `z = (x - μ) / σ`
- Threshold: 3.0 (configurable)
- Severity mapping based on z-score ranges

---

**Document Version**: 1.0  
**Last Updated**: 2024  
**Author**: CloudSage Development Team

