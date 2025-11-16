import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { alertRulesApi } from '../api/alertRulesApi';
import type { AlertRuleCreate } from '../types';

export const useAlertRules = (params?: {
  service_name?: string;
  metric_type?: string;
  is_active?: boolean;
}) => {
  return useQuery({
    queryKey: ['alert-rules', params],
    queryFn: () => alertRulesApi.listAlertRules(params),
  });
};

export const useAlertRule = (id: string) => {
  return useQuery({
    queryKey: ['alert-rule', id],
    queryFn: () => alertRulesApi.getAlertRule(id),
    enabled: !!id,
  });
};

export const useCreateAlertRule = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (data: AlertRuleCreate) => alertRulesApi.createAlertRule(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alert-rules'] });
    },
  });
};

export const useUpdateAlertRule = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<AlertRuleCreate> }) =>
      alertRulesApi.updateAlertRule(id, data),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({ queryKey: ['alert-rules'] });
      queryClient.invalidateQueries({ queryKey: ['alert-rule', variables.id] });
    },
  });
};

export const useDeleteAlertRule = () => {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => alertRulesApi.deleteAlertRule(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['alert-rules'] });
    },
  });
};

