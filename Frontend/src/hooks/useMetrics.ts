import { useQuery } from '@tanstack/react-query';
import { metricsApi } from '../api/metricsApi';

export const useRecentMetrics = (params?: {
  service_name?: string;
  endpoint?: string;
  environment?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['metrics', 'recent', params],
    queryFn: () => metricsApi.getRecentMetrics(params),
    refetchInterval: 10000,
  });
};

export const useMetricsSummary = (params: {
  service_name: string;
  endpoint: string;
  environment: string;
  window_minutes?: number;
}) => {
  return useQuery({
    queryKey: ['metrics', 'summary', params],
    queryFn: () => metricsApi.getMetricsSummary(params),
    enabled: !!params.service_name && !!params.endpoint && !!params.environment,
  });
};

