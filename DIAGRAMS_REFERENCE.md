# CloudSage - Diagrams Reference Guide

This document provides detailed descriptions for all diagrams required for the CloudSage project documentation. Use this as a reference when creating the diagrams.

---

## Diagram 1: System Architecture Overview

**Type**: High-Level Architecture Diagram  
**Tool Recommendation**: Draw.io, Lucidchart, or similar  
**Complexity**: Medium

### Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                              │
│  [User/Browser Icon]                                         │
│  Web Browser                                                 │
└───────────────────────┬─────────────────────────────────────┘
                        │ HTTP
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                        │
│  ┌──────────────────────────────────────┐                   │
│  │  Frontend (React + TypeScript)       │                   │
│  │  Port: 5173                          │                   │
│  └───────────────────┬──────────────────┘                   │
└──────────────────────┼──────────────────────────────────────┘
                       │ HTTP/REST
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    API GATEWAY LAYER                         │
│  ┌──────────────────────────────────────┐                   │
│  │  Gateway Service (FastAPI)           │                   │
│  │  Port: 8010                          │                   │
│  └───────┬──────┬──────┬──────┬──────┬──┘                   │
└──────────┼──────┼──────┼──────┼──────┼──────────────────────┘
           │      │      │      │      │
           │      │      │      │      │
┌──────────┼──────┼──────┼──────┼──────┼──────────────────────┐
│          │      │      │      │      │  BUSINESS LOGIC      │
│  ┌───────▼──┐ ┌─▼─────▼─┐ ┌──▼──────▼─┐ ┌──▼──────▼─┐      │
│  │ Config  │ │  Probe  │ │  Metrics  │ │  Anomaly  │      │
│  │ Service │ │ Service │ │  Service  │ │  Service  │      │
│  │ :8001   │ │ :8002   │ │  :8003    │ │  :8004    │      │
│  └────┬────┘ └────┬────┘ └─────┬─────┘ └─────┬─────┘      │
│       │           │             │             │             │
│  ┌────▼───────────▼─────────────▼─────────────▼─────┐      │
│  │  Alert Service  │  Insight Service                │      │
│  │  :8005          │  :8006                          │      │
│  └─────────────────┴─────────────────────────────────┘      │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        │ Kafka Messages
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    MESSAGE BROKER LAYER                      │
│  ┌──────────────────────────────────────┐                   │
│  │  Kafka (Message Broker)              │                   │
│  │  Topics:                             │                   │
│  │  • probe.metrics.raw                 │                   │
│  │  • anomalies.detected                │                   │
│  │  • alerts.sent                       │                   │
│  │  • insights.generated                │                   │
│  └──────────────────────────────────────┘                   │
└───────────────────────┬──────────────────────────────────────┘
                        │
                        │ Database Operations
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                    DATA LAYER                                │
│  ┌──────────────────────────────────────┐                   │
│  │  PostgreSQL Database                 │                   │
│  │  Port: 5432                          │                   │
│  │  Database: cloudsage_db              │                   │
│  └──────────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────────┘

External Services (on the side):
┌─────────────────┐  ┌──────────────┐  ┌──────────────┐
│ Google Gemini   │  │ Slack        │  │ SMTP Server  │
│ API             │  │ Webhook      │  │ (MailHog)    │
└────────┬────────┘  └──────┬───────┘  └──────┬───────┘
         │                  │                  │
         └──────────────────┴──────────────────┘
                            │
                    ┌───────▼────────┐
                    │ Insight Service│
                    │ Alert Service  │
                    └────────────────┘
```

### Key Elements to Include

1. **Layers**: Clearly separate Client, Presentation, Gateway, Business Logic, Message Broker, and Data layers
2. **Service Boxes**: Each service in a box with port number
3. **Arrows**:
   - Solid arrows: HTTP/REST calls
   - Dashed arrows: Kafka message flow
   - Dotted arrows: External API calls
4. **Kafka Topics**: List all four topics clearly
5. **External Services**: Show Google Gemini, Slack, and SMTP separately

---

## Diagram 2: Data Flow Sequence Diagram

**Type**: Sequence Diagram  
**Tool Recommendation**: PlantUML, Mermaid, or Draw.io  
**Complexity**: High

### Actors (Left to Right)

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

### Sequence Flow

```
User → Frontend: 1. Register API
Frontend → Gateway: 2. POST /apis
Gateway → Config Service: 3. POST /apis
Config Service → Database: 4. Store API config
Config Service → Gateway: 5. Return success
Gateway → Frontend: 6. Return success
Frontend → User: 7. Show confirmation

