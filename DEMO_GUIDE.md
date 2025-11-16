# CloudSage Demo Guide

## Pre-Demo Checklist

### 1. Ensure All Services Are Running

```bash
# Navigate to project root
cd /Users/shaquib.bharucha/IITJ/SDE/CloudSage

# Check if all services are up
docker compose ps

# If not running, start everything
docker compose up -d

# Wait for services to be healthy (about 30 seconds)
sleep 30

# Verify gateway is accessible
curl http://localhost:8010/health
```

### 2. Start Frontend (if not already running)

```bash
cd Frontend
npm run dev
# Frontend should be accessible at http://localhost:5173
```

### 3. Verify System Health

- Gateway: http://localhost:8010/health
- Frontend: http://localhost:5173
- MailHog (for email alerts): http://localhost:8025

---

## Demo Flow (15-20 minutes)

### **Part 1: Introduction & Architecture Overview (2-3 min)**

**What to say:**
- "CloudSage is a microservices-based observability platform for monitoring API health"
- "It consists of 7 microservices: config, probe, metrics, anomaly, alert, insight, and gateway"
- "The frontend is a React + TypeScript dashboard that provides real-time monitoring"

**Show:**
- Open the frontend dashboard (http://localhost:5173)
- Point out the navigation: Quick Test, Dashboard, Insights
- Mention the tech stack: React, TypeScript, Tailwind CSS, Recharts

---

### **Part 2: Quick Test Run - End-to-End Flow (5-7 min)**

**Step 1: Register Demo Monitors**
1. Click on "Quick Test" in the navigation
2. Explain: "This is a guided flow to demonstrate the system"
3. Click "Register Demo Monitors" button
4. **Explain:** "This creates two monitored endpoints:
   - `httpbin-healthy`: Returns HTTP 200 (healthy endpoint)
   - `httpbin-broken`: Returns HTTP 500 (broken endpoint for testing)"
5. Wait for success message (Step 1 should show checkmark)

**Step 2: Run Probes**
1. Click "Start Watching" button
2. **Explain:** "Probes run automatically every 30 seconds. The system is now collecting metrics in real-time."
3. Show the real-time logs appearing:
   - `httpbin-healthy: 200, ~900ms, success`
   - `httpbin-broken: 500, ~900ms, failure`
4. Let it run for 30-60 seconds to collect data

**Step 3: Check Metrics & Anomalies**
1. Click "Check Metrics & Anomalies" (or wait for auto-advance)
2. **Explain:** "The system analyzes metrics using statistical methods (z-score) to detect anomalies"
3. Show the metrics cards:
   - Uptime percentage
   - Average latency
   - Error rate
4. **Highlight:** "Notice how `httpbin-broken` has 0% uptime and 100% error rate"

**Step 4: Verify Alerts**
1. Click "Verify Alerts" step
2. **Explain:** "Alerts are configured to fire when anomalies are detected. They can be sent via:
   - Email (check MailHog at http://localhost:8025)
   - Slack (if webhook is configured)"
3. Show the alert configuration status

---

### **Part 3: Dashboard - Real-Time Monitoring (4-5 min)**

**Navigate to Dashboard:**
1. Click "Dashboard" in navigation
2. **Explain:** "This is the main observability dashboard for production monitoring"

**Show Summary Cards:**
- "Monitored APIs: 4" - Total endpoints being monitored
- "Recent Anomalies: 2" - Anomalies detected (should show count)
- "Recent Alerts: 0" - Alert events

**Select Service:**
1. Click the "Service" dropdown
2. Select "httpbin-broken"
3. **Explain:** "You can filter by service, environment, and endpoint"

**Show Metrics:**
1. **Latency Chart:**
   - Point out the time-series graph
   - **Explain:** "This shows latency over time. Notice the spikes for the broken endpoint"
   - Show how you can see patterns and trends

2. **Recent Anomalies Table:**
   - **Explain:** "This table shows all detected anomalies with:
     - Timestamp
     - Service name
     - Metric type (latency, error rate, etc.)
     - Observed vs Expected values
     - Severity level (low, medium, high)"
   - Point out the z-score values (e.g., 3.38, 3.05)
   - **Explain:** "Z-score > 2.0 indicates an anomaly (2 standard deviations from mean)"

3. **Recent Alerts Table:**
   - **Explain:** "Alerts are generated when anomalies match alert rules"
   - Mention that alerts can be configured for different severity levels

---

### **Part 4: LLM Insights - AI-Powered Analysis (3-4 min)**

**Navigate to Insights:**
1. Click "Insights" in navigation
2. **Explain:** "This feature uses Google's Gemini AI to provide natural language explanations of anomalies"

**Show Anomaly Dropdown:**
1. Click "Select Anomaly" dropdown
2. **Explain:** "All detected anomalies are listed here"
3. Select an anomaly (e.g., "httpbin-broken - latency (medium)")

**Show Insights:**
1. **Explain:** "The system sends anomaly data to Gemini AI, which generates:
   - Contextual explanation of what happened
   - Potential root causes
   - Recommended actions"
2. **Note:** If you see an API key error, explain: "This requires a valid Google Gemini API key. The system is configured to use AI insights, but for this demo, we can see the anomaly data structure."

**Show Recent Insights:**
- Point out that insights are cached and displayed in the "Recent Insights" section
- **Explain:** "This helps operators quickly understand issues without deep technical analysis"

---

### **Part 5: Technical Deep Dive (Optional, 2-3 min)**

**If time permits, show:**

1. **Backend Architecture:**
   ```bash
   # Show running services
   docker compose ps
   ```
   - Explain microservices: config, probe, metrics, anomaly, alert, insight, gateway
   - Mention Kafka for event streaming
   - PostgreSQL for data persistence

2. **API Endpoints:**
   - Show gateway health: http://localhost:8010/health
   - Mention RESTful API design
   - Explain how frontend only talks to gateway (API gateway pattern)

3. **Real-Time Processing:**
   - Show anomaly service logs: `docker logs cloudsage-anomaly-service --tail 20`
   - Point out anomaly detection messages
   - Explain the z-score algorithm

---

## Key Points to Emphasize

### **1. Microservices Architecture**
- "Each service has a single responsibility"
- "Services communicate via Kafka for async processing"
- "Gateway provides unified API for frontend"

### **2. Real-Time Monitoring**
- "Probes run continuously (every 30 seconds)"
- "Metrics are processed in real-time"
- "Anomalies are detected automatically using statistical methods"

### **3. Anomaly Detection Algorithm**
- "Uses moving z-score analysis"
- "Requires minimum 5 samples for baseline"
- "Z-score threshold: 2.0 (configurable)"
- "Detects latency spikes, error rate increases, etc."

### **4. Scalability & Production-Ready**
- "Docker Compose for local development"
- "Can be deployed to Kubernetes"
- "Stateless services for horizontal scaling"
- "Event-driven architecture with Kafka"

### **5. Developer Experience**
- "Clean, modern React frontend"
- "TypeScript for type safety"
- "Tailwind CSS for responsive design"
- "Real-time updates with React Query"

---

## Troubleshooting During Demo

### If anomalies don't appear:
```bash
# Check if probes are running
docker logs cloudsage-probe-service --tail 10

# Check if anomaly service is processing
docker logs cloudsage-anomaly-service --tail 20 | grep -i "anomaly"

# Force probe reload
curl -X POST http://localhost:8010/probe/reload-config
```

### If frontend shows errors:
- Check browser console (F12)
- Verify gateway is running: `curl http://localhost:8010/health`
- Check CORS settings (should be configured)

### If services are down:
```bash
# Restart all services
docker compose restart

# Or rebuild and restart
docker compose down
docker compose up -d --build
```

---

## Demo Script (Quick Reference)

1. **Opening (30 sec):**
   - "CloudSage is a production-ready observability platform..."
   - Open frontend dashboard

2. **Quick Test (5 min):**
   - Register monitors → Show real-time probes → Show metrics → Show anomalies

3. **Dashboard (4 min):**
   - Show summary cards → Select service → Show latency chart → Show anomalies table

4. **Insights (3 min):**
   - Show anomaly dropdown → Explain AI insights → Show recent insights

5. **Closing (1 min):**
   - "The system is fully functional and production-ready..."
   - "Questions?"

---

## Post-Demo Notes

- **Code Quality:** Clean, modular, TypeScript, minimal comments
- **Architecture:** Microservices, event-driven, scalable
- **Features:** Real-time monitoring, anomaly detection, AI insights, alerting
- **Tech Stack:** React, TypeScript, FastAPI, Kafka, PostgreSQL, Docker

---

## Quick Commands Reference

```bash
# Start everything
docker compose up -d
cd Frontend && npm run dev

# Check service health
docker compose ps
curl http://localhost:8010/health

# View logs
docker logs cloudsage-anomaly-service --tail 20
docker logs cloudsage-probe-service --tail 10

# Check anomalies via API
curl http://localhost:8010/anomalies/recent?limit=5 | python3 -m json.tool

# Reload probe config
curl -X POST http://localhost:8010/probe/reload-config
```

---

Good luck with your demo! 🚀

