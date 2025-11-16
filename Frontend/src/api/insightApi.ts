import { apiClient } from './client';
import type { InsightRecord } from '../types';

export const insightApi = {
  getRecentInsights: async (params?: {
    limit?: number;
  }): Promise<InsightRecord[]> => {
    const response = await apiClient.get<InsightRecord[]>('/insights/recent', { params });
    return response.data;
  },

  getInsightByAnomaly: async (anomalyId: string): Promise<InsightRecord> => {
    const response = await apiClient.get<InsightRecord>(`/insights/by-anomaly/${anomalyId}`);
    return response.data;
  },
};

