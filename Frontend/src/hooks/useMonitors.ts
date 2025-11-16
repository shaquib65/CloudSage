import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { configApi } from '../api/configApi';
import type { MonitoredAPI, MonitoredAPICreate } from '../types';

export const useMonitors = (params?: {
  service_name?: string;
  environment?: string;
  is_active?: boolean;
}) => {
  return useQuery({
    queryKey: ['monitors', params],
    queryFn: () => configApi.listMonitoredApis(params),
  });
};

export const useMonitor = (id: string) => {
  return useQuery({
    queryKey: ['monitor', id],
    queryFn: () => configApi.getMonitoredApi(id),
    enabled: !!id,
  });
};

export const useCreateMonitor = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: MonitoredAPICreate) => configApi.createMonitoredApi(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['monitors'] });
    },
  });
};

export const useUpdateMonitor = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<MonitoredAPICreate> }) =>
      configApi.updateMonitoredApi(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['monitors'] });
      queryClient.invalidateQueries({ queryKey: ['monitor', variables.id] });
    },
  });
};

export const useDeleteMonitor = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => configApi.deleteMonitoredApi(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['monitors'] });
    },
  });
};

