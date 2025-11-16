import { apiClient } from './client';
import type { AnomalyRecord } from '../types';

export const anomalyApi = {
  getRecentAnomalies: async (params?: {
    service_name?: string;
    endpoint?: string;
    environment?: string;
    severity?: string;
    limit?: number;
  }): Promise<AnomalyRecord[]> => {
    const response = await apiClient.get<AnomalyRecord[]>('/anomalies/recent', { params });
    return response.data;
  },

  getAnomaly: async (id: string): Promise<AnomalyRecord> => {
    const response = await apiClient.get<AnomalyRecord>(`/anomalies/${id}`);
    return response.data;
  },
};

