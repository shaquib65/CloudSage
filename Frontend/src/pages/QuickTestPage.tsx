import { useState, useEffect } from 'react';
import { QuickTestStepper } from '../components/quick-test/QuickTestStepper';
import { Card } from '../components/shared/Card';
import { Badge } from '../components/shared/Badge';
import { Spinner } from '../components/shared/Spinner';
import { ErrorState } from '../components/shared/ErrorState';
import { useCreateMonitor, useMonitors } from '../hooks/useMonitors';
import { useRecentMetrics } from '../hooks/useMetrics';
import { useRecentAnomalies } from '../hooks/useAnomalies';
import { useAlertRules, useCreateAlertRule } from '../hooks/useAlertRules';
import { useRecentAlerts } from '../hooks/useAlerts';
import type { MonitoredAPICreate } from '../types';

const DEMO_MONITORS: MonitoredAPICreate[] = [
  {
    service_name: 'httpbin-healthy',
    endpoint: '/status/200',
    environment: 'dev',
    url: 'https://httpbin.org/status/200',
    http_method: 'GET',
    probe_interval_seconds: 30,
    timeout_ms: 5000,
    domain: 'external',
    category: 'api',
    is_active: true,
  },
  {
    service_name: 'httpbin-broken',
    endpoint: '/status/500',
    environment: 'dev',
    url: 'https://httpbin.org/status/500',
    http_method: 'GET',
    probe_interval_seconds: 30,
    timeout_ms: 5000,
    domain: 'external',
    category: 'api',
    is_active: true,
  },
];

const STEPS = [
  { id: 1, title: 'Configure Monitors', description: 'Register demo endpoints' },
  { id: 2, title: 'Run Probes', description: 'Watch metrics in real-time' },
  { id: 3, title: 'Check Metrics', description: 'View metrics & anomalies' },
  { id: 4, title: 'Verify Alerts', description: 'Confirm alert configuration' },
];

