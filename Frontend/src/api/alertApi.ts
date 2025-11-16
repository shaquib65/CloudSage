import { apiClient } from './client';
import type { AlertRecord } from '../types';

export const alertApi = {
  getRecentAlerts: async (params?: {
    severity?: string;
    limit?: number;
  }): Promise<AlertRecord[]> => {
    const response = await apiClient.get<AlertRecord[]>('/alerts/recent', { params });
    return response.data;
  },

  getAlert: async (id: string): Promise<AlertRecord> => {
    const response = await apiClient.get<AlertRecord>(`/alerts/${id}`);
    return response.data;
  },
};

