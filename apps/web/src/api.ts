import type {
  HelperAlertResponse,
  HospitalRow,
  IncidentRow,
  PublicStats,
  RoutingResult,
  SimResults,
  TriageFlags,
  UserClaims,
} from "./types";

const BASE = "/v2";
const TOKEN_KEY = "rahat_setu_jwt";

export function getToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

export function setToken(tok: string | null): void {
  try {
    if (tok) window.localStorage.setItem(TOKEN_KEY, tok);
    else window.localStorage.removeItem(TOKEN_KEY);
  } catch {
    // ignore storage errors
  }
}

async function req<T>(path: string, opts?: RequestInit, auth = false): Promise<T> {
  const headers: Record<string, string> = { "Content-Type": "application/json", ...((opts?.headers as Record<string, string>) || {}) };
  if (auth) {
    const tok = getToken();
    if (tok) headers.Authorization = `Bearer ${tok}`;
  }
  const res = await fetch(`${BASE}${path}`, { ...opts, headers });
  const data = await res.json();
  if (!res.ok) {
    const err = new Error(data?.detail?.message || data?.detail?.code || `HTTP ${res.status}`) as Error & { status?: number; code?: string };
    err.status = res.status;
    err.code = data?.detail?.code;
    throw err;
  }
  return data as T;
}

export const api = {
  // Public (No Login)
  health: () => req<{ status: string; hospitals_osm_real: number; incidents_active: number }>("/health"),
  publicStats: () => req<PublicStats>("/public/stats"),
  publicHospitals: (dc?: string) => req<{ hospitals: HospitalRow[]; source: string }>(dc ? `/public/hospitals-map?district_code=${dc}` : "/public/hospitals-map"),
  publicRouteGeometry: (lat1: number, lon1: number, lat2: number, lon2: number, key?: string) =>
    req<{ distance_km: number | null; duration_min: number | null; coords_latlon: Array<[number, number]>; source: string }>(
      `/public/route-geometry?lat1=${lat1}&lon1=${lon1}&lat2=${lat2}&lon2=${lon2}${key ? `&key=${encodeURIComponent(key)}` : ""}`
    ),
  helperAlert: (body: { lat: number; lon: number; district_code: string; flags: TriageFlags; caller_phone: string; ingress_mode: string }) =>
    req<HelperAlertResponse>("/public/helper/alert", { method: "POST", body: JSON.stringify(body) }),
  simResults: () => req<SimResults>("/sim/results"),

  // Auth & Onboarding
  login: (email: string, password: string) =>
    req<{ access_token: string; user: UserClaims }>("/auth/login", { method: "POST", body: JSON.stringify({ email, password }) }),
  me: () => req<{ user: UserClaims }>("/auth/me", undefined, true),
  requestOnboarding: (body: { full_name: string; email: string; requested_role: string; org_name: string; district_code: string; hospital_id?: string; ps_code?: string; justification?: string }) =>
    req<{ req_id: string; status: string; message: string }>("/auth/onboarding-request", { method: "POST", body: JSON.stringify(body) }),

  // Role-Scoped Protected APIs (Bearer JWT)
  incidents: () => req<{ incidents: IncidentRow[]; scoped_for_role: string }>("/incidents", undefined, true),
  routeEtdc: (body: { incident_id?: string; lat?: number; lon?: number; district_code?: string; flags?: TriageFlags; speed_multiplier?: number }) =>
    req<RoutingResult>("/routing/etdc", { method: "POST", body: JSON.stringify(body) }, true),
  hospitalAck: (hospitalId: string, body: { incident_id: string; action: "ACCEPT" | "DECLINE"; channel: "WEB" | "SMS"; icu_free?: number }) =>
    req<{ status: string; updated_routing: RoutingResult; ak_frame: { frame: string; ascii_bytes: number; gsm7_septets: number } }>(
      `/hospitals/${hospitalId}/ack`, { method: "POST", body: JSON.stringify(body) }, true
    ),
  hospitalPulse: (hospitalId: string, body: { status: "READY" | "CT_DOWN" | "FULL"; icu_free?: number }) =>
    req<Record<string, unknown>>(`/hospitals/${hospitalId}/pulse`, { method: "POST", body: JSON.stringify(body) }, true),
  reveal: (incidentId: string, body: { msisdn: string; pin6?: string; commit_hash_copy?: string }) =>
    req<{ status: string; claim_id: string; dec_status: string; year_seq: number }>(`/incidents/${incidentId}/reveal`, { method: "POST", body: JSON.stringify(body) }, true),
  verifyDropoff: (incidentId: string, body: { hospital_id: string; ct_worked: boolean; turned_away: boolean; notes_code: string }) =>
    req<{ verif_id: string; escalation: string }>(`/incidents/${incidentId}/verify-dropoff`, { method: "POST", body: JSON.stringify(body) }, true),
  edarAuth: (incidentId: string, notes: string) =>
    req<{ edar_status: string; authenticated_by: string; sl_frame: { frame: string; ascii_bytes: number; gsm7_septets: number } }>(
      `/edar/${incidentId}/authenticate`, { method: "POST", body: JSON.stringify({ notes }) }, true
    ),
  fhirBundle: (incidentId: string) => req<Record<string, unknown>>(`/fhir/${incidentId}/bundle`, undefined, true),
  adminOverview: () =>
    req<{
      chain_integrity: { valid: boolean; checked: number; broken_at_seq: number | null; reason: string };
      total_incidents: number;
      authenticated_edar: number;
      verified_claims: number;
      verified_hospitals: number;
      total_hospitals: number;
      shas_escalations: Array<{ verif_id: string; incident_id: string; hospital_id: string; notes_code: string; submitted_at: string }>;
      onboarding_requests: Array<{ req_id: string; full_name: string; email: string; requested_role: string; org_name: string; status: string; hospital_id?: string; ps_code?: string }>;
      recent_audit: Array<{ seq_id: number; actor_role: string; event_type: string; event_hash: string; recorded_at: string }>;
      recent_sms_frames: Array<{ msg_id: string; frame_type: string; direction: string; payload: string; ascii_bytes: number; gsm7_septets: number }>;
    }>("/admin/overview", undefined, true),
  approveOnboarding: (reqId: string) =>
    req<{ req_id: string; status: string; message?: string }>(`/admin/onboarding-requests/${reqId}/approve`, { method: "POST" }, true),
};
