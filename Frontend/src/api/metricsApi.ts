import { apiClient } from './client';
import type { ApiMetric, MetricsSummary } from '../types';

export const metricsApi = {
  getRecentMetrics: async (params?: {
    service_name?: string;
    endpoint?: string;
    environment?: string;
    limit?: number;
  }): Promise<ApiMetric[]> => {
    const response = await apiClient.get<ApiMetric[]>('/metrics/recent', { params });
    return response.data;
  },

  getMetricsSummary: async (params: {
    service_name: string;
    endpoint: string;
    environment: string;
    window_minutes?: number;
  }): Promise<MetricsSummary> => {
    const response = await apiClient.get<MetricsSummary>('/metrics/summary', { params });
    return response.data;
  },
};

