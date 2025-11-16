export interface MonitoredAPI {
  id: string;
  service_name: string;
  endpoint: string;
  environment: string;
  url: string;
  http_method: string;
  headers: Record<string, any> | null;
  body_template: Record<string, any> | null;
  probe_interval_seconds: number;
  timeout_ms: number;
  domain: string;
  category: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface MonitoredAPICreate {
  service_name: string;
  endpoint: string;
  environment: string;
  url: string;
  http_method: string;
  headers?: Record<string, any> | null;
  body_template?: Record<string, any> | null;
  probe_interval_seconds: number;
  timeout_ms: number;
  domain: string;
  category: string;
  is_active?: boolean;
}

export interface ApiMetric {
  id: string;
  timestamp_utc: string;
  service_name: string;
  endpoint: string;
  environment: string;
  region: string | null;
  status_code: number;
  success: boolean;
  latency_ms: number;
  probe_id: string | null;
  tags: Record<string, any> | null;
  created_at: string;
}

export interface MetricsSummary {
  count: number;
  avg_latency_ms: number;
  p95_latency_ms: number | null;
  error_rate: number;
}

export interface AnomalyRecord {
  id: string;
  detected_at_utc: string;
  window_start_utc: string | null;
  window_end_utc: string | null;
  service_name: string;
  endpoint: string;
  environment: string;
  metric_type: string;
  observed_value: number;
  expected_value: number;
  units: string;
  anomaly_score: number;
  severity: 'low' | 'medium' | 'high' | 'critical';
  algorithm: string;
  supporting_stats: Record<string, any> | null;
  tags: Record<string, any> | null;
  created_at: string;
  summary?: string | null;
}

export interface AlertRecord {
  id: string;
  anomaly_id: string;
  created_at_utc: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  channels: string[];
  status: string;
  title: string;
  short_message: string;
  details_url: string | null;
  targets: Record<string, any> | null;
  created_at: string;
}

export interface AlertRule {
  id: string;
  service_name: string | null;
  endpoint: string | null;
  metric_type: string;
  min_severity: 'low' | 'medium' | 'high' | 'critical';
  channels: string[];
  cooldown_seconds: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface AlertRuleCreate {
  service_name?: string | null;
  endpoint?: string | null;
  metric_type: string;
  min_severity: 'low' | 'medium' | 'high' | 'critical';
  channels: string[];
  cooldown_seconds?: number;
  is_active?: boolean;
}

export interface InsightRecord {
  id: string;
  anomaly_id: string;
  generated_at_utc: string;
  summary: string;
  root_cause_hypothesis: string[];
  recommended_actions: string[];
  llm_model: string;
  prompt_version: string;
  raw_context: Record<string, any> | null;
  created_at: string;
}

export interface DashboardOverview {
  total_monitored_apis: number;
  recent_anomalies_count: number;
  recent_alerts_count: number;
  services_with_issues: Array<{
    service_name: string;
    endpoint: string;
    latest_severity: string;
  }>;
}

export interface ServiceStatus {
  service_name: string;
  endpoints: Array<{
    endpoint: string;
    environment: string;
    last_status_code: number | null;
    last_latency_ms: number | null;
    last_success: boolean | null;
    average_latency_ms: number | null;
    has_recent_anomaly: boolean;
    latest_severity: string | null;
  }>;
}

export interface HealthStatus {
  status: string;
  service: string;
}

