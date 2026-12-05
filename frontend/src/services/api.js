const API_BASE = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

export function fetchCompanies(limit = 50) {
  return request(`/api/companies?limit=${limit}`);
}

export function analyzeCompany(cin) {
  return request("/api/analyze", {
    method: "POST",
    body: JSON.stringify({ cin }),
  });
}

export function fetchCompanyNetwork(cin) {
  return request(`/api/companies/${encodeURIComponent(cin)}/network`);
}

export function saveCaseDecision(cin, decision, note = "") {
  return request(`/api/cases/${encodeURIComponent(cin)}/decision`, {
    method: "POST",
    body: JSON.stringify({ decision, note }),
  });
}

export function fetchEvaluation() {
  return request("/api/evaluation");
}

export async function uploadFilingPdf(file) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/api/documents/upload`, {
    method: "POST",
    body: formData,
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.detail || "PDF upload failed");
  }
  return data;
}

export function fetchEntityResolution(threshold = 82) {
  return request(`/api/entity-resolution?threshold=${threshold}`);
}

export function searchLegalClauses(q) {
  return request(`/api/legal-search?q=${encodeURIComponent(q)}`);
}

export function getReportDownloadUrl(cin) {
  return `${API_BASE}/api/cases/${encodeURIComponent(cin)}/report`;
}
