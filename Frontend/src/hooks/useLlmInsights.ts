import { useQuery } from '@tanstack/react-query';
import { insightApi } from '../api/insightApi';

export const useRecentInsights = (params?: { limit?: number }) => {
  return useQuery({
    queryKey: ['insights', 'recent', params],
    queryFn: () => insightApi.getRecentInsights(params),
  });
};

export const useInsightByAnomaly = (anomalyId: string) => {
  return useQuery({
    queryKey: ['insight', 'anomaly', anomalyId],
    queryFn: () => insightApi.getInsightByAnomaly(anomalyId),
    enabled: !!anomalyId,
    retry: false,
  });
};

