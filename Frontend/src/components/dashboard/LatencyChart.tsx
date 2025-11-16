import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { useRecentMetrics } from '../../hooks/useMetrics';

interface LatencyChartProps {
  serviceName: string;
  endpoint: string;
  environment: string;
}

export const LatencyChart = ({ serviceName, endpoint, environment }: LatencyChartProps) => {
  const { data: metrics, isLoading } = useRecentMetrics({
    service_name: serviceName,
    endpoint,
    environment,
    limit: 50,
  });

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="h-64 flex items-center justify-center">
          <div className="text-gray-500">Loading chart data...</div>
        </div>
      </div>
    );
  }

  if (!metrics || metrics.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="h-64 flex items-center justify-center">
          <div className="text-gray-500">No data available</div>
        </div>
      </div>
    );
  }

  const chartData = metrics
    .slice()
    .reverse()
    .map((metric) => ({
      time: new Date(metric.timestamp_utc).toLocaleTimeString(),
      latency: metric.latency_ms,
      success: metric.success ? 1 : 0,
    }));

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Latency Over Time</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="time" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line
            type="monotone"
            dataKey="latency"
            stroke="#3b82f6"
            strokeWidth={2}
            name="Latency (ms)"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

