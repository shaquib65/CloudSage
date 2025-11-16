import { Badge } from '../shared/Badge';
import { useRecentAlerts } from '../../hooks/useAlerts';
import { Spinner } from '../shared/Spinner';
import { ErrorState } from '../shared/ErrorState';

interface AlertsTableProps {
  limit?: number;
}

export const AlertsTable = ({ limit = 20 }: AlertsTableProps) => {
  const { data: alerts, isLoading, error, refetch } = useRecentAlerts({ limit });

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
        <ErrorState message="Failed to load alerts" onRetry={() => refetch()} />
      </div>
    );
  }

  if (!alerts || alerts.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Alerts</h3>
        <div className="text-center py-8 text-gray-500">
          No alerts found. Alerts are generated when anomalies match alert rules.
        </div>
        <div className="mt-4 p-4 bg-blue-50 border border-blue-200 rounded-md">
          <p className="text-blue-800 text-sm">
            <strong>Note:</strong> Check MailHog UI at http://localhost:8025 for email alerts, or
            check your Slack channel if configured.
          </p>
        </div>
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
      <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Alerts</h3>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Timestamp
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Title
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Message
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Channels
              </th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Severity
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {alerts.map((alert) => (
              <tr key={alert.id}>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {new Date(alert.created_at_utc).toLocaleString()}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                  {alert.title}
                </td>
                <td className="px-6 py-4 text-sm text-gray-500">{alert.short_message}</td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {alert.channels.join(', ')}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <Badge variant={getSeverityVariant(alert.severity)}>{alert.severity}</Badge>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