Probe Service → Config Service: 8. Fetch APIs (periodic)
Config Service → Probe Service: 9. Return API list
Probe Service → External API: 10. HTTP Probe
External API → Probe Service: 11. Response (status, latency)
Probe Service → Kafka: 12. Publish ProbeMetricEvent

Kafka → Metrics Service: 13. Consume ProbeMetricEvent
Metrics Service → Database: 14. Store metric
Kafka → Anomaly Service: 15. Consume ProbeMetricEvent
Anomaly Service → Anomaly Service: 16. Calculate z-score
Anomaly Service → Database: 17. Store anomaly (if detected)
Anomaly Service → Kafka: 18. Publish AnomalyEvent

Kafka → Alert Service: 19. Consume AnomalyEvent
Alert Service → Config Service: 20. Fetch alert rules
Config Service → Alert Service: 21. Return rules
Alert Service → Alert Service: 22. Match anomaly to rules
Alert Service → Slack: 23. Send notification
Alert Service → Email: 24. Send notification
Alert Service → Database: 25. Store alert
Alert Service → Kafka: 26. Publish AlertEvent

Kafka → Insight Service: 27. Consume AnomalyEvent
Insight Service → Gemini API: 28. Generate insight
Gemini API → Insight Service: 29. Return insight
Insight Service → Database: 30. Store insight
Insight Service → Kafka: 31. Publish InsightRecord

User → Frontend: 32. View dashboard
Frontend → Gateway: 33. GET /metrics, /anomalies, /alerts
Gateway → Metrics Service: 34. GET /metrics/recent
Gateway → Anomaly Service: 35. GET /anomalies/recent
Gateway → Alert Service: 36. GET /alerts/recent
Metrics Service → Database: 37. Query metrics
Anomaly Service → Database: 38. Query anomalies
Alert Service → Database: 39. Query alerts
Metrics Service → Gateway: 40. Return metrics
Anomaly Service → Gateway: 41. Return anomalies
Alert Service → Gateway: 42. Return alerts
Gateway → Frontend: 43. Return aggregated data
Frontend → User: 44. Display dashboard
```

### Formatting Notes

- Use lifelines (vertical dashed lines) for each actor
- Use activation boxes on lifelines to show active periods
- Use arrows with labels for messages
- Group related operations with notes/boxes
- Show time flow from top to bottom

---

## Diagram 3: Microservices Communication Diagram

**Type**: Component/Communication Diagram  
**Tool Recommendation**: Draw.io, C4 Model tools  
**Complexity**: Medium

### Layout

```
                    ┌─────────────────┐
                    │  Gateway Service│
                    │     :8010       │
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│ Config Service │  │  Probe Service  │  │ Metrics Service│
│     :8001      │  │     :8002       │  │     :8003      │
└───────┬────────┘  └────────┬────────┘  └───────┬────────┘
        │                    │                    │
        │                    │                    │
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
                    ┌────────▼────────┐
                    │      Kafka      │
                    │  Message Broker │
                    │                 │
                    │ Topics:         │
                    │ • probe.metrics.raw│
                    │ • anomalies.detected│
                    │ • alerts.sent   │
                    │ • insights.generated│
                    └────────┬────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        │                    │                    │
┌───────▼────────┐  ┌────────▼────────┐  ┌───────▼────────┐
│Anomaly Service │  │ Alert Service   │  │Insight Service │
│     :8004      │  │     :8005       │  │     :8006      │
└───────┬────────┘  └────────┬────────┘  └───────┬────────┘
        │                    │                    │
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
                    ┌────────▼────────┐
                    │   PostgreSQL    │
                    │   Database      │
                    │     :5432       │
                    └─────────────────┘

External Services:
        ┌──────────┐  ┌──────────┐  ┌──────────┐
        │  Gemini  │  │  Slack   │  │   Email  │
        │   API    │  │ Webhook  │  │   SMTP   │
        └────┬─────┘  └────┬─────┘  └────┬─────┘
             │             │             │
             └─────────────┴─────────────┘
                           │
                  ┌────────▼────────┐
                  │ Insight Service │
                  │ Alert Service   │
                  └─────────────────┘
