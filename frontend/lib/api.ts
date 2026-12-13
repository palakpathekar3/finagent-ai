import type {
    AssistantRequest,
    AssistantResponse,
    APIResponse,
    PaginatedResponse,
    CustomerEnquiry,
    CustomerEnquiryCreate,
    Lead,
    LeadCreate,
    LeadUpdate,
    LeadStatus,
    HealthResponse,
    DashboardStats,
    DocumentCatalogue,
  } from "@/types/api";
  
  const API_URL = (
    process.env.NEXT_PUBLIC_API_URL ||
    "http://localhost:8000"
  ).replace(/\/$/, "");
  
  const API_V1 = "/api/v1";
  
  // Generic API request
  export async function apiRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers = new Headers(options.headers);
  
    if (options.body) {
      headers.set("Content-Type", "application/json");
    }
  
    const response = await fetch(`${API_URL}${endpoint}`, {
      ...options,
      headers,
      cache: "no-store",
    });
  
    const result = await response.json().catch(() => null);
  
    if (!response.ok || result?.success === false) {
      throw new Error(
        result?.error?.message ||
          result?.message ||
          `Request failed: ${response.status}`
      );
    }
  
    if (result === null) {
      throw new Error("Invalid API response");
    }
  
    return result as T;
  }
  
  // Health API
  export function getHealth() {
    return apiRequest<HealthResponse>("/health");
  }
  
  // Customer Enquiry APIs
  export function getEnquiries(page = 1, pageSize = 10) {
    return apiRequest<PaginatedResponse<CustomerEnquiry>>(
      `${API_V1}/enquiries?page=${page}&page_size=${pageSize}`
    );
  }
  
  export function getEnquiry(id: string) {
    return apiRequest<APIResponse<CustomerEnquiry>>(
      `${API_V1}/enquiries/${encodeURIComponent(id)}`
    );
  }
  
  export function createEnquiry(
    payload: CustomerEnquiryCreate
  ) {
    return apiRequest<APIResponse<CustomerEnquiry>>(
      `${API_V1}/enquiries`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  }
  
  // Lead Management APIs
  export function getLeads(page = 1, pageSize = 10) {
    return apiRequest<PaginatedResponse<Lead>>(
      `${API_V1}/leads?page=${page}&page_size=${pageSize}`
    );
  }
  
  export function getLead(id: string) {
    return apiRequest<APIResponse<Lead>>(
      `${API_V1}/leads/${encodeURIComponent(id)}`
    );
  }
  
  export function createLead(payload: LeadCreate) {
    return apiRequest<APIResponse<Lead>>(
      `${API_V1}/leads`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  }
  
  export function updateLead(
    id: string,
    payload: LeadUpdate
  ) {
    return apiRequest<APIResponse<Lead>>(
      `${API_V1}/leads/${encodeURIComponent(id)}`,
      {
        method: "PATCH",
        body: JSON.stringify(payload),
      }
    );
  }
  
  // Fetch all paginated records
  async function fetchAll<T>(
    fetchPage: (
      page: number,
      pageSize: number
    ) => Promise<PaginatedResponse<T>>
  ): Promise<T[]> {
    const firstPage = await fetchPage(1, 100);
    const records = [...firstPage.data];
  
    for (
      let page = 2;
      page <= firstPage.pagination.total_pages;
      page++
    ) {
      const result = await fetchPage(page, 100);
      records.push(...result.data);
    }
  
    return records;
  }
  
  // Dashboard Analytics
  export async function getDashboardData() {
    const [enquiries, leads] = await Promise.all([
      fetchAll(getEnquiries),
      fetchAll(getLeads),
    ]);
  
    const statuses: LeadStatus[] = [
      "new",
      "contacted",
      "qualified",
      "converted",
      "closed",
    ];
  
    const stats: DashboardStats = {
      totalEnquiries: enquiries.length,
  
      totalLeads: leads.length,
  
      highPriorityLeads: leads.filter(
        (lead) => lead.priority === "high"
      ).length,
  
      requestedAmount: enquiries.reduce(
        (total, enquiry) =>
          total + (enquiry.requested_amount ?? 0),
        0
      ),
  
      pipeline: statuses.map((status) => ({
        status,
        count: leads.filter(
          (lead) => lead.status === status
        ).length,
      })),
    };
  
    return {
      stats,
      recentEnquiries: enquiries.slice(0, 5),
      recentLeads: leads.slice(0, 5),
    };
  }

// AI Assistant API
export function sendChatMessage(
  payload: AssistantRequest
) {
  return apiRequest<APIResponse<AssistantResponse>>(
    `${API_V1}/assistant/chat`,
    {
      method: "POST",
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(90000),
    }
  );
}


// Document Intelligence API
export function getDocuments(signal?: AbortSignal) {
  return apiRequest<APIResponse<DocumentCatalogue>>(
    `${API_V1}/documents`,
    {
      method: "GET",
      signal: signal
        ? AbortSignal.any([signal, AbortSignal.timeout(30000)])
        : AbortSignal.timeout(30000),
    }
  );
}

export async function sendAgentMessage(
  message: string,
): Promise<import("@/types/api").AgentResponse> {
  const response = await apiRequest<
    import("@/types/api").APIResponse<
      import("@/types/api").AgentResponse
    >
  >(`${API_V1}/agents/chat`, {
    method: "POST",
    body: JSON.stringify({ message }),
    signal: AbortSignal.timeout(240000),
  });

  if (!response.success || !response.data) {
    throw new Error(
      response.message || "Agent workflow failed",
    );
  }

  return response.data;
}

export async function getLatestEvaluation() {
  return apiRequest<
    import("@/types/api").APIResponse<
      import("@/types/api").EvaluationReport
    >
  >(`${API_V1}/evaluations/latest`);
}

export async function getEvaluationHistory(limit = 20) {
  return apiRequest<
    import("@/types/api").APIResponse<
      import("@/types/api").EvaluationSummary[]
    >
  >(`${API_V1}/evaluations?limit=${limit}`);
}

export async function getEvaluationReport(runId: string) {
  return apiRequest<
    import("@/types/api").APIResponse<
      import("@/types/api").EvaluationReport
    >
  >(`${API_V1}/evaluations/${encodeURIComponent(runId)}`);
}
