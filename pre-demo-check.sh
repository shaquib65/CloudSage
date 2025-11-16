#!/bin/bash

echo "🔍 CloudSage Pre-Demo System Check"
echo "===================================="
echo ""

# Check Docker services
echo "1. Checking Docker services..."
docker compose ps --format "table {{.Name}}\t{{.Status}}" | grep -E "cloudsage|NAME" | head -15
echo ""

# Check gateway health
echo "2. Checking Gateway Service..."
GATEWAY_HEALTH=$(curl -s http://localhost:8010/health 2>/dev/null)
if [ $? -eq 0 ]; then
    echo "✅ Gateway is healthy: $GATEWAY_HEALTH"
else
    echo "❌ Gateway is not accessible"
fi
echo ""

# Check if anomalies exist
echo "3. Checking for existing anomalies..."
ANOMALIES=$(curl -s 'http://localhost:8010/anomalies/recent?limit=1' 2>/dev/null)
if echo "$ANOMALIES" | grep -q "service_name"; then
    COUNT=$(curl -s 'http://localhost:8010/anomalies/recent?limit=100' 2>/dev/null | grep -o '"service_name"' | wc -l)
    echo "✅ Found $COUNT anomalies in database"
else
    echo "⚠️  No anomalies found yet (this is OK - they'll be created during demo)"
fi
echo ""

# Check frontend
echo "4. Checking Frontend..."
if curl -s http://localhost:5173 > /dev/null 2>&1; then
    echo "✅ Frontend is accessible at http://localhost:5173"
else
    echo "⚠️  Frontend may not be running. Start with: cd Frontend && npm run dev"
fi
echo ""

# Check critical services
echo "5. Checking critical services..."
SERVICES=("anomaly-service" "probe-service" "alert-service" "metrics-service" "config-service")
for service in "${SERVICES[@]}"; do
    if docker ps --format "{{.Names}}" | grep -q "cloudsage-$service"; then
        echo "✅ $service is running"
    else
        echo "❌ $service is NOT running"
    fi
done
echo ""

# Check Kafka
echo "6. Checking Kafka..."
if docker ps --format "{{.Names}}" | grep -q "cloudsage-kafka"; then
    echo "✅ Kafka is running"
else
    echo "❌ Kafka is NOT running"
fi
echo ""

# Check PostgreSQL
echo "7. Checking PostgreSQL..."
if docker ps --format "{{.Names}}" | grep -q "cloudsage-postgres"; then
    echo "✅ PostgreSQL is running"
else
    echo "❌ PostgreSQL is NOT running"
fi
echo ""

echo "===================================="
echo "✅ Pre-demo check complete!"
echo ""
echo "📋 Quick Start Commands:"
echo "  - Start all services: docker compose up -d"
echo "  - Start frontend: cd Frontend && npm run dev"
echo "  - View logs: docker logs cloudsage-anomaly-service --tail 20"
echo "  - Check anomalies: curl http://localhost:8010/anomalies/recent?limit=5"
echo ""
echo "📖 Full demo guide: See DEMO_GUIDE.md"
echo ""

