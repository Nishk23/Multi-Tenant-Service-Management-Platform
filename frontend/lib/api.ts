"use client";

export type DashboardSummary = {
  total_services: number;
  open_incidents: number;
  resolved_incidents: number;
  sla_breaches: number;
};

export type User = {
  id: string;
  email: string;
  full_name: string;
  role: string;
};

export type Service = {
  id: string;
  name: string;
  description: string | null;
  owner_id: string;
  criticality: string;
  sla_response_minutes: number;
  sla_resolution_minutes: number;
};

export type Incident = {
  id: string;
  service_id: string;
  title: string;
  priority: string;
  status: string;
  assigned_to: string | null;
  is_response_breached: boolean;
  is_resolution_breached: boolean;
};

export type AuditLog = {
  id: string;
  actor_user_id: string;
  action: string;
  entity_type: string;
  entity_id: string;
  created_at: string;
};

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export function getToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }
  return window.localStorage.getItem("access_token");
}

export function setToken(token: string): void {
  window.localStorage.setItem("access_token", token);
}

export function clearToken(): void {
  window.localStorage.removeItem("access_token");
}

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...init.headers
    }
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(body.detail ?? "Request failed");
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}
