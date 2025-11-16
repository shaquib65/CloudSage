# CloudSage Frontend

Production-quality React + TypeScript frontend for the CloudSage API monitoring and alerting system.

## Tech Stack

- **React 19** with **TypeScript**
- **Vite** - Build tool and dev server
- **React Router** - Client-side routing
- **TanStack Query (React Query)** - Data fetching and caching
- **Axios** - HTTP client
- **Tailwind CSS** - Styling
- **Recharts** - Charting library

## Prerequisites

- Node.js 18+ and npm
- Backend services running (see Backend README)

## Setup

1. **Install dependencies:**

```bash
cd Frontend
npm install
```

2. **Configure environment:**

Create a `.env` file in the `Frontend/` directory:

```bash
VITE_API_BASE_URL=http://localhost:8010
```

The default value is `http://localhost:8010` (gateway service port). Adjust if your gateway runs on a different port.

3. **Start the development server:**

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173` (or the next available port).

## Building for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Running the Backend

Before using the frontend, ensure the backend services are running:

```bash
# From the repository root
docker compose up -d
```

This starts all microservices including:
- Gateway service (port 8010)
- Config service (port 8001)
- Metrics service (port 8003)
- Anomaly service (port 8004)
- Alert service (port 8005)
- Insight service (port 8006)
- And supporting services (PostgreSQL, Kafka, MailHog, etc.)

See `Backend/README.md` for detailed backend setup instructions.

## Features

### 1. Quick Test Run

A guided flow to:
- Register demo monitors (healthy and broken httpbin endpoints)
- Watch probes run in real-time
- View metrics and anomalies
- Verify alert configuration

### 2. Dashboard

Observability dashboard with:
- Summary cards (uptime, avg latency, error rate)
- Time-series latency graph
- Recent anomalies table
- Recent alerts table
- Service/environment filtering

### 3. LLM Insights

View AI-generated insights for anomalies:
- Select an anomaly to see detailed analysis
- View root cause hypotheses
- See recommended actions
- Browse recent insights

## Project Structure

```
Frontend/
├── src/
│   ├── api/              # API client functions
│   ├── components/       # React components
│   │   ├── dashboard/    # Dashboard-specific components
│   │   ├── insights/     # Insights components
│   │   ├── layout/       # Layout components
│   │   ├── quick-test/   # Quick test components
│   │   └── shared/       # Shared UI components
│   ├── hooks/            # React Query hooks
│   ├── pages/            # Page components
│   ├── types/            # TypeScript type definitions
│   ├── App.tsx
│   ├── main.tsx
│   ├── router.tsx
│   └── index.css
├── .env.example
├── package.json
├── tailwind.config.js
├── tsconfig.json
└── vite.config.ts
```

## Environment Variables

- `VITE_API_BASE_URL` - Base URL for the gateway service (default: `http://localhost:8010`)

## Development

The frontend uses:
- **Hot Module Replacement (HMR)** for fast development
- **TypeScript** for type safety
- **ESLint** for code quality

## Troubleshooting

### Frontend can't connect to backend

1. Ensure backend services are running: `docker compose ps`
2. Check that the gateway service is accessible at the configured `VITE_API_BASE_URL`
3. Verify CORS is configured correctly in the gateway service (if accessing from a different origin)

### No data showing

1. Ensure monitors are registered (use Quick Test Run)
2. Wait for probes to run (probes run every 30 seconds by default)
3. Check browser console for API errors

### LLM Insights not working

1. Ensure `GEMINI_API_KEY` is set in the backend `.env` file
2. Insights are generated automatically when anomalies are detected
3. Check the insight service logs for errors