```

### Communication Types

1. **HTTP/REST** (Green arrows):
   - Gateway → All services
   - Probe Service → Config Service
   - Alert Service → Config Service

2. **Kafka Messages** (Blue arrows):
   - Probe Service → Kafka (probe.metrics.raw)
   - Kafka → Metrics Service (probe.metrics.raw)
   - Kafka → Anomaly Service (probe.metrics.raw)
   - Anomaly Service → Kafka (anomalies.detected)
   - Kafka → Alert Service (anomalies.detected)
   - Kafka → Insight Service (anomalies.detected)
   - Alert Service → Kafka (alerts.sent)
   - Insight Service → Kafka (insights.generated)

3. **Database Operations** (Red arrows):
   - All services → PostgreSQL

4. **External APIs** (Orange arrows):
   - Insight Service → Gemini API
   - Alert Service → Slack Webhook
   - Alert Service → SMTP Server

---

## Diagram 4: Anomaly Detection Algorithm Flow

**Type**: Flowchart  
**Tool Recommendation**: Draw.io, Lucidchart, or PlantUML  
**Complexity**: Medium

### Flowchart Structure

```
                    [START]
                      │
                      ▼
        ┌─────────────────────────┐
        │ Receive ProbeMetricEvent│
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Extract Key:            │
        │ (service_name,          │
        │  endpoint,              │
        │  environment,           │
        │  "latency")             │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Stats exist for key?    │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                │         ▼
                │ ┌───────────────┐
                │ │ Create new    │
                │ │ RollingStats  │
                │ └───────┬───────┘
                │         │
                └─────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Update Statistics:      │
        │ • count++               │
        │ • Update mean (Welford) │
        │ • Update variance       │
        │ • Add to recent_values  │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ count >= min_sample_size│
        │ (30)?                   │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                │         ▼
                │    [END - No Anomaly]
                │
                ▼
        ┌─────────────────────────┐
        │ Calculate Z-Score:      │
        │ z = (value - mean) /    │
        │     stddev              │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ z_score >= threshold    │
        │ (3.0)?                  │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                │         ▼
                │    [END - No Anomaly]
                │
                ▼
        ┌─────────────────────────┐
        │ Determine Severity:     │
        │ • z >= 5.0 → Critical   │
        │ • z >= 4.0 → High       │
        │ • z >= 3.0 → Medium     │
        │ • else → Low            │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Create AnomalyEvent:    │
        │ • Include statistics    │
        │ • Include metadata      │
        │ • Set severity          │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Persist to Database:    │
        │ Store AnomalyRecord     │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Publish to Kafka:       │
        │ Send to                 │
        │ anomalies.detected      │
        └─────────────┬───────────┘
                      │
                      ▼
                    [END]
```

### Shape Guidelines

- **Rounded Rectangle**: Start/End
- **Rectangle**: Process steps
- **Diamond**: Decision points
- **Parallelogram**: Input/Output (optional)

---

## Diagram 5: Alert Processing Flow

**Type**: Flowchart  
**Tool Recommendation**: Draw.io, Lucidchart  
**Complexity**: Medium

### Flowchart Structure

```
                    [START]
                      │
                      ▼
        ┌─────────────────────────┐
        │ Receive AnomalyEvent    │
        │ from Kafka              │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Load Alert Rules:       │
        │ Fetch from Config       │
        │ Service (if not cached) │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Match Rules:            │
        │ For each rule:          │
        │ • Check metric_type     │
        │ • Check service_name    │
        │ • Check endpoint        │
        │ • Check severity        │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Filter Matching Rules   │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Any matching rules?     │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                │         ▼
                │    [END - No Alert]
                │
                ▼
        ┌─────────────────────────┐
        │ For each matching rule: │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Check Cooldown:         │
        │ Last alert time +       │
        │ cooldown_seconds < now? │
        └───────┬─────────┬───────┘
                │         │
            No  │         │ Yes
                │         │
                │         ▼
                │    [Skip Rule]
                │         │
                │         └──┐
                │            │
                ▼            │
        ┌─────────────────────────┐
        │ Build Alert Message:    │
        │ • Title                 │
        │ • Short message         │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Send Notifications:     │
        │                         │
        │ "slack" in channels?    │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                ▼         │
        ┌─────────────┐  │
        │ Send Slack  │  │
        │ Notification│  │
        └───────┬─────┘  │
                │        │
                └────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ "email" in channels?    │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                ▼         │
        ┌─────────────┐  │
        │ Send Email  │  │
        │ Notification│  │
        └───────┬─────┘  │
                │        │
                └────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Create AlertRecord:     │
        │ Store in Database       │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Publish AlertEvent:     │
        │ Send to alerts.sent     │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ Update Cooldown Cache:  │
        │ Record timestamp        │
        └─────────────┬───────────┘
                      │
                      ▼
        ┌─────────────────────────┐
        │ More rules to process?  │
        └───────┬─────────┬───────┘
                │         │
            Yes │         │ No
                │         │
                │         ▼
                │      [END]
                │
                └─────────┐
                          │
                          └───┐
                              │
                              ▼
                    [Loop back to rule processing]
