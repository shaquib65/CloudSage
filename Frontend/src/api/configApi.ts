import { apiClient } from './client';
import type { MonitoredAPI, MonitoredAPICreate } from '../types';

export const configApi = {
  listMonitoredApis: async (params?: {
    service_name?: string;
    environment?: string;
    domain?: string;
    category?: string;
    is_active?: boolean;
  }): Promise<MonitoredAPI[]> => {
    const response = await apiClient.get<MonitoredAPI[]>('/apis', { params });
    return response.data;
  },

  getMonitoredApi: async (id: string): Promise<MonitoredAPI> => {
    const response = await apiClient.get<MonitoredAPI>(`/apis/${id}`);
    return response.data;
  },

  createMonitoredApi: async (data: MonitoredAPICreate): Promise<MonitoredAPI> => {
    const response = await apiClient.post<MonitoredAPI>('/apis', data);
    return response.data;
  },

  updateMonitoredApi: async (id: string, data: Partial<MonitoredAPICreate>): Promise<MonitoredAPI> => {
    const response = await apiClient.patch<MonitoredAPI>(`/apis/${id}`, data);
    return response.data;
  },

  deleteMonitoredApi: async (id: string): Promise<void> => {
    await apiClient.delete(`/apis/${id}`);
  },
};

