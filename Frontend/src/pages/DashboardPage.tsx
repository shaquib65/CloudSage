import { useState } from 'react';
import { MetricsSummaryCards } from '../components/dashboard/MetricsSummaryCards';
import { LatencyChart } from '../components/dashboard/LatencyChart';
import { AnomalyTable } from '../components/dashboard/AnomalyTable';
import { AlertsTable } from '../components/dashboard/AlertsTable';
import { useMonitors } from '../hooks/useMonitors';
import { useDashboardOverview } from '../hooks/useDashboard';
import { Card } from '../components/shared/Card';
import { Spinner } from '../components/shared/Spinner';

export const DashboardPage = () => {
  const [selectedService, setSelectedService] = useState<string>('');
  const [selectedEnvironment, setSelectedEnvironment] = useState<string>('dev');
  const [selectedEndpoint, setSelectedEndpoint] = useState<string>('');

  const { data: monitors, isLoading: monitorsLoading } = useMonitors({ is_active: true });
  const { data: overview, isLoading: overviewLoading } = useDashboardOverview({ window_minutes: 60 });

  const services = Array.from(new Set(monitors?.map((m) => m.service_name) || []));
  const environments = Array.from(new Set(monitors?.map((m) => m.environment) || []));
  const endpoints =
    monitors
      ?.filter((m) => m.service_name === selectedService && m.environment === selectedEnvironment)
      .map((m) => m.endpoint) || [];

  const handleServiceChange = (service: string) => {
    setSelectedService(service);
    const firstEndpoint = monitors?.find(
      (m) => m.service_name === service && m.environment === selectedEnvironment
    )?.endpoint;
    setSelectedEndpoint(firstEndpoint || '');
  };

  const handleEnvironmentChange = (env: string) => {
    setSelectedEnvironment(env);
    const firstEndpoint = monitors?.find(
      (m) => m.service_name === selectedService && m.environment === env
    )?.endpoint;
    setSelectedEndpoint(firstEndpoint || '');
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        {overviewLoading ? (
          <Spinner />
        ) : (
          <div className="flex space-x-4 text-sm">
            <div>
              <span className="text-gray-600">Monitored APIs: </span>
              <span className="font-semibold">{overview?.total_monitored_apis || 0}</span>
            </div>
            <div>
              <span className="text-gray-600">Recent Anomalies: </span>
              <span className="font-semibold">{overview?.recent_anomalies_count || 0}</span>
            </div>
            <div>
              <span className="text-gray-600">Recent Alerts: </span>
              <span className="font-semibold">{overview?.recent_alerts_count || 0}</span>
            </div>
          </div>
        )}
      </div>

      <div className="mb-6 space-y-4">
        <Card>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Service</label>
              <select
                value={selectedService}
                onChange={(e) => handleServiceChange(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                disabled={monitorsLoading}
              >
                <option value="">Select a service</option>
                {services.map((service) => (
                  <option key={service} value={service}>
                    {service}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Environment</label>
              <select
                value={selectedEnvironment}
                onChange={(e) => handleEnvironmentChange(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                disabled={monitorsLoading}
              >
                {environments.map((env) => (
                  <option key={env} value={env}>
                    {env}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Endpoint</label>
              <select
                value={selectedEndpoint}
                onChange={(e) => setSelectedEndpoint(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                disabled={monitorsLoading || !selectedService}
              >
                <option value="">Select an endpoint</option>
                {endpoints.map((endpoint) => (
                  <option key={endpoint} value={endpoint}>
                    {endpoint}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </Card>
      </div>

      {selectedService && selectedEndpoint && selectedEnvironment ? (
        <>
          <div className="mb-6">
            <MetricsSummaryCards
              serviceName={selectedService}
              endpoint={selectedEndpoint}
              environment={selectedEnvironment}
            />
          </div>
          <div className="mb-6">
            <LatencyChart
              serviceName={selectedService}
              endpoint={selectedEndpoint}
              environment={selectedEnvironment}
            />
          </div>
        </>
      ) : (
        <Card>
          <div className="text-center py-8 text-gray-500">
            Select a service, environment, and endpoint to view metrics
          </div>
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          <AnomalyTable serviceName={selectedService || undefined} limit={10} />
        </div>
        <div>
          <AlertsTable limit={10} />
        </div>
      </div>
    </div>
  );
};

