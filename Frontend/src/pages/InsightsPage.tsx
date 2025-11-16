import { LlmInsightsPanel } from '../components/insights/LlmInsightsPanel';

export const InsightsPage = () => {
  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">LLM Insights</h1>
      <LlmInsightsPanel />
    </div>
  );
};

