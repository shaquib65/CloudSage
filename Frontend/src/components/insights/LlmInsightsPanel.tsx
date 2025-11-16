import { useState } from 'react';
import { Card } from '../shared/Card';
import { Badge } from '../shared/Badge';
import { Spinner } from '../shared/Spinner';
import { ErrorState } from '../shared/ErrorState';
import { useRecentInsights } from '../../hooks/useLlmInsights';
import { useRecentAnomalies } from '../../hooks/useAnomalies';
import { useInsightByAnomaly } from '../../hooks/useLlmInsights';

export const LlmInsightsPanel = () => {
  const [selectedAnomalyId, setSelectedAnomalyId] = useState<string>('');
  const { data: insights, isLoading: insightsLoading } = useRecentInsights({ limit: 20 });
  const { data: anomalies, isLoading: anomaliesLoading } = useRecentAnomalies({ limit: 50 });
  const {
    data: insight,
    isLoading: insightLoading,
    error: insightError,
  } = useInsightByAnomaly(selectedAnomalyId);

  if (insightsLoading || anomaliesLoading) {
    return (
      <Card>
        <div className="flex items-center justify-center py-8">
          <Spinner />
        </div>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <Card>
        <h2 className="text-xl font-semibold mb-4">LLM Insights</h2>
        <p className="text-gray-600 mb-6">
          View AI-generated insights for anomalies. Select an anomaly to see detailed analysis.
        </p>

        <div className="mb-6">
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Select Anomaly
          </label>
          <select
            value={selectedAnomalyId}
            onChange={(e) => setSelectedAnomalyId(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
          >
            <option value="">Select an anomaly...</option>
            {anomalies?.map((anomaly) => (
              <option key={anomaly.id} value={anomaly.id}>
                {anomaly.service_name} - {anomaly.metric_type} ({anomaly.severity}) -{' '}
                {new Date(anomaly.detected_at_utc).toLocaleString()}
              </option>
            ))}
          </select>
        </div>

        {selectedAnomalyId && (
          <div className="mt-6">
            {insightLoading ? (
              <div className="flex items-center justify-center py-8">
                <Spinner />
              </div>
            ) : insightError ? (
              <ErrorState
                message={
                  insightError instanceof Error
                    ? insightError.message
                    : 'Failed to load insight. The LLM service may not be configured or the insight may not exist yet.'
                }
              />
            ) : insight ? (
              <div className="space-y-4">
                <div className="border-t pt-4">
                  <h3 className="text-lg font-semibold mb-2">Summary</h3>
                  <p className="text-gray-700 whitespace-pre-wrap">{insight.summary}</p>
                </div>

                <div className="border-t pt-4">
                  <h3 className="text-lg font-semibold mb-2">Root Cause Hypotheses</h3>
                  <ul className="list-disc list-inside space-y-1 text-gray-700">
                    {insight.root_cause_hypothesis.map((hypothesis, idx) => (
                      <li key={idx}>{hypothesis}</li>
                    ))}
                  </ul>
                </div>

                <div className="border-t pt-4">
                  <h3 className="text-lg font-semibold mb-2">Recommended Actions</h3>
                  <ul className="list-disc list-inside space-y-1 text-gray-700">
                    {insight.recommended_actions.map((action, idx) => (
                      <li key={idx}>{action}</li>
                    ))}
                  </ul>
                </div>

                <div className="border-t pt-4 flex items-center space-x-4 text-sm text-gray-500">
                  <span>Model: {insight.llm_model}</span>
                  <span>Prompt Version: {insight.prompt_version}</span>
                  <span>
                    Generated: {new Date(insight.generated_at_utc).toLocaleString()}
                  </span>
                </div>
              </div>
            ) : (
              <div className="text-center py-8 text-gray-500">
                No insight available for this anomaly yet. Insights are generated automatically when
                anomalies are detected.
              </div>
            )}
          </div>
        )}
      </Card>

      <Card>
        <h2 className="text-xl font-semibold mb-4">Recent Insights</h2>
        {insights && insights.length > 0 ? (
          <div className="space-y-4">
            {insights.map((insight) => (
              <div
                key={insight.id}
                className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer"
                onClick={() => setSelectedAnomalyId(insight.anomaly_id)}
              >
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-medium">Anomaly: {insight.anomaly_id.slice(0, 8)}...</h3>
                  <Badge variant="info">{insight.llm_model}</Badge>
                </div>
                <p className="text-sm text-gray-600 line-clamp-2">{insight.summary}</p>
                <div className="mt-2 text-xs text-gray-500">
                  {new Date(insight.generated_at_utc).toLocaleString()}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            No insights available yet. Insights are generated automatically when anomalies are
            detected.
          </div>
        )}
      </Card>
    </div>
  );
};

