import { useQuery } from '@tanstack/react-query';
import { anomalyApi } from '../api/anomalyApi';

export const useRecentAnomalies = (params?: {
  service_name?: string;
  endpoint?: string;
  environment?: string;
  severity?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['anomalies', 'recent', params],
    queryFn: () => anomalyApi.getRecentAnomalies(params),
    refetchInterval: 15000,
  });
};

export const useAnomaly = (id: string) => {
  return useQuery({
    queryKey: ['anomaly', id],
    queryFn: () => anomalyApi.getAnomaly(id),
    enabled: !!id,
  });
};

