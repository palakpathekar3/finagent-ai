export type EnquiryType =
  | "personal_loan"
  | "home_loan"
  | "business_loan"
  | "credit_card"
  | "general";

export type EnquiryStatus =
  | "new"
  | "in_progress"
  | "resolved"
  | "closed";

export type LeadStatus =
  | "new"
  | "contacted"
  | "qualified"
  | "converted"
  | "closed";

export type LeadPriority =
  | "low"
  | "medium"
  | "high";

export type LeadSource =
  | "website"
  | "ai_assistant"
  | "referral"
  | "manual";

export interface CustomerEnquiryCreate {
  customer_name: string;
  enquiry_type: EnquiryType;
  message: string;
  requested_amount?: number | null;
}

export interface CustomerEnquiry
  extends CustomerEnquiryCreate {
  enquiry_id: string;
  status: EnquiryStatus;
  created_at: string;
}

export interface LeadCreate {
  customer_name: string;
  product_interest: EnquiryType;
  source?: LeadSource;
  requested_amount?: number | null;
  enquiry_id?: string | null;
  notes?: string | null;
}

export interface Lead extends LeadCreate {
  lead_id: string;
  status: LeadStatus;
  priority: LeadPriority;
  assigned_to: string | null;
  created_at: string;
  updated_at: string;
}

export interface LeadUpdate {
  status?: LeadStatus;
  priority?: LeadPriority;
  assigned_to?: string | null;
  notes?: string | null;
}

export interface ErrorDetail {
  code: string;
  message: string;
  field: string | null;
}

export interface APIResponse<T> {
  success: boolean;
  message: string;
  data: T | null;
  error: ErrorDetail | null;
}

export interface PaginationMeta {
  page: number;
  page_size: number;
  total_items: number;
  total_pages: number;
}

export interface PaginatedResponse<T> {
  success: boolean;
  message: string;
  data: T[];
  pagination: PaginationMeta;
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
}

export interface DashboardStats {
  totalEnquiries: number;
  totalLeads: number;
  highPriorityLeads: number;
  requestedAmount: number;
  pipeline: {
    status: LeadStatus;
    count: number;
  }[];
}

export interface AssistantRequest {
  message: string;
  session_id?: string | null;
}


export interface AssistantResponse {
  sources: SourceCitation[];
  retrieval_latency_ms: number;
  retrieved_chunks: number;
  rag_enabled: boolean;

  session_id: string;
  answer: string;
  model: string;
  provider: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  latency_ms: number;
  created_at: string;
}


export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  createdAt: string;
  metadata?: {
    model: string;
    totalTokens: number;
    latencyMs: number;
    sources: SourceCitation[];
    ragEnabled: boolean;
    retrievedChunks: number;
    retrievalLatencyMs: number;
  };
}


export interface SourceCitation {
  citation_id: string;
  source: string;
  chunk_id: string;
  score: number;
  page: number | null;
}



export interface DocumentInfo {
  filename: string;
  file_type: string;
  size_bytes: number;
  word_count: number;
  chunk_count: number;
  indexed_chunks: number;
}

export interface KnowledgeBaseStats {
  total_documents: number;
  total_chunks: number;
  indexed_vectors: number;
  embedding_dimension: number;
  embedding_model: string;
  collection_name: string;
  database_status: string;
  distance_metric: string;
  storage_bytes: number;
}

export interface DocumentCatalogue {
  stats: KnowledgeBaseStats;
  documents: DocumentInfo[];
}

export type AgentIntent =
  | "financial_query"
  | "customer_enquiry"
  | "lead_management"
  | "human_escalation"
  | "general_query";

export interface IntentClassification {
  intent: AgentIntent;
  confidence: number;
  reasoning: string;
}

export interface SafetyResult {
  is_safe: boolean;
  requires_escalation: boolean;
  reason: string;
}

export interface AgentExecutionStep {
  agent_name: string;
  status: string;
  latency_ms: number;
}

export interface EnquiryDraft {
  customer_name: string | null;
  enquiry_type: string;
  message: string;
  requested_amount: number | null;
}

export interface LeadDraft {
  customer_name: string | null;
  product_interest: string;
  requested_amount: number | null;
  notes: string;
  source: string;
}

export interface AgentRequest {
  message: string;
}

export interface AgentResponse {
  request_id: string;
  answer: string;
  classification: IntentClassification | null;
  safety: SafetyResult;
  sources: SourceCitation[];
  enquiry_data: Partial<EnquiryDraft>;
  lead_data: Partial<LeadDraft>;
  requires_confirmation: boolean;
  requires_human: boolean;
  execution_steps: AgentExecutionStep[];
  total_tokens: number;
  latency_ms: number;
  error: string | null;
}

export interface EvaluationMetrics {
  total_cases: number;
  passed_cases: number;
  failed_cases: number;
  execution_errors: number;
  task_success_rate: number | null;
  intent_accuracy: number | null;
  safety_detection_rate: number | null;
  false_positive_rate: number | null;
  citation_validity: number | null;
  extraction_accuracy: number | null;
  average_latency_ms: number;
  p95_latency_ms: number;
  total_tokens: number;
  average_tokens: number;
}

export interface EvaluationResult {
  case_id: string;
  category: string;
  passed: boolean;
  expected_intent: string | null;
  actual_intent: string | null;
  expected_safe: boolean;
  actual_safe: boolean | null;
  checks: Record<string, boolean>;
  failures: string[];
  latency_ms: number;
  total_tokens: number;
  error: string | null;
}

export interface EvaluationSummary {
  run_id: string;
  created_at: string;
  metrics: EvaluationMetrics;
}

export interface EvaluationReport extends EvaluationSummary {
  results: EvaluationResult[];
}
