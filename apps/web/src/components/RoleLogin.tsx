import { useState } from "react";
import { ArrowLeft, Lock, PhoneCall, UserPlus } from "lucide-react";
import { api, setToken } from "../api";
import type { UserClaims } from "../types";

interface Props {
  onBack: () => void;
  onOpenHelper: () => void;
  onAuthenticated: (user: UserClaims) => void;
}

export function RoleLogin({ onBack, onOpenHelper, onAuthenticated }: Props) {
  const [mode, setMode] = useState<"signin" | "onboard">("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [okMsg, setOkMsg] = useState("");

  // Onboarding request fields
  const [fullName, setFullName] = useState("");
  const [reqRole, setReqRole] = useState<"EMT_108" | "PMAM_HOSPITAL" | "POLICE_SI">("PMAM_HOSPITAL");
  const [orgName, setOrgName] = useState("");
  const [district, setDistrict] = useState<"SNG" | "KHR">("SNG");
  const [hospId, setHospId] = useState("");
  const [psCode, setPsCode] = useState("");
  const [justification, setJustification] = useState("");

  const handleSignIn = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    try {
      const res = await api.login(email, password);
      setToken(res.access_token);
      onAuthenticated(res.user);
    } catch (ex) {
      setErr((ex as Error).message);
    } finally {
      setBusy(false);
    }
  };

  const handleOnboard = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setErr("");
    setOkMsg("");
    try {
      const res = await api.requestOnboarding({
        full_name: fullName,
        email,
        requested_role: reqRole,
        org_name: orgName,
        district_code: district,
        hospital_id: reqRole === "PMAM_HOSPITAL" ? hospId || undefined : undefined,
        ps_code: reqRole === "POLICE_SI" ? psCode || undefined : undefined,
        justification,
      });
      setOkMsg(`Request ${res.req_id} submitted for State Admin approval.`);
    } catch (ex) {
      setErr((ex as Error).message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="parable-hero-bg min-h-screen text-[#111E55]">
      <header className="border-b border-[#2448BF]/20 bg-[#F6F5FF]/80 backdrop-blur">
        <div className="mx-auto flex max-w-5xl items-center justify-between px-5 py-3.5">
          <button onClick={onBack} className="inline-flex items-center gap-1.5 text-sm font-medium text-[#2448BF]">
            <ArrowLeft className="h-4 w-4" /> Home
          </button>
          <span className="font-display text-lg font-medium">Rahat-Setu</span>
          <span className="font-mono text-[10px] uppercase tracking-widest text-[#2448BF]">RBAC Portal</span>
        </div>
      </header>

      <main className="mx-auto max-w-4xl px-5 py-12">
        {/* Emergency bypass banner — Helper NEVER logs in! */}
        <div className="mb-8 flex flex-wrap items-center justify-between gap-4 border border-[#B45309] bg-[#FFFBEB] p-5">
          <div>
            <div className="font-mono text-[10px] font-bold uppercase tracking-widest text-[#B45309]">Witnessing a road crash right now?</div>
            <div className="mt-0.5 text-sm font-semibold text-[#111E55]">Bystanders do NOT need an account or password.</div>
          </div>
          <button onClick={onOpenHelper} className="inline-flex items-center gap-2 bg-[#111E55] px-5 py-2.5 text-sm font-medium text-white hover:bg-[#1E3180]">
            <PhoneCall className="h-4 w-4 text-[#FBBF24]" /> Open Emergency Helper
          </button>
        </div>

        <div className="grid border border-[#2448BF] bg-[#F6F5FF] md:grid-cols-[1.05fr_1fr]">
          {/* Left: Form */}
          <div className="border-b border-[#2448BF] p-8 md:border-b-0 md:border-r">
            <div className="mb-6 flex border border-[#2448BF]">
              <button
                onClick={() => { setMode("signin"); setErr(""); setOkMsg(""); }}
                className={`flex-1 py-2 text-xs font-semibold ${mode === "signin" ? "bg-[#2448BF] text-white" : "text-[#2448BF]"}`}
              >
                <Lock className="mr-1.5 inline h-3.5 w-3.5" /> Official Sign In
              </button>
              <button
                onClick={() => { setMode("onboard"); setErr(""); setOkMsg(""); }}
                className={`flex-1 py-2 text-xs font-semibold ${mode === "onboard" ? "bg-[#2448BF] text-white" : "text-[#2448BF]"}`}
              >
                <UserPlus className="mr-1.5 inline h-3.5 w-3.5" /> Request Access
              </button>
            </div>

            {mode === "signin" ? (
              <form onSubmit={handleSignIn} className="space-y-4">
                <h1 className="font-display text-3xl font-normal text-[#111E55]">Sign in to your role.</h1>
                <p className="text-xs text-[#2448BF]/80">
                  Credentials are verified via salted <code>scrypt</code> + signed <code>HS256</code> JWT tokens. Rate-limited after 5 failed attempts.
                </p>
                <label className="block text-xs font-medium text-[#111E55]">
                  Official Email
                  <input
                    required type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                    placeholder="name@organization.gov.in"
                    className="mt-1.5 w-full border border-[#2448BF]/60 bg-white px-3.5 py-2.5 text-sm focus:border-[#2448BF] focus:outline-none"
                  />
                </label>
                <label className="block text-xs font-medium text-[#111E55]">
                  Password
                  <input
                    required type="password" value={password} onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••••••"
                    className="mt-1.5 w-full border border-[#2448BF]/60 bg-white px-3.5 py-2.5 text-sm focus:border-[#2448BF] focus:outline-none"
                  />
                </label>
                {err && <div className="border border-[#DC2626] bg-[#FEF2F2] p-2.5 text-xs font-medium text-[#991B1B]">{err}</div>}
                <button
                  type="submit" disabled={busy}
                  className="w-full bg-[#2448BF] py-3 text-sm font-semibold text-white transition hover:bg-[#1A38A0] disabled:opacity-60"
                >
                  {busy ? "Verifying…" : "Sign In Securely"}
                </button>
              </form>
            ) : (
              <form onSubmit={handleOnboard} className="space-y-3">
                <h1 className="font-display text-2xl font-normal text-[#111E55]">Institutional Onboarding</h1>
                <input required placeholder="Full Name" value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 text-xs" />
                <input required type="email" placeholder="Official Email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 text-xs" />
                <div className="grid grid-cols-2 gap-2">
                  <select value={reqRole} onChange={(e) => setReqRole(e.target.value as "EMT_108" | "PMAM_HOSPITAL" | "POLICE_SI")} className="border border-[#2448BF]/60 bg-white px-2 py-2 text-xs">
                    <option value="PMAM_HOSPITAL">Arogya Mitra (Hospital)</option>
                    <option value="EMT_108">108 EMRI Paramedic</option>
                    <option value="POLICE_SI">Police SI (eDAR)</option>
                  </select>
                  <select value={district} onChange={(e) => setDistrict(e.target.value as "SNG" | "KHR")} className="border border-[#2448BF]/60 bg-white px-2 py-2 text-xs">
                    <option value="SNG">Sundargarh</option>
                    <option value="KHR">Khordha</option>
                  </select>
                </div>
                <input required placeholder="Hospital / PS / EMS Unit Name" value={orgName} onChange={(e) => setOrgName(e.target.value)} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 text-xs" />
                {reqRole === "PMAM_HOSPITAL" && (
                  <input placeholder="Hospital Code (e.g. JPRKL01)" value={hospId} onChange={(e) => setHospId(e.target.value)} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 font-mono text-xs" />
                )}
                {reqRole === "POLICE_SI" && (
                  <input placeholder="Police Station Code (e.g. LAHN)" value={psCode} onChange={(e) => setPsCode(e.target.value)} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 font-mono text-xs" />
                )}
                <textarea placeholder="Brief role authorization note" value={justification} onChange={(e) => setJustification(e.target.value)} rows={2} className="w-full border border-[#2448BF]/60 bg-white px-3 py-2 text-xs" />
                {err && <div className="border border-[#DC2626] bg-[#FEF2F2] p-2 text-xs text-[#991B1B]">{err}</div>}
                {okMsg && <div className="border border-[#047857] bg-[#ECFDF5] p-2 text-xs text-[#047857]">{okMsg}</div>}
                <button type="submit" disabled={busy} className="w-full bg-[#2448BF] py-2.5 text-xs font-semibold text-white">
                  {busy ? "Submitting…" : "Submit for State Admin Review"}
                </button>
              </form>
            )}
          </div>

          {/* Right: Role Scope Overview (NO plaintext passwords!) */}
          <div className="bg-[#F0F1FF] p-8">
            <div className="font-mono text-[10px] font-bold uppercase tracking-[2px] text-[#2448BF]">Strict Role Boundaries</div>
            <div className="mt-4 space-y-4 text-xs">
              {[
                { r: "108 EMRI Control", d: "Dispatches ambulances using real OpenStreetMap hospitals & OSRM road curves. Logs 2s drop-off checks." },
                { r: "Arogya Mitra (PMAM)", d: "Scoped strictly to ONE hospital_id. Updates live CT/ICU capacity, accepts/declines pre-alerts, verifies PIN once." },
                { r: "Police SI (eDAR)", d: "Scoped strictly to ONE station ps_code. Authenticates PM-RAHAT 24h / 48h cases & exports FHIR R4." },
                { r: "State Admin / CoERS", d: "Approves institutional onboarding, monitors SHAS 14555 turn-away escalations & verifies hash-chain audit integrity." },
              ].map((x) => (
                <div key={x.r} className="border-l-2 border-[#2448BF] pl-3.5">
                  <div className="font-semibold text-[#111E55]">{x.r}</div>
                  <p className="mt-0.5 leading-relaxed text-[#2448BF]/80">{x.d}</p>
                </div>
              ))}
            </div>
            <div className="mt-6 border-t border-[#2448BF]/25 pt-4 font-mono text-[10px] leading-relaxed text-[#2448BF]/70">
              Production policy: zero credentials are embedded in client code. Administrators provision and rotate accounts using <code>scripts/bootstrap_accounts.py</code>.
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
