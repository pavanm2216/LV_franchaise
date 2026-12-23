/**
 * Read-only production API client for Arjun/Neha franchise views.
 * Configure VITE_API_BASE_URL in frontend/.env.local.
 * Pass the real FRANCHISES.id as franchiseId; do not pass a USERS.id.
 */
const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000").replace(/\\/$/, "");

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    method: "GET",
    headers: { Accept: "application/json" },
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    const message = body?.detail ?? `API request failed (${response.status})`;
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }
  return body as T;
}

const q = (franchiseId: string) => `franchise_id=${encodeURIComponent(franchiseId)}`;

export const productionApi = {
  arjun: {
    overview: (franchiseId: string) => getJson(`/api/v1/franchisee/dashboard/overview?${q(franchiseId)}`),
    profile: (franchiseId: string) => getJson(`/api/v1/franchisee/profile?${q(franchiseId)}`),
    leads: (franchiseId: string) => getJson(`/api/v1/franchisee/leads?${q(franchiseId)}`),
    customers: (franchiseId: string) => getJson(`/api/v1/franchisee/customers?${q(franchiseId)}`),
    products: (franchiseId: string) => getJson(`/api/v1/franchisee/products?${q(franchiseId)}`),
    transactions: (franchiseId: string) => getJson(`/api/v1/franchisee/transactions?${q(franchiseId)}`),
    commissions: (franchiseId: string) => getJson(`/api/v1/franchisee/commissions/statements?${q(franchiseId)}`),
    training: (franchiseId: string) => getJson(`/api/v1/franchisee/training?${q(franchiseId)}`),
    serviceDesk: (franchiseId: string) => getJson(`/api/v1/franchisee/service-desk?${q(franchiseId)}`),
    marketing: (franchiseId: string) => getJson(`/api/v1/franchisee/marketing/assets?${q(franchiseId)}`),
    compliance: (franchiseId: string) => getJson(`/api/v1/franchisee/compliance/licences?${q(franchiseId)}`),
  },
  neha: {
    overview: (franchiseId: string) => getJson(`/api/v1/neha/dashboard/overview?${q(franchiseId)}`),
    profile: (franchiseId: string) => getJson(`/api/v1/neha/franchise-profile?${q(franchiseId)}`),
    leads: (franchiseId: string) => getJson(`/api/neha/leads?${q(franchiseId)}`),
    customers: (franchiseId: string) => getJson(`/api/neha/customers?${q(franchiseId)}`),
    products: (franchiseId: string) => getJson(`/api/neha/products/distribution?${q(franchiseId)}`),
    transactions: (franchiseId: string) => getJson(`/api/neha/transactions?${q(franchiseId)}`),
    commissions: (franchiseId: string) => getJson(`/api/neha/commissions/payout-history?${q(franchiseId)}`),
    training: (franchiseId: string) => getJson(`/api/neha/training?${q(franchiseId)}`),
    serviceDesk: (franchiseId: string) => getJson(`/api/neha/service-desk?${q(franchiseId)}`),
    marketing: (franchiseId: string) => getJson(`/api/neha/marketing?${q(franchiseId)}`),
    compliance: (franchiseId: string) => getJson(`/api/v1/neha/compliance/licences?${q(franchiseId)}`),
  },
  staff: {
    account: (userId: string) => getJson(`/api/v1/staff/account?user_id=${encodeURIComponent(userId)}`),
    permissions: (userId: string) => getJson(`/api/v1/staff/permissions?user_id=${encodeURIComponent(userId)}`),
    assignedActivities: () => getJson("/api/v1/staff/assigned-activities"),
  },
};