```

---

## Diagram 6: Database Schema Diagram (ERD)

**Type**: Entity Relationship Diagram  
**Tool Recommendation**: dbdiagram.io, Draw.io, or Lucidchart  
**Complexity**: Medium

### Table Layout

```
┌─────────────────────────────────────────────────────────┐
│              CONFIG SERVICE TABLES                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────┐                      │
│  │     monitored_apis           │                      │
│  ├──────────────────────────────┤                      │
│  │ PK  id (UUID)                │                      │
│  │     service_name (String)    │                      │
│  │     endpoint (String)        │                      │
│  │     environment (String)     │                      │
│  │     url (String)             │                      │
│  │     http_method (String)     │                      │
│  │     headers (JSON)           │                      │
│  │     body_template (String)   │                      │
│  │     probe_interval_seconds   │                      │
│  │     timeout_ms (Integer)     │                      │
│  │     domain (String)          │                      │
│  │     category (String)        │                      │
│  │     is_active (Boolean)      │                      │
│  │     created_at_utc           │                      │
│  │     updated_at_utc           │                      │
│  └──────────────────────────────┘                      │
│                                                         │
│  ┌──────────────────────────────┐                      │
│  │     alert_rules              │                      │
│  ├──────────────────────────────┤                      │
│  │ PK  id (UUID)                │                      │
│  │     service_name (String)    │                      │
│  │     endpoint (String)        │                      │
│  │     metric_type (String)     │                      │
│  │     min_severity (String)    │                      │
│  │     channels (JSON Array)    │                      │
│  │     cooldown_seconds         │                      │
│  │     is_active (Boolean)      │                      │
│  │     created_at_utc           │                      │
│  │     updated_at_utc           │                      │
│  └──────────────────────────────┘                      │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              METRICS SERVICE TABLES                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────┐                      │
│  │     metric_records           │                      │
│  ├──────────────────────────────┤                      │
│  │ PK  id (UUID)                │                      │
│  │     event_id (UUID)          │                      │
│  │     timestamp_utc            │                      │
│  │     service_name (String)    │                      │
│  │     endpoint (String)        │                      │
│  │     environment (String)     │                      │
│  │     region (String)          │                      │
│  │     request_method (String)  │                      │
│  │     status_code (Integer)    │                      │
│  │     success (Boolean)        │                      │
│  │     latency_ms (Integer)     │                      │
│  │     payload_hash (String)    │                      │
│  │     probe_id (UUID)          │                      │
│  │     tags (JSON)              │                      │
│  │                              │                      │
│  │ INDEX (service_name,         │                      │
│  │        endpoint,             │                      │
│  │        timestamp_utc)        │                      │
│  └──────────────────────────────┘                      │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              ANOMALY SERVICE TABLES                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────┐                      │
│  │     anomaly_records          │                      │
│  ├──────────────────────────────┤                      │
│  │ PK  id (UUID)                │                      │
│  │     detected_at_utc          │                      │
│  │     window_start_utc         │                      │
│  │     window_end_utc           │                      │
│  │     service_name (String)    │                      │
│  │     endpoint (String)        │                      │
│  │     environment (String)     │                      │
│  │     metric_type (String)     │                      │
│  │     observed_value (Float)   │                      │
│  │     expected_value (Float)   │                      │
│  │     units (String)           │                      │
│  │     anomaly_score (Float)    │                      │
│  │     severity (String)        │                      │
│  │     algorithm (String)       │                      │
│  │     supporting_stats (JSON)  │                      │
│  │     tags (JSON)              │                      │
│  │                              │                      │
│  │ INDEX (service_name,         │                      │
│  │        endpoint,             │                      │
│  │        detected_at_utc)      │                      │
│  └──────────────────────────────┘                      │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              ALERT SERVICE TABLES                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌──────────────────────────────┐                      │
│  │     alert_records            │                      │
│  ├──────────────────────────────┤                      │
│  │ PK  id (UUID)                │                      │
│  │ FK  anomaly_id (UUID) ───────┼──┐                   │
│  │     created_at_utc           │  │                   │
│  │     severity (String)        │  │                   │
│  │     channels (JSON Array)    │  │                   │
│  │     status (String)          │  │                   │
│  │     title (String)           │  │                   │
│  │     short_message (String)   │  │                   │
│  │     details_url (String)     │  │                   │
│  │     targets (JSON)           │  │                   │
│  └──────────────────────────────┘  │                   │
│                                    │                   │
└────────────────────────────────────┼───────────────────┘
                                     │
                                     │ 1:N
                                     │