export const QuickTestPage = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const [createdMonitors, setCreatedMonitors] = useState<string[]>([]);
  const [isWatching, setIsWatching] = useState(false);

  const createMonitor = useCreateMonitor();
  const { data: monitors, isLoading: monitorsLoading } = useMonitors({
    service_name: 'httpbin-healthy',
  });
  const { data: allMonitors } = useMonitors();
  const { data: metrics, refetch: refetchMetrics } = useRecentMetrics({
    service_name: 'httpbin-healthy',
    limit: 10,
  });
  const { data: brokenMetrics } = useRecentMetrics({
    service_name: 'httpbin-broken',
    limit: 10,
  });
  const { data: anomalies } = useRecentAnomalies({
    service_name: 'httpbin-broken',
    limit: 10,
  });
  const { data: alertRules } = useAlertRules();
  const createAlertRule = useCreateAlertRule();
  const { data: alerts } = useRecentAlerts({ limit: 10 });

  useEffect(() => {
    if (isWatching && currentStep === 2) {
      const interval = setInterval(() => {
        refetchMetrics();
      }, 5000);
      return () => clearInterval(interval);
    }
  }, [isWatching, currentStep, refetchMetrics]);

  const handleCreateMonitors = async () => {
    try {
      const created: string[] = [];
      for (const monitor of DEMO_MONITORS) {
        const result = await createMonitor.mutateAsync(monitor);
        created.push(result.id);
      }
      setCreatedMonitors(created);
      
      // Trigger probe service to reload config
      try {
        await fetch(`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8010'}/probe/reload-config`, {
          method: 'POST',
        });
      } catch (error) {
        console.warn('Failed to reload probe config:', error);
      }
      
      setCurrentStep(2);
    } catch (error) {
      console.error('Failed to create monitors:', error);
    }
  };

  const handleStartWatching = () => {
    setIsWatching(true);
    setTimeout(() => {
      setCurrentStep(3);
    }, 30000);
  };

  const handleCheckAlerts = () => {
    if (alertRules && alertRules.length === 0) {
      createAlertRule.mutate({
        metric_type: 'latency',
        min_severity: 'medium',
        channels: ['email', 'slack'],
        cooldown_seconds: 300,
      });
    }
    setCurrentStep(4);
  };

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <Card>
            <h2 className="text-xl font-semibold mb-4">Configure Demo Monitors</h2>
            <p className="text-gray-600 mb-6">
              We'll register two demo endpoints: one healthy (httpbin 200) and one broken (httpbin
              500).
            </p>
            <div className="space-y-4 mb-6">
              {DEMO_MONITORS.map((monitor) => (
                <div key={monitor.service_name} className="border rounded-lg p-4">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-medium">{monitor.service_name}</h3>
                      <p className="text-sm text-gray-600">{monitor.url}</p>
                      <p className="text-sm text-gray-500 mt-1">
                        Environment: {monitor.environment} • Interval: {monitor.probe_interval_seconds}s
                      </p>
                    </div>
                    <Badge variant={monitor.service_name.includes('healthy') ? 'success' : 'error'}>
                      {monitor.service_name.includes('healthy') ? 'Healthy' : 'Broken'}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
            <button
              onClick={handleCreateMonitors}
              disabled={createMonitor.isPending}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
            >
              {createMonitor.isPending ? (
                <span className="flex items-center justify-center">
                  <Spinner size="sm" className="mr-2" />
                  Registering...
                </span>
              ) : (
                'Register Demo Monitors'
              )}
            </button>
            {createdMonitors.length > 0 && (
              <div className="mt-4 p-4 bg-green-50 border border-green-200 rounded-md">
                <p className="text-green-800">✓ Successfully registered {createdMonitors.length} monitors</p>
              </div>
            )}
          </Card>
        );

      case 2:
        return (
          <Card>
            <h2 className="text-xl font-semibold mb-4">Run Probes</h2>
            <p className="text-gray-600 mb-6">
              Probes run automatically every 30 seconds. Click "Start Watching" to see real-time
              metrics.
            </p>
            {!isWatching ? (
              <button
                onClick={handleStartWatching}
                className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
              >
                Start Watching
              </button>
            ) : (
              <div className="space-y-4">
                <div className="p-4 bg-blue-50 border border-blue-200 rounded-md">
                  <p className="text-blue-800">Watching for probe results...</p>
                </div>
                <div className="space-y-2">
                  {metrics?.slice(0, 5).map((metric) => (
                    <div
                      key={metric.id}
                      className="flex justify-between items-center p-3 bg-gray-50 rounded border"
                    >
                      <span className="font-mono text-sm">{metric.service_name}</span>
                      <div className="flex items-center space-x-4">
                        <Badge variant={metric.success ? 'success' : 'error'}>
                          {metric.status_code}
                        </Badge>
                        <span className="text-sm text-gray-600">{metric.latency_ms}ms</span>
                        <Badge variant={metric.success ? 'success' : 'error'}>
                          {metric.success ? 'success' : 'failure'}
                        </Badge>
                      </div>
                    </div>
                  ))}
                  {brokenMetrics?.slice(0, 5).map((metric) => (
                    <div
                      key={metric.id}
                      className="flex justify-between items-center p-3 bg-gray-50 rounded border"
                    >
                      <span className="font-mono text-sm">{metric.service_name}</span>
                      <div className="flex items-center space-x-4">
                        <Badge variant={metric.success ? 'success' : 'error'}>
                          {metric.status_code}
                        </Badge>
                        <span className="text-sm text-gray-600">{metric.latency_ms}ms</span>
                        <Badge variant={metric.success ? 'success' : 'error'}>
                          {metric.success ? 'success' : 'failure'}
                        </Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </Card>
        );

      case 3:
        return (
          <div className="space-y-6">
            <Card>
              <h2 className="text-xl font-semibold mb-4">Metrics Summary</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="border rounded-lg p-4">
                  <h3 className="font-medium mb-2">httpbin-healthy</h3>
                  {metrics && metrics.length > 0 ? (
                    <div className="space-y-1 text-sm">
                      <div>Total samples: {metrics.length}</div>
                      <div>
                        Success rate:{' '}
                        {(
                          (metrics.filter((m) => m.success).length / metrics.length) *
                          100
                        ).toFixed(1)}
                        %
                      </div>
                      <div>
                        Avg latency:{' '}
                        {Math.round(
                          metrics.reduce((sum, m) => sum + m.latency_ms, 0) / metrics.length
                        )}
                        ms
                      </div>
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">No metrics yet</p>
                  )}
                </div>
                <div className="border rounded-lg p-4">
                  <h3 className="font-medium mb-2">httpbin-broken</h3>
                  {brokenMetrics && brokenMetrics.length > 0 ? (
                    <div className="space-y-1 text-sm">
                      <div>Total samples: {brokenMetrics.length}</div>
                      <div>
                        Success rate:{' '}
                        {(
                          (brokenMetrics.filter((m) => m.success).length / brokenMetrics.length) *
                          100
                        ).toFixed(1)}
                        %
                      </div>
                      <div>
                        Avg latency:{' '}
                        {Math.round(
                          brokenMetrics.reduce((sum, m) => sum + m.latency_ms, 0) /
                            brokenMetrics.length
                        )}
                        ms
                      </div>
                    </div>
                  ) : (
                    <p className="text-gray-500 text-sm">No metrics yet</p>
                  )}
                </div>
              </div>
            </Card>
            <Card>
              <h2 className="text-xl font-semibold mb-4">Recent Anomalies</h2>
              {anomalies && anomalies.length > 0 ? (
                <div className="space-y-2">
                  {anomalies.slice(0, 5).map((anomaly) => (
                    <div key={anomaly.id} className="border rounded-lg p-3">
                      <div className="flex justify-between items-start">
                        <div>
                          <div className="font-medium">{anomaly.service_name}</div>
                          <div className="text-sm text-gray-600">
                            {anomaly.metric_type}: {anomaly.observed_value} {anomaly.units} (expected:{' '}
                            {anomaly.expected_value})
                          </div>
                        </div>
                        <Badge
                          variant={
                            anomaly.severity === 'critical' || anomaly.severity === 'high'
                              ? 'error'
                              : anomaly.severity === 'medium'
                              ? 'warning'
                              : 'info'
                          }
                        >
                          {anomaly.severity}
                        </Badge>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500">No anomalies detected yet</p>
              )}
            </Card>
            <button
              onClick={handleCheckAlerts}
              className="w-full px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              Continue to Alerts
            </button>
          </div>
        );

      case 4:
        return (
          <Card>
            <h2 className="text-xl font-semibold mb-4">Verify Alerts</h2>
            <div className="space-y-6">
              <div>
                <h3 className="font-medium mb-2">Alert Rules</h3>
                {alertRules && alertRules.length > 0 ? (
                  <div className="space-y-2">
                    {alertRules.map((rule) => (
                      <div key={rule.id} className="border rounded-lg p-3">
                        <div className="flex justify-between items-start">
                          <div>
                            <div className="font-medium">
                              {rule.metric_type} - {rule.min_severity}
                            </div>
                            <div className="text-sm text-gray-600">
                              Channels: {rule.channels.join(', ')}
                            </div>
                          </div>
                          <Badge variant={rule.is_active ? 'success' : 'default'}>
                            {rule.is_active ? 'Active' : 'Inactive'}
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-500">No alert rules configured</p>
                )}
              </div>
              <div>
                <h3 className="font-medium mb-2">Recent Alerts</h3>
                {alerts && alerts.length > 0 ? (
                  <div className="space-y-2">
                    {alerts.slice(0, 5).map((alert) => (
                      <div key={alert.id} className="border rounded-lg p-3">
                        <div className="flex justify-between items-start">
                          <div>
                            <div className="font-medium">{alert.title}</div>
                            <div className="text-sm text-gray-600">{alert.short_message}</div>
                            <div className="text-xs text-gray-500 mt-1">
                              Channels: {alert.channels.join(', ')}
                            </div>
                          </div>
                          <Badge
                            variant={
                              alert.severity === 'critical' || alert.severity === 'high'
                                ? 'error'
                                : alert.severity === 'medium'
                                ? 'warning'
                                : 'info'
                            }
                          >
                            {alert.severity}
                          </Badge>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-500">No alerts fired yet</p>
                )}
              </div>
              <div className="p-4 bg-yellow-50 border border-yellow-200 rounded-md">
                <p className="text-yellow-800 text-sm">
                  <strong>Note:</strong> Check MailHog UI at http://localhost:8025 to see email alerts.
                  Slack alerts will be sent to the configured webhook if SLACK_WEBHOOK_URL is set.
                </p>
              </div>
            </div>
          </Card>
        );

      default:
        return null;
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Quick Test Run</h1>
      <QuickTestStepper currentStep={currentStep} steps={STEPS}>
        {renderStepContent()}
      </QuickTestStepper>
    </div>
  );
};

