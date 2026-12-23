export type Role = "EMT_108" | "PMAM_HOSPITAL" | "POLICE_SI" | "ADMIN";

export interface UserClaims {
  sub: string;
  email: string;
  full_name: string;
  role: Role;
  org_name: string;
  hospital_id: string | null;
  ps_code: string | null;
  district_code: string;
}

export interface TriageFlags {
  moi: string;
  helmet: string;
  bleeding: string;
  unresponsive: string;
}

export interface HospitalRow {
  hospital_id: string;
  osm_id?: string | null;
  name: string;
  short_name: string;
  district_code: string;
  ownership: string;
  lat: number;
  lon: number;
  has_ct_24x7: boolean;
  trauma_team: boolean;
  icu_free: number;
  ct_queue_min: number;
  gjay_empanelled: boolean;
  pmrahat_active: boolean;
  pre_acked: boolean;
  forced_ct_down?: boolean;
  capacity_verified?: boolean;
  freshness: number;
  pulse_age_hr: number;
  is_stale: boolean;
  trust_score?: number;
  drive_min?: number;
  second_xfer_trap_min?: number;
  admin_delay_min?: number;
  stale_uncertainty_min?: number;
  etdc_min?: number;
  skip_reason?: string | null;
  decision?: string;
  data_origin?: string;
}

export interface RoutingResult {
  severe_capability_gate: boolean;
  speed_multiplier: number;
  winner: HospitalRow;
  blind_nearest: HospitalRow;
  minutes_saved_vs_blind: number;
  skipped: HospitalRow[];
  ranked: HospitalRow[];
  emt_directive: string;
  winner_geometry?: [number, number][];
  blind_geometry?: [number, number][];
  winner_distance_km?: number | null;
  blind_distance_km?: number | null;
}

export interface IncidentRow {
  incident_id: string;
  commit_hash: string;
  ingress_mode: string;
  lat: number;
  lon: number;
  digipin: string;
  digipin_formatted: string;
  district_code: string;
  ps_code: string;
  triage_flags: TriageFlags;
  severity_tier: "RED" | "AMBER";
  assigned_hospital_id: string | null;
  reveal_state: "COMMITTED" | "REVEALED" | "LOCKED";
  reveal_tries: number;
  sla_due_at: string;
  edar_status: "PENDING" | "AUTHENTICATED" | "LAPSED";
  authenticated_by?: string | null;
  created_at: string;
}

export interface PublicStats {
  morth_2025: {
    india_deaths: number;
    india_accidents: number;
    india_severity: number;
    odisha_deaths: number;
    odisha_accidents: number;
    odisha_severity: number;
    severity_delta_pct: number;
    two_wheeler_odisha_pct: number;
    inter_hospital_referral_pct: number;
  };
  network: {
    total_hospitals_osm: number;
    sundargarh_hospitals: number;
    khordha_hospitals: number;
    ct_trauma_centers_listed: number;
    osrm_routes_cached: number;
  };
}

export interface HelperAlertResponse {
  incident_id: string;
  digipin: string;
  digipin_formatted: string;
  severity_tier: string;
  private_pin6: string;
  commit_prefix24: string;
  ps_code: string;
  recommended_hospital: {
    hospital_id: string;
    name: string;
    etdc_min: number;
    drive_min: number;
    has_ct_24x7: boolean;
  };
  sms_uri_112: string;
  sms_ascii_frame: { frame: string; ascii_bytes: number; gsm7_septets: number };
  note: string;
}

export interface SimSweep {
  stale_rate_pct: number;
  speed_multiplier: number;
  mean_saved_min: number;
  median_saved_min: number;
  median_saved_ci95: [number, number];
  blind_trap_rate_pct: number;
  rahat_trap_rate_pct: number;
}

export interface SimResults {
  seed: number;
  n_crashes: number;
  disclaimer: string;
  headline_20pct_stale_dry: SimSweep;
  sweeps: SimSweep[];
}
