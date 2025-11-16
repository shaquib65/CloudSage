import { apiClient } from './client';
import type { AlertRule, AlertRuleCreate } from '../types';

export const alertRulesApi = {
  listAlertRules: async (params?: {
    service_name?: string;
    metric_type?: string;
    is_active?: boolean;
  }): Promise<AlertRule[]> => {
    const response = await apiClient.get<AlertRule[]>('/alert-rules', { params });
    return response.data;
  },

  getAlertRule: async (id: string): Promise<AlertRule> => {
    const response = await apiClient.get<AlertRule>(`/alert-rules/${id}`);
    return response.data;
  },

  createAlertRule: async (data: AlertRuleCreate): Promise<AlertRule> => {
    const response = await apiClient.post<AlertRule>('/alert-rules', data);
    return response.data;
  },

  updateAlertRule: async (id: string, data: Partial<AlertRuleCreate>): Promise<AlertRule> => {
    const response = await apiClient.patch<AlertRule>(`/alert-rules/${id}`, data);
    return response.data;
  },

  deleteAlertRule: async (id: string): Promise<void> => {
    await apiClient.delete(`/alert-rules/${id}`);
  },
};

