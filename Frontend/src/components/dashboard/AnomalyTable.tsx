import { Badge } from '../shared/Badge';
import { useRecentAnomalies } from '../../hooks/useAnomalies';
import { Spinner } from '../shared/Spinner';
import { ErrorState } from '../shared/ErrorState';

interface AnomalyTableProps {
  serviceName?: string;
  environment?: string;
  limit?: number;
}

export const AnomalyTable = ({ serviceName, environment, limit = 20 }: AnomalyTableProps) => {
  const { data: anomalies, isLoading, error, refetch } = useRecentAnomalies({
    service_name: serviceName,
    environment,
    limit,
  });

  if (isLoading) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="flex items-center justify-center py-8">
          <Spinner />
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <ErrorState message="Failed to load anomalies" onRetry={() => refetch()} />
      </div>
    );
  }

  if (!anomalies || anomalies.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Anomalies</h3>
        <div className="text-center py-8 text-gray-500">No anomalies found</div>
      </div>
    );
  }

  const getSeverityVariant = (severity: string) => {
    if (severity === 'critical' || severity === 'high') return 'error';
    if (severity === 'medium') return 'warning';
    return 'info';
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Anomalies</h3>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Timestamp
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Service
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Metric
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Observed
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Expected
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Severity
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {anomalies.map((anomaly) => (
              <tr key={anomaly.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {new Date(anomaly.detected_at_utc).toLocaleString()}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {anomaly.service_name}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {anomaly.metric_type}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                  {anomaly.observed_value.toFixed(2)} {anomaly.units}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {anomaly.expected_value.toFixed(2)} {anomaly.units}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <Badge variant={getSeverityVariant(anomaly.severity)}>
                    {anomaly.severity}
                  </Badge>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

