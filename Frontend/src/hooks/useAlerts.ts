import { useQuery } from '@tanstack/react-query';
import { alertApi } from '../api/alertApi';

export const useRecentAlerts = (params?: {
  severity?: string;
  limit?: number;
}) => {
  return useQuery({
    queryKey: ['alerts', 'recent', params],
    queryFn: () => alertApi.getRecentAlerts(params),
    refetchInterval: 15000,
  });
};

export const useAlert = (id: string) => {
  return useQuery({
    queryKey: ['alert', id],
    queryFn: () => alertApi.getAlert(id),
    enabled: !!id,
  });
};