┌────────────────────────────────────┼───────────────────┐
│              INSIGHT SERVICE       │                   │
│              TABLES                │                   │
├────────────────────────────────────┼───────────────────┤
│                                    │                   │
│  ┌──────────────────────────────┐  │                   │
│  │     insight_records          │  │                   │
│  ├──────────────────────────────┤  │                   │
│  │ PK  id (UUID)                │  │                   │
│  │ FK  anomaly_id (UUID) ───────┼──┘                   │
│  │     generated_at_utc         │                      │
│  │     summary (String)         │                      │
│  │     root_cause_hypothesis    │                      │
│  │         (JSON Array)         │                      │
│  │     recommended_actions      │                      │
│  │         (JSON Array)         │                      │
│  │     llm_model (String)       │                      │
│  │     prompt_version (String)  │                      │
│  │     raw_context (JSON)       │                      │
│  └──────────────────────────────┘                      │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Relationship Details

- **anomaly_records.id** (1) ←→ (N) **alert_records.anomaly_id**
- **anomaly_records.id** (1) ←→ (N) **insight_records.anomaly_id**

### Color Coding

- Config Service tables: Light Blue
- Metrics Service tables: Light Green
- Anomaly Service tables: Light Yellow
- Alert Service tables: Light Orange
- Insight Service tables: Light Purple

---

## Diagram 7: Deployment Architecture Diagram

**Type**: Infrastructure/Deployment Diagram  
**Tool Recommendation**: Draw.io, Lucidchart  
**Complexity**: Medium

### Layout

```
┌─────────────────────────────────────────────────────────────┐
│                    DOCKER HOST                              │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │              Docker Network: cloudsage-net            │ │
│  │                  (Bridge Network)                     │ │
│  │                                                       │ │
│  │  ┌─────────────────────────────────────────────────┐ │ │
│  │  │         INFRASTRUCTURE CONTAINERS                │ │ │
│  │  ├─────────────────────────────────────────────────┤ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │ │ │
│  │  │  │ postgres │  │ pgadmin  │  │zookeeper │     │ │ │
│  │  │  │  :5432   │  │  :5050   │  │  :2181   │     │ │ │
│  │  │  └──────────┘  └──────────┘  └──────────┘     │ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │ │ │
│  │  │  │  kafka   │  │  kafdrop │  │ mailhog  │     │ │ │
│  │  │  │:9092     │  │  :9000   │  │:1025,8025│     │ │ │
│  │  │  │:29092    │  │          │  │          │     │ │ │
│  │  │  └──────────┘  └──────────┘  └──────────┘     │ │ │
│  │  │                                                 │ │ │
│  │  └─────────────────────────────────────────────────┘ │ │
│  │                                                       │ │
│  │  ┌─────────────────────────────────────────────────┐ │ │
│  │  │         BACKEND SERVICE CONTAINERS               │ │ │
│  │  ├─────────────────────────────────────────────────┤ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │ │ │
│  │  │  │  config  │  │  probe   │  │ metrics  │     │ │ │
│  │  │  │  :8001   │  │  :8002   │  │  :8003   │     │ │ │
│  │  │  └──────────┘  └──────────┘  └──────────┘     │ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────┐  ┌──────────┐  ┌──────────┐     │ │ │
│  │  │  │ anomaly  │  │  alert   │  │ insight  │     │ │ │
│  │  │  │  :8004   │  │  :8005   │  │  :8006   │     │ │ │
│  │  │  └──────────┘  └──────────┘  └──────────┘     │ │ │
│  │  │                                                 │ │ │
│  │  │  ┌──────────┐                                  │ │ │
│  │  │  │ gateway  │                                  │ │ │
│  │  │  │  :8010   │                                  │ │ │
│  │  │  └──────────┘                                  │ │ │
│  │  │                                                 │ │ │
│  │  └─────────────────────────────────────────────────┘ │ │
│  │                                                       │ │
│  │  ┌─────────────────────────────────────────────────┐ │ │
│  │  │              DOCKER VOLUMES                      │ │ │
│  │  ├─────────────────────────────────────────────────┤ │ │
│  │  │                                                 │ │ │
│  │  │  cloudsage_pgdata ──────┐                       │ │ │
│  │  │                         │                       │ │ │
│  │  │                         ▼                       │ │ │
│  │  │                    postgres                     │ │ │
│  │  │                                                 │ │ │
│  │  └─────────────────────────────────────────────────┘ │ │
│  │                                                       │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Port Mappings
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   Frontend   │   │   User       │   │   External   │
│   :5173      │   │   Browser    │   │   Services   │
│              │   │              │   │   (Slack,    │
│  (Optional:  │   │              │   │    Gemini)   │
│   Container) │   │              │   │              │
└──────────────┘   └──────────────┘   └──────────────┘
```

