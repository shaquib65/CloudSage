import { useQuery } from '@tanstack/react-query';
import { dashboardApi } from '../api/dashboardApi';

export const useDashboardOverview = (params?: { window_minutes?: number }) => {
  return useQuery({
    queryKey: ['dashboard', 'overview', params],
    queryFn: () => dashboardApi.getOverview(params),
    refetchInterval: 30000,
  });
};

export const useDashboardAnomalies = (params?: {
  service_name?: string;
  severity?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['dashboard', 'anomalies', params],
    queryFn: () => dashboardApi.getAnomalies(params),
    refetchInterval: 15000,
  });
};

export const useServiceStatus = (params: {
  service_name: string;
  window_minutes?: number;
}) => {
  return useQuery({
    queryKey: ['dashboard', 'service-status', params],
    queryFn: () => dashboardApi.getServiceStatus(params),
    enabled: !!params.service_name,
    refetchInterval: 10000,
  });
};

