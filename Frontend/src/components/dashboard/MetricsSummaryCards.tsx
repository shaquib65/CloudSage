import { StatChip } from '../shared/StatChip';
import { useMetricsSummary } from '../../hooks/useMetrics';
import { useRecentMetrics } from '../../hooks/useMetrics';

interface MetricsSummaryCardsProps {
  serviceName: string;
  endpoint: string;
  environment: string;
}

export const MetricsSummaryCards = ({
  serviceName,
  endpoint,
  environment,
}: MetricsSummaryCardsProps) => {
  const { data: summary, isLoading: summaryLoading } = useMetricsSummary({
    service_name: serviceName,
    endpoint,
    environment,
    window_minutes: 60,
  });

  const { data: recentMetrics, isLoading: metricsLoading } = useRecentMetrics({
    service_name: serviceName,
    endpoint,
    environment,
    limit: 100,
  });

  if (summaryLoading || metricsLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 animate-pulse">
            <div className="h-4 bg-gray-200 rounded w-1/2 mb-2"></div>
            <div className="h-8 bg-gray-200 rounded w-1/3"></div>
          </div>
        ))}
      </div>
    );
  }

  if (!summary || !recentMetrics || recentMetrics.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No metrics available for this service
      </div>
    );
  }

  const successCount = recentMetrics.filter((m) => m.success).length;
  const totalCount = recentMetrics.length;
  const uptime = totalCount > 0 ? (successCount / totalCount) * 100 : 0;
  const errorRate = summary.error_rate * 100;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      <StatChip label="Uptime" value={uptime.toFixed(1)} unit="%" />
      <StatChip label="Avg Latency" value={summary.avg_latency_ms.toFixed(0)} unit="ms" />
      <StatChip label="Error Rate" value={errorRate.toFixed(1)} unit="%" />
    </div>
  );
};