### Port Mappings Table

| Container | Internal Port | External Port | Protocol |
|-----------|---------------|---------------|----------|
| postgres | 5432 | 5432 | TCP |
| pgadmin | 80 | 5050 | HTTP |
| zookeeper | 2181 | 2181 | TCP |
| kafka | 9092, 29092 | 9092, 29092 | TCP |
| kafdrop | 9000 | 9000 | HTTP |
| mailhog | 1025, 8025 | 1025, 8025 | TCP/HTTP |
| config-service | 8001 | 8001 | HTTP |
| probe-service | 8002 | 8002 | HTTP |
| metrics-service | 8003 | 8003 | HTTP |
| anomaly-service | 8004 | 8004 | HTTP |
| alert-service | 8005 | 8005 | HTTP |
| insight-service | 8006 | 8006 | HTTP |
| gateway-service | 8010 | 8010 | HTTP |

---

## Diagram 8: Kafka Topic Flow Diagram

**Type**: Data Flow Diagram  
**Tool Recommendation**: Draw.io, Lucidchart  
**Complexity**: Low-Medium

### Layout

```
┌─────────────────────────────────────────────────────────────┐
│                    KAFKA MESSAGE BROKER                     │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │                                                       │ │
│  │  ┌──────────────────────────────────────────────┐    │ │
│  │  │  Topic: probe.metrics.raw                    │    │ │
│  │  │  Message Type: ProbeMetricEvent              │    │ │
│  │  │                                              │    │ │
│  │  │  ┌──────────────┐                            │    │ │
│  │  │  │  Producer:   │                            │    │ │
│  │  │  │  Probe       │                            │    │ │
│  │  │  │  Service     │                            │    │ │
│  │  │  └──────┬───────┘                            │    │ │
│  │  │         │                                     │    │ │
│  │  │         ▼                                     │    │ │
│  │  │  ┌──────────────┐  ┌──────────────┐         │    │ │
│  │  │  │  Consumer:   │  │  Consumer:   │         │    │ │
│  │  │  │  Metrics     │  │  Anomaly     │         │    │ │
│  │  │  │  Service     │  │  Service     │         │    │ │
│  │  │  └──────────────┘  └──────────────┘         │    │ │
│  │  └──────────────────────────────────────────────┘    │ │
│  │                                                       │ │
│  │  ┌──────────────────────────────────────────────┐    │ │
│  │  │  Topic: anomalies.detected                   │    │ │
│  │  │  Message Type: AnomalyEvent                  │    │ │
│  │  │                                              │    │ │
│  │  │  ┌──────────────┐                            │    │ │
│  │  │  │  Producer:   │                            │    │ │
│  │  │  │  Anomaly     │                            │    │ │
│  │  │  │  Service     │                            │    │ │
│  │  │  └──────┬───────┘                            │    │ │
│  │  │         │                                     │    │ │
│  │  │         ▼                                     │    │ │
│  │  │  ┌──────────────┐  ┌──────────────┐         │    │ │
│  │  │  │  Consumer:   │  │  Consumer:   │         │    │ │
│  │  │  │  Alert       │  │  Insight     │         │    │ │
│  │  │  │  Service     │  │  Service     │         │    │ │
│  │  │  └──────────────┘  └──────────────┘         │    │ │
│  │  └──────────────────────────────────────────────┘    │ │
│  │                                                       │ │
│  │  ┌──────────────────────────────────────────────┐    │ │
│  │  │  Topic: alerts.sent                          │    │ │
│  │  │  Message Type: AlertEvent                    │    │ │
│  │  │                                              │    │ │
│  │  │  ┌──────────────┐                            │    │ │
│  │  │  │  Producer:   │                            │    │ │
│  │  │  │  Alert       │                            │    │ │
│  │  │  │  Service     │                            │    │ │
│  │  │  └──────────────┘                            │    │ │
│  │  │                                              │    │ │
│  │  │  (Future Consumers: Analytics, Audit)       │    │ │
│  │  └──────────────────────────────────────────────┘    │ │
│  │                                                       │ │
│  │  ┌──────────────────────────────────────────────┐    │ │
│  │  │  Topic: insights.generated                   │    │ │
│  │  │  Message Type: InsightRecord                 │    │ │
│  │  │                                              │    │ │
│  │  │  ┌──────────────┐                            │    │ │
│  │  │  │  Producer:   │                            │    │ │
│  │  │  │  Insight     │                            │    │ │
│  │  │  │  Service     │                            │    │ │
│  │  │  └──────────────┘                            │    │ │
│  │  │                                              │    │ │
│  │  │  (Future Consumers: Analytics)              │    │ │
│  │  └──────────────────────────────────────────────┘    │ │
│  │                                                       │ │
│  └───────────────────────────────────────────────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Message Flow Direction

- **Producers**: Arrows pointing INTO topics
- **Consumers**: Arrows pointing OUT OF topics
- **Color Coding**:
  - Producers: Green
  - Consumers: Blue
  - Topics: Gray boxes

---

## Diagram Creation Tips

### General Guidelines

1. **Consistency**: Use consistent colors, shapes, and styles across all diagrams
2. **Labels**: Always label components clearly with names and ports
3. **Legends**: Include legends for color coding and arrow types
4. **Spacing**: Maintain adequate spacing for readability
5. **Alignment**: Align components neatly for professional appearance

### Tool-Specific Recommendations

#### Draw.io / diagrams.net
- Use the "AWS" or "Azure" shapes for cloud/infrastructure diagrams
- Use "Database" shapes for database diagrams
- Use "Flowchart" shapes for flowcharts
- Export as PNG or SVG for high quality

#### PlantUML
- Great for sequence diagrams and flowcharts
- Text-based, version-controllable
- Can be embedded in documentation

#### Lucidchart
- Professional templates available
- Good collaboration features
- Export options for various formats

#### Mermaid
- Text-based diagramming
- Can be embedded in Markdown
- Good for simple diagrams

### Color Scheme Suggestions

- **Services**: Light blue (#E3F2FD)
- **Databases**: Light green (#E8F5E9)
- **Kafka**: Light orange (#FFF3E0)
- **External Services**: Light purple (#F3E5F5)
- **HTTP/REST**: Green arrows
- **Kafka Messages**: Blue arrows
- **Database Operations**: Red arrows
- **External APIs**: Orange arrows

---

## Summary

You need to create **8 diagrams**:

1. ✅ System Architecture Overview
2. ✅ Data Flow Sequence Diagram
3. ✅ Microservices Communication Diagram
4. ✅ Anomaly Detection Algorithm Flow
5. ✅ Alert Processing Flow
6. ✅ Database Schema Diagram (ERD)
7. ✅ Deployment Architecture Diagram
8. ✅ Kafka Topic Flow Diagram

Each diagram description includes:
- Layout structure
- Component details
- Relationships
- Color coding suggestions
- Formatting guidelines

Use the descriptions above as a blueprint when creating your diagrams. Good luck!

