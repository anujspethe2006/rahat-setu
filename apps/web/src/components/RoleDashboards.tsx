import { useCallback, useEffect, useRef, useState } from "react";
import {
  Activity, Ambulance, CheckCircle2, Clock, Hospital, LogOut,
  RefreshCw, ShieldAlert, ShieldCheck, XCircle,
} from "lucide-react";
import { api, getToken } from "../api";
import type { HospitalRow, IncidentRow, RoutingResult, SimResults, UserClaims } from "../types";
import { LiveStreetMap } from "./LiveStreetMap";

interface Props {
  user: UserClaims;
  onSignOut: () => void;
  onOpenHelper: () => void;
}

function fmtClock(iso: string): { text: string; urgent: boolean } {
  const diff = new Date(iso).getTime() - Date.now();
  if (diff <= 0) return { text: "00 : 00 : 00", urgent: true };
  const s = Math.floor(diff / 1000);
  const hh = Math.floor(s / 3600);
  const mm = Math.floor((s % 3600) / 60);
  const ss = s % 60;
  return {
    text: `${String(hh).padStart(2, "0")} : ${String(mm).padStart(2, "0")} : ${String(ss).padStart(2, "0")}`,
    urgent: hh < 6,
  };
}

export function RoleWorkspace({ user, onSignOut, onOpenHelper }: Props) {
  const [adminSub, setAdminSub] = useState<"overview" | "dispatch" | "hospital" | "police">("overview");
  const view = user.role === "ADMIN" ? adminSub : user.role === "EMT_108" ? "dispatch" : user.role === "PMAM_HOSPITAL" ? "hospital" : "police";

  const [incidents, setIncidents] = useState<IncidentRow[]>([]);
  const [activeId, setActiveId] = useState<string>("");
  const [routing, setRouting] = useState<RoutingResult | null>(null);
  const [hospitals, setHospitals] = useState<HospitalRow[]>([]);
  const [speedMult, setSpeedMult] = useState(1.0);
  const [toast, setToast] = useState<{ kind: "ok" | "err"; msg: string } | null>(null);
  const [tick, setTick] = useState(0);

  // PMAM Hospital Desk state
  const [pinInput, setPinInput] = useState("");
  const [callerInput, setCallerInput] = useState("0000000000");
  const [icuInput, setIcuInput] = useState(4);

  // Police SI state
  const [fhirJson, setFhirJson] = useState("");

  // Admin state
  const [adminData, setAdminData] = useState<Awaited<ReturnType<typeof api.adminOverview>> | null>(null);
  const [sim, setSim] = useState<SimResults | null>(null);
  const reqSeqRef = useRef(0);

  const activeInc = incidents.find((i) => i.incident_id === activeId) || incidents[0] || null;
  const scopedHospId = user.hospital_id || activeInc?.assigned_hospital_id || "JPRKL01";

  const notify = (kind: "ok" | "err", msg: string) => {
    setToast({ kind, msg });
    window.setTimeout(() => setToast((t) => (t?.msg === msg ? null : t)), 4500);
  };

  const loadData = useCallback(async (overrideSpeed?: number, overrideId?: string) => {
    if (!getToken()) return;
    const seq = ++reqSeqRef.current;
    const useSpeed = overrideSpeed ?? speedMult;
    try {
      const [iRes, hRes] = await Promise.all([api.incidents(), api.publicHospitals(user.district_code === "ALL" ? undefined : user.district_code)]);
      if (seq !== reqSeqRef.current) return;
      setIncidents(iRes.incidents);
      setHospitals(hRes.hospitals);
      const wantId = overrideId ?? activeId;
      const target = iRes.incidents.find((x) => x.incident_id === wantId) || iRes.incidents[0];
      if (target) {
        setActiveId(target.incident_id);
        if (user.role === "EMT_108" || user.role === "ADMIN" || user.role === "PMAM_HOSPITAL") {
          const rt = await api.routeEtdc({ incident_id: target.incident_id, speed_multiplier: useSpeed });
          if (seq === reqSeqRef.current) setRouting(rt);
        }
      } else {
        setRouting(null);
      }
      if (user.role === "ADMIN") {
        api.adminOverview().then((d) => { if (seq === reqSeqRef.current) setAdminData(d); }).catch(() => {});
        api.simResults().then((s) => { if (seq === reqSeqRef.current) setSim(s); }).catch(() => {});
      }
    } catch (e) {
      if (seq === reqSeqRef.current) notify("err", (e as Error).message);
    }
  }, [activeId, speedMult, user.district_code, user.role]);

  const handleSpeedChange = async (val: number) => {
    setSpeedMult(val);
    if (activeInc) {
      const seq = ++reqSeqRef.current;
      try {
        const rt = await api.routeEtdc({ incident_id: activeInc.incident_id, speed_multiplier: val });
        if (seq === reqSeqRef.current) setRouting(rt);
      } catch (e) {
        notify("err", (e as Error).message);
      }
    }
  };

  useEffect(() => {
    loadData();
    const id = window.setInterval(() => setTick((t) => t + 1), 1000);
    return () => window.clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  void tick;

  const doPulse = async (status: "READY" | "CT_DOWN" | "FULL") => {
    try {
      await api.hospitalPulse(scopedHospId, { status, icu_free: status === "FULL" ? 0 : icuInput });
      notify("ok", `${scopedHospId} live capacity updated: ${status} (verified timestamp logged).`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const doAck = async (action: "ACCEPT" | "DECLINE") => {
    if (!activeInc) return;
    try {
      const r = await api.hospitalAck(scopedHospId, { incident_id: activeInc.incident_id, action, channel: "WEB", icu_free: icuInput });
      notify("ok", action === "ACCEPT" ? `Accepted ${activeInc.incident_id} (AK ${r.ak_frame.ascii_bytes}B).` : `Declined & rerouted to ${r.updated_routing.winner.short_name}.`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const doReveal = async (hijack = false) => {
    if (!activeInc) return;
    try {
      const r = await api.reveal(
        activeInc.incident_id,
        hijack ? { msisdn: "9999999999", commit_hash_copy: activeInc.commit_hash.slice(0, 24) } : { msisdn: callerInput, pin6: pinInput }
      );
      notify("ok", `Verified! Rah-Veer claim ${r.claim_id} queued for DEC/PFMS (#${r.year_seq}/5).`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
      loadData();
    }
  };

  const doDropoff = async (ctWorked: boolean, turnedAway: boolean) => {
    if (!activeInc || !routing) return;
    try {
      const r = await api.verifyDropoff(activeInc.incident_id, {
        hospital_id: routing.winner.hospital_id,
        ct_worked: ctWorked,
        turned_away: turnedAway,
        notes_code: turnedAway ? "GATE_REFUSAL" : ctWorked ? "OK" : "CT_OFFLINE",
      });
      notify("ok", r.escalation === "NONE" ? "Admission confirmed (+0.02 trust)." : `Escalated: ${r.escalation}`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const doEdarAuth = async () => {
    if (!activeInc) return;
    try {
      const r = await api.edarAuth(activeInc.incident_id, "Verified at station & scene.");
      notify("ok", `eDAR Authenticated (${r.sl_frame.ascii_bytes}B SL frame) — PM-RAHAT Days 2–7 unlocked.`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const doFhir = async () => {
    if (!activeInc) return;
    try {
      const b = await api.fhirBundle(activeInc.incident_id);
      setFhirJson(JSON.stringify(b, null, 2));
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const doApprove = async (reqId: string) => {
    try {
      await api.approveOnboarding(reqId);
      notify("ok", `Onboarding ${reqId} approved.`);
      loadData();
    } catch (e) {
      notify("err", (e as Error).message);
    }
  };

  const roleBadge = {
    EMT_108: "108 EMRI Control",
    PMAM_HOSPITAL: `Arogya Mitra · ${user.hospital_id}`,
    POLICE_SI: `Police SI · ${user.ps_code} PS`,
    ADMIN: "State Admin Oversight",
  }[user.role];

  return (
    <div className="min-h-screen bg-[#F6F5FF] text-[#111E55]">
      <header className="sticky top-0 z-30 border-b border-[#2448BF] bg-[#F6F5FF]/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <div className="flex items-center gap-3">
            <span className="inline-flex h-8 w-8 items-center justify-center border border-[#2448BF] font-mono text-xs font-bold text-[#2448BF]">RS</span>
            <div>
              <div className="font-display text-lg font-medium leading-none">{user.org_name}</div>
              <div className="mt-0.5 font-mono text-[10px] uppercase tracking-widest text-[#2448BF]">
                {roleBadge} · {user.full_name}
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {user.role === "ADMIN" && (
              <div className="hidden border border-[#2448BF] md:flex">
                {(["overview", "dispatch", "hospital", "police"] as const).map((k) => (
                  <button
                    key={k}
                    onClick={() => setAdminSub(k)}
                    className={`px-3 py-1.5 font-mono text-[11px] font-medium capitalize ${
                      adminSub === k ? "bg-[#2448BF] text-white" : "text-[#2448BF] hover:bg-[#2448BF]/10"
                    }`}
                  >
                    {k}
                  </button>
                ))}
              </div>
            )}
            <button onClick={() => loadData()} className="border border-[#2448BF] p-1.5 text-[#2448BF] hover:bg-[#2448BF]/10" title="Refresh live data">
              <RefreshCw className="h-4 w-4" />
            </button>
            <button onClick={onSignOut} className="inline-flex items-center gap-1.5 bg-[#111E55] px-3 py-1.5 text-xs font-medium text-white hover:bg-[#1E3180]">
              <LogOut className="h-3.5 w-3.5" /> Sign Out
            </button>
          </div>
        </div>
      </header>

      {toast && (
        <div className={`fixed right-4 top-20 z-50 max-w-sm border-2 px-4 py-3 text-xs font-semibold shadow-lg ${
          toast.kind === "ok" ? "border-[#047857] bg-[#ECFDF5] text-[#064E3B]" : "border-[#DC2626] bg-[#FEF2F2] text-[#991B1B]"
        }`}>
          {toast.msg}
        </div>
      )}

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 pb-16">
        {/* Active Incident Selector (when incidents exist) */}
        {incidents.length > 0 && view !== "overview" && (
          <div className="flex flex-wrap items-center justify-between gap-3 border border-[#2448BF] bg-white px-4 py-2.5 text-xs">
            <div className="flex flex-wrap items-center gap-3">
              <span className="font-mono font-bold text-[#2448BF]">Active Case:</span>
              <select value={activeId} onChange={(e) => { setActiveId(e.target.value); loadData(undefined, e.target.value); }} className="border border-[#2448BF]/50 bg-[#F6F5FF] px-2.5 py-1 font-mono font-bold">
                {incidents.map((i) => (
                  <option key={i.incident_id} value={i.incident_id}>{i.incident_id} ({i.severity_tier} · {i.ps_code})</option>
                ))}
              </select>
              {activeInc && (
                <>
                  <span className="font-mono text-[#111E55]">DIGIPIN: <strong>{activeInc.digipin_formatted}</strong></span>
                  <span className="border border-[#2448BF]/30 px-2 py-0.5 font-mono text-[10px]">PIN: {activeInc.reveal_state}</span>
                  <span className="border border-[#2448BF]/30 px-2 py-0.5 font-mono text-[10px]">eDAR: {activeInc.edar_status}</span>
                </>
              )}
            </div>
          </div>
        )}

        {/* Calm Truthful Empty State when fresh DB has 0 live crashes! */}
        {incidents.length === 0 && view !== "overview" && view !== "hospital" && (
          <div className="border border-[#2448BF] bg-white p-10 text-center">
            <Ambulance className="mx-auto h-10 w-10 text-[#2448BF]" />
            <h2 className="font-display mt-3 text-3xl font-normal text-[#111E55]">No active crash alerts right now.</h2>
            <p className="mx-auto mt-2 max-w-lg text-sm text-[#2448BF]/80">
              This shipping deployment boots clean with <strong>{hospitals.length} real OpenStreetMap hospitals</strong> and zero fake demo clutter. When a witness triggers the public Helper flow, live alerts appear here immediately.
            </p>
            <button onClick={onOpenHelper} className="mt-5 bg-[#2448BF] px-5 py-2.5 text-sm font-medium text-white hover:bg-[#1A38A0]">
              Submit a Live Test Alert (Public Helper Flow) →
            </button>
          </div>
        )}

        {/* ==================== 108 DISPATCH VIEW ==================== */}
        {view === "dispatch" && (
          <section className="space-y-5">
            {routing && (
              <>
                <div className="border-l-4 border-[#047857] bg-[#111E55] p-5 text-white">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <div>
                      <div className="font-mono text-[10px] uppercase tracking-widest text-[#FBBF24]">108 EMT Directive · Odisha 10 Dec 2026 SOP</div>
                      <div className="font-display mt-1 text-2xl font-normal text-emerald-300">{routing.emt_directive}</div>
                    </div>
                    <div className="flex gap-1.5">
                      {[{ v: 1.0, l: "Dry 1.0×" }, { v: 0.8, l: "Rain 0.8×" }, { v: 0.6, l: "Monsoon 0.6×" }].map((o) => (
                        <button key={o.v} onClick={() => handleSpeedChange(o.v)} className={`px-3 py-1.5 font-mono text-xs ${speedMult === o.v ? "bg-[#F59E0B] font-bold text-[#111E55]" : "border border-slate-500 text-slate-200"}`}>
                          {o.l}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="grid gap-4 md:grid-cols-2">
                  <div className="border border-[#DC2626] bg-[#FEF2F2] p-5">
                    <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase text-[#DC2626]">
                      <span>Blind Nearest (Old Way)</span><XCircle className="h-4 w-4" />
                    </div>
                    <div className="font-display mt-1.5 text-2xl font-normal text-[#111E55]">{routing.blind_nearest.name}</div>
                    <div className="mt-2 font-mono text-xs text-[#991B1B]">
                      {routing.blind_nearest.etdc_min} min total (drive {routing.blind_nearest.drive_min}m · trap +{routing.blind_nearest.second_xfer_trap_min}m)
                    </div>
                  </div>
                  <div className="border border-[#047857] bg-[#ECFDF5] p-5">
                    <div className="flex items-center justify-between font-mono text-[10px] font-bold uppercase text-[#047857]">
                      <span>RAHAT-SETU Recommended</span><CheckCircle2 className="h-4 w-4" />
                    </div>
                    <div className="font-display mt-1.5 text-2xl font-normal text-[#111E55]">{routing.winner.name}</div>
                    <div className="mt-2 font-mono text-xs text-[#047857]">
                      {routing.winner.etdc_min} min total · Saved {routing.minutes_saved_vs_blind}m · {routing.winner_distance_km ? `${routing.winner_distance_km} km road` : "Haversine est."}
                    </div>
                  </div>
                </div>
              </>
            )}

            <LiveStreetMap
              centerLat={activeInc?.lat ?? (user.district_code === "KHR" ? 20.24 : 22.05)}
              centerLon={activeInc?.lon ?? (user.district_code === "KHR" ? 85.75 : 84.82)}
              crashLat={activeInc?.lat}
              crashLon={activeInc?.lon}
              hospitals={routing?.ranked ?? hospitals}
              winnerId={routing?.winner.hospital_id}
              blindId={routing?.blind_nearest.hospital_id}
              winnerRoute={routing?.winner_geometry}
              blindRoute={routing?.blind_geometry}
              heightClass="h-[460px]"
            />

            {activeInc && routing && (
              <div className="flex flex-wrap items-center justify-between gap-3 border border-[#2448BF] bg-white p-4">
                <div className="text-xs">
                  <strong>2-Second Paramedic Drop-Off Check:</strong> Was {routing.winner.short_name}'s CT working &amp; victim admitted?
                </div>
                <div className="flex gap-2">
                  <button onClick={() => doDropoff(true, false)} className="bg-[#047857] px-4 py-2 text-xs font-semibold text-white">✓ Admitted &amp; CT Worked</button>
                  <button onClick={() => doDropoff(false, true)} className="border border-[#DC2626] bg-[#FEF2F2] px-4 py-2 text-xs font-semibold text-[#DC2626]">✗ Turned Away (SHAS 14555)</button>
                </div>
              </div>
            )}
          </section>
        )}

        {/* ==================== AROGYA MITRA HOSPITAL DESK ==================== */}
        {view === "hospital" && (
          <section className="grid gap-5 lg:grid-cols-2">
            {/* Live Hospital Capacity Pulse (Scoped strictly to own hospital_id!) */}
            <div className="border border-[#2448BF] bg-white p-6">
              <div className="flex items-center gap-2 font-mono text-[10px] font-bold uppercase tracking-widest text-[#2448BF]">
                <Hospital className="h-4 w-4" /> Hospital Shift Heartbeat · {scopedHospId}
              </div>
              <h2 className="font-display mt-2 text-2xl font-normal">Update your live CT &amp; ICU readiness.</h2>
              <p className="mt-1 text-xs text-[#2448BF]/80">Updates persist directly in the database and affect 108 routing immediately. Cross-hospital edits return HTTP 403.</p>
              <label className="mt-4 block text-xs font-medium">
                Available Trauma ICU Beds
                <input type="number" min={0} max={99} value={icuInput} onChange={(e) => setIcuInput(Number(e.target.value))} className="mt-1 w-28 border border-[#2448BF]/60 px-3 py-2 font-mono text-sm" />
              </label>
              <div className="mt-4 grid grid-cols-3 gap-2 text-xs font-bold">
                <button onClick={() => doPulse("READY")} className="bg-[#047857] py-3 text-white">✓ CT+ICU READY</button>
                <button onClick={() => doPulse("CT_DOWN")} className="bg-[#DC2626] py-3 text-white">✗ CT DOWN</button>
                <button onClick={() => doPulse("FULL")} className="border border-[#B45309] bg-[#FFFBEB] py-3 text-[#B45309]">FULL</button>
              </div>
            </div>

            {/* Incoming Pre-Alert & Commit-Reveal */}
            <div className="border border-[#2448BF] bg-white p-6">
              <div className="font-mono text-[10px] font-bold uppercase tracking-widest text-[#047857]">Incoming Pre-Alert &amp; Rah-Veer Arrival</div>
              {activeInc ? (
                <div className="mt-3 space-y-4">
                  <div className="bg-[#F6F5FF] p-3 text-xs">
                    <strong>{activeInc.incident_id}</strong> · Tier <strong>{activeInc.severity_tier}</strong> · Flags{" "}
                    <code className="font-mono">{activeInc.triage_flags.moi}/{activeInc.triage_flags.helmet}/{activeInc.triage_flags.bleeding}/{activeInc.triage_flags.unresponsive}</code>
                    <div className="mt-1 text-[11px] text-[#2448BF]">Zero gate biometrics — Temp-UUID → ABHA post-stabilization.</div>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <button onClick={() => doAck("ACCEPT")} className="bg-[#047857] py-3 text-xs font-bold text-white">✓ ACCEPT (Bed Ready)</button>
                    <button onClick={() => doAck("DECLINE")} className="border border-[#DC2626] bg-[#FEF2F2] py-3 text-xs font-bold text-[#DC2626]">✗ DECLINE (Auto-Reroute)</button>
                  </div>
                  <div className="border-t border-[#2448BF]/25 pt-4 space-y-2">
                    <div className="text-xs font-semibold">Single-Use Bystander Secret PIN Reveal ({activeInc.reveal_tries}/5 tries)</div>
                    <div className="grid grid-cols-2 gap-2">
                      <input placeholder="Caller Phone" value={callerInput} onChange={(e) => setCallerInput(e.target.value)} className="border border-[#2448BF]/50 px-3 py-2 font-mono text-xs" />
                      <input placeholder="6-digit PIN" maxLength={6} value={pinInput} onChange={(e) => setPinInput(e.target.value)} className="border border-[#2448BF]/50 px-3 py-2 font-mono text-sm tracking-widest" />
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <button onClick={() => doReveal(false)} className="bg-[#111E55] py-2.5 text-xs font-bold text-white">Verify Secret PIN</button>
                      <button onClick={() => doReveal(true)} className="inline-flex items-center justify-center gap-1 border border-[#DC2626] py-2.5 text-[11px] font-bold text-[#DC2626]">
                        <ShieldAlert className="h-3.5 w-3.5" /> Test Hash Hijack (403)
                      </button>
                    </div>
                  </div>
                </div>
              ) : (
                <p className="mt-3 text-xs text-[#2448BF]/75">No incidents currently assigned to <strong>{scopedHospId}</strong>.</p>
              )}
            </div>
          </section>
        )}

        {/* ==================== POLICE SI eDAR VIEW ==================== */}
        {view === "police" && activeInc && (
          <section className="mx-auto max-w-2xl space-y-5">
            <div className="border border-[#2448BF] bg-[#111E55] p-8 text-center text-white">
              <div className="inline-flex items-center gap-1.5 font-mono text-[10px] uppercase tracking-widest text-[#FBBF24]">
                <Clock className="h-3.5 w-3.5" /> {activeInc.ps_code} PS · PM-RAHAT {activeInc.severity_tier === "RED" ? "48H" : "24H"} SLA
              </div>
              <div className={`mt-3 font-mono text-4xl font-bold tracking-widest sm:text-5xl ${fmtClock(activeInc.sla_due_at).urgent ? "text-red-400" : "text-[#67E8F9]"}`}>
                {activeInc.edar_status === "AUTHENTICATED" ? "VERIFIED ✓" : fmtClock(activeInc.sla_due_at).text}
              </div>
              <p className="mt-2 text-xs text-slate-300">DIGIPIN {activeInc.digipin_formatted} · Hospital {activeInc.assigned_hospital_id}</p>
            </div>
            <div className="grid gap-3 border border-[#2448BF] bg-white p-6">
              <button onClick={doEdarAuth} disabled={activeInc.edar_status === "AUTHENTICATED"} className="bg-[#2448BF] py-3.5 text-sm font-semibold text-white disabled:bg-[#047857]">
                {activeInc.edar_status === "AUTHENTICATED" ? "✓ eDAR Authenticated — PM-RAHAT Days 2–7 Unlocked" : "Authenticate eDAR (2-Min Check)"}
              </button>
              <button onClick={doFhir} className="border border-[#2448BF] py-2.5 text-xs font-semibold text-[#2448BF]">
                Export NRCeS FHIR R4 + eDAR + TMS 2.0 JSON
              </button>
              {fhirJson && <pre className="max-h-64 overflow-auto bg-[#111E55] p-3 font-mono text-[10px] text-emerald-300">{fhirJson}</pre>}
            </div>
          </section>
        )}

        {/* ==================== STATE ADMIN OVERSIGHT ==================== */}
        {view === "overview" && adminData && (
          <section className="space-y-5">
            <div className="grid grid-cols-2 lg:grid-cols-5">
              {[
                { k: "Real OSM Hospitals", v: `${adminData.total_hospitals}` },
                { k: "Active Incidents", v: `${adminData.total_incidents}` },
                { k: "eDAR Authenticated", v: `${adminData.authenticated_edar}` },
                { k: "Verified Claims", v: `${adminData.verified_claims}` },
                { k: "Audit Chain", v: adminData.chain_integrity.valid ? "VALID ✓" : "BROKEN ✗" },
              ].map((m) => (
                <div key={m.k} className="grid-cell-cobalt p-6">
                  <div className="font-mono text-[10px] uppercase tracking-widest text-[#2448BF]">{m.k}</div>
                  <div className="font-display mt-2 text-3xl font-normal text-[#111E55]">{m.v}</div>
                </div>
              ))}
            </div>

            <div className="grid gap-5 lg:grid-cols-2">
              <div className="border border-[#2448BF] bg-white p-5">
                <h3 className="flex items-center gap-2 font-display text-xl font-normal"><ShieldCheck className="h-5 w-5 text-[#2448BF]" /> Onboarding Requests</h3>
                {adminData.onboarding_requests.length === 0 ? (
                  <p className="mt-2 text-xs text-[#2448BF]/70">No pending institutional access requests.</p>
                ) : (
                  <div className="mt-3 space-y-2 text-xs">
                    {adminData.onboarding_requests.map((r) => (
                      <div key={r.req_id} className="flex items-center justify-between border border-[#2448BF]/30 p-3">
                        <div>
                          <div className="font-semibold">{r.full_name} · {r.requested_role}</div>
                          <div className="text-[11px] text-[#2448BF]/75">{r.email} · {r.org_name}</div>
                        </div>
                        {r.status === "PENDING" ? (
                          <button onClick={() => doApprove(r.req_id)} className="bg-[#047857] px-3 py-1.5 text-[11px] font-bold text-white">Approve</button>
                        ) : (
                          <span className="font-mono text-[10px] font-bold text-[#047857]">{r.status}</span>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="border border-[#2448BF] bg-white p-5">
                <h3 className="flex items-center gap-2 font-display text-xl font-normal"><Activity className="h-5 w-5 text-[#2448BF]" /> N=1,000 Monte Carlo (Seed {sim?.seed ?? 20261223})</h3>
                {sim && (
                  <div className="mt-3 space-y-2 text-xs">
                    <div className="font-mono text-[#047857]">
                      20% stale / dry: Mean saved <strong>{sim.headline_20pct_stale_dry.mean_saved_min}m</strong> · Trap <strong>{sim.headline_20pct_stale_dry.blind_trap_rate_pct}% → {sim.headline_20pct_stale_dry.rahat_trap_rate_pct}%</strong>
                    </div>
                    <table className="w-full text-[11px]">
                      <thead className="bg-[#F0F1FF]"><tr><th className="p-1.5 text-left">Stale</th><th className="p-1.5 text-right">Speed</th><th className="p-1.5 text-right">Mean Saved</th><th className="p-1.5 text-right">Trap</th></tr></thead>
                      <tbody>
                        {sim.sweeps.map((sw, idx) => (
                          <tr key={idx} className="border-t border-[#2448BF]/15">
                            <td className="p-1.5">{sw.stale_rate_pct}%</td>
                            <td className="p-1.5 text-right">{sw.speed_multiplier}×</td>
                            <td className="p-1.5 text-right font-mono font-bold">{sw.mean_saved_min}m</td>
                            <td className="p-1.5 text-right font-mono">{sw.blind_trap_rate_pct}% → {sw.rahat_trap_rate_pct}%</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          </section>
        )}
      </main>
    </div>
  );
}
