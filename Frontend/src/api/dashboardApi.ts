import { apiClient } from './client';
import type { DashboardOverview, ServiceStatus } from '../types';

export const dashboardApi = {
  getOverview: async (params?: {
    window_minutes?: number;
  }): Promise<DashboardOverview> => {
    const response = await apiClient.get<DashboardOverview>('/dashboard/overview', { params });
    return response.data;
  },

  getAnomalies: async (params?: {
    service_name?: string;
    severity?: string;
    limit?: number;
  }) => {
    const response = await apiClient.get('/dashboard/anomalies', { params });
    return response.data;
  },

  getServiceStatus: async (params: {
    service_name: string;
    window_minutes?: number;
  }): Promise<ServiceStatus> => {
    const response = await apiClient.get<ServiceStatus>('/dashboard/service-status', { params });
    return response.data;
  },
};

