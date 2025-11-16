# CloudSage

A comprehensive, microservices-based API monitoring and alerting platform that provides real-time observability, anomaly detection, and AI-powered insights for distributed systems.

## Overview

CloudSage continuously monitors API endpoints, detects performance anomalies using statistical analysis, and generates actionable alerts with AI-powered insights. The platform is built with a modern microservices architecture, featuring an event-driven design using Kafka for scalable, decoupled service communication.

### Key Features

- 🔍 **Real-time API Monitoring**: Continuous probing of API endpoints with configurable intervals
- 📊 **Anomaly Detection**: Statistical-based anomaly detection using z-score analysis on latency metrics
- 🔔 **Multi-channel Alerting**: Email and Slack notifications with configurable alert rules
- 🤖 **AI-Powered Insights**: LLM-generated insights for detected anomalies using Google Gemini
- 📈 **Comprehensive Dashboard**: Real-time visualization of metrics, anomalies, and alerts
- ⚡ **Event-Driven Architecture**: Kafka-based message streaming for scalable, decoupled services

## Architecture

CloudSage follows a microservices architecture with 7 specialized backend services:

- **Config Service**: Manages monitored APIs and alert rules
- **Probe Service**: Periodically probes APIs and publishes metrics
- **Metrics Service**: Stores and queries metrics data
- **Anomaly Service**: Detects anomalies using statistical analysis
- **Alert Service**: Processes anomalies and sends notifications
- **Insight Service**: Generates AI-powered insights using LLM
- **Gateway Service**: API gateway aggregating all services

All services communicate via Kafka for event-driven processing and use PostgreSQL for data persistence.

## Quick Start

### Prerequisites

- **Docker** (version 20.10+) and **Docker Compose** (version 2.0+)
- **Node.js 18+** and **npm** (for frontend development)

### Getting Started

1. **Clone the repository:**
   ```bash
   git clone https://github.com/shaquib65/CloudSage.git
   cd CloudSage
   ```

2. **Set up the backend:**
   - See [Backend README](Backend/README.md) for detailed setup instructions
   - Create `.env` file in `Backend/` directory
   - Start services: `docker compose up -d`

3. **Set up the frontend:**
   - See [Frontend README](Frontend/README.md) for detailed setup instructions
   - Create `.env` file in `Frontend/` directory
   - Install dependencies: `cd Frontend && npm install`
   - Start dev server: `npm run dev`

4. **Access the application:**
   - Frontend: http://localhost:5173
   - Gateway API: http://localhost:8010
   - API Docs: http://localhost:8010/docs

## Documentation

For detailed documentation, please refer to:

- **[Backend README](Backend/README.md)** - Backend setup, API documentation, and service architecture
- **[Frontend README](Frontend/README.md)** - Frontend setup, features, and development guide
- **[Project Documentation](PROJECT_DOCUMENTATION.md)** - Comprehensive project documentation including architecture, data flow, and deployment details
- **[Demo Guide](DEMO_GUIDE.md)** - Step-by-step guide for demonstrating the platform

## Tech Stack

### Backend
- **Python 3.11+** with **FastAPI**
- **PostgreSQL 16** for data persistence
- **Apache Kafka** for event streaming
- **Docker & Docker Compose** for containerization

### Frontend
- **React 19** with **TypeScript**
- **Vite** for build tooling
- **TanStack Query** for data fetching
- **Tailwind CSS** for styling
- **Recharts** for data visualization

## Project Structure

```
CloudSage/
├── Backend/              # Backend microservices
│   ├── services/         # Individual service implementations
│   ├── shared/           # Shared utilities and models
│   └── README.md         # Backend documentation
├── Frontend/             # React frontend application
│   ├── src/              # Source code
│   └── README.md         # Frontend documentation
├── DB/                   # Database initialization scripts
├── docker-compose.yml    # Docker Compose configuration
├── PROJECT_DOCUMENTATION.md  # Comprehensive project docs
├── DEMO_GUIDE.md         # Demo walkthrough guide
└── README.md             # This file
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please check the service logs:
```bash
docker compose logs <service-name> --tail=100
```

Each service has a `/health` endpoint for quick status checks.

---

**Built with ❤️ by the CloudSage Team**

