import { useEffect, useState } from "react";
import { ArrowLeft, CheckCircle2, LocateFixed, PhoneCall, ShieldCheck } from "lucide-react";
import { api } from "../api";
import type { HelperAlertResponse, HospitalRow, TriageFlags } from "../types";
import { LiveStreetMap } from "./LiveStreetMap";

interface Props {
  onBack: () => void;
}

/**
 * ZERO-LOGIN, 2-3 TAP EMERGENCY HELPER FLOW (MV Act s.134A anonymous).
 * Intentionally zero slow scroll animations — speed saves lives!
 */
export function HelperFlow({ onBack }: Props) {
  const [lang, setLang] = useState<"en" | "or">("en");
  const [district, setDistrict] = useState<"SNG" | "KHR">("SNG");
  const [lat, setLat] = useState<number>(21.8832);
  const [lon, setLon] = useState<number>(84.9381);
  const [gpsStatus, setGpsStatus] = useState("Auto-locating or tap map");
  const [showMap, setShowMap] = useState(false);
  const [hosps, setHosps] = useState<HospitalRow[]>([]);
  const [flags, setFlags] = useState<TriageFlags>({ moi: "M2", helmet: "H0", bleeding: "B1", unresponsive: "U1" });
  const [submitting, setSubmitting] = useState(false);
  const [err, setErr] = useState("");
  const [result, setResult] = useState<HelperAlertResponse | null>(null);

  // Tap-1 convenience: try real browser geolocation once on mount
  useEffect(() => {
    if ("geolocation" in navigator) {
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const la = Number(pos.coords.latitude.toFixed(6));
          const lo = Number(pos.coords.longitude.toFixed(6));
          // Only auto-assign inside Odisha service bounds, else let user pick district/map
          if (la >= 17.5 && la <= 23.0 && lo >= 81.0 && lo <= 87.5) {
            setLat(la);
            setLon(lo);
            setDistrict(la > 21.0 ? "SNG" : "KHR");
            setGpsStatus("Live GPS locked ✓");
          } else {
            setGpsStatus("Outside Odisha — pick corridor below");
          }
        },
        () => setGpsStatus("GPS unavailable — tap corridor or map"),
        { timeout: 4000 }
      );
    }
  }, []);

  useEffect(() => {
    if (showMap) {
      api.publicHospitals(district).then((r) => setHosps(r.hospitals)).catch(() => {});
    }
  }, [showMap, district]);

  const sendAlert = async () => {
    setSubmitting(true);
    setErr("");
    try {
      const res = await api.helperAlert({
        lat,
        lon,
        district_code: district,
        flags,
        caller_phone: "0000000000", // Optional; zero PII mandatory at scene!
        ingress_mode: "WEB_HELPER",
      });
      setResult(res);
    } catch (e) {
      setErr((e as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  const t = {
    en: {
      title: "Emergency Help — No Login",
      sub: "Tap what you see and hit Send. Zero account or Aadhaar required.",
      loc: "1. Where is the crash?",
      what: "2. Tap what happened",
      send: "3. Send Emergency Alert Now",
      done: "Help Alert Registered",
      pinTitle: "Your Private 6-Digit Rah-Veer PIN",
      pinNote: "Screenshot this PIN. Never share it before hospital arrival — it protects your ₹25,000 Good Samaritan reward.",
    },
    or: {
      title: "ଜରୁରୀ ସହାୟତା — ଲଗଇନ୍ ନାହିଁ",
      sub: "ଯାହା ଦେଖୁଛନ୍ତି ଟ୍ୟାପ୍ କରି ପଠାନ୍ତୁ। ଆକାଉଣ୍ଟ କିମ୍ବା ଆଧାର ଦରକାର ନାହିଁ।",
      loc: "୧. ଦୁର୍ଘଟଣା କେଉଁଠି ହୋଇଛି?",
      what: "୨. କ’ଣ ହୋଇଛି ଟ୍ୟାପ୍ କରନ୍ତୁ",
      send: "୩. ଏବେ ଜରୁରୀ ଆଲର୍ଟ ପଠାନ୍ତୁ",
      done: "ଆଲର୍ଟ ପଞ୍ଜୀକୃତ ହୋଇଛି",
      pinTitle: "ଆପଣଙ୍କ ଗୁପ୍ତ ୬-ଅଙ୍କ PIN",
      pinNote: "ଏହି PIN ସ୍କ୍ରିନସଟ୍ କରନ୍ତୁ। ହସ୍ପିଟାଲ୍ ପୂର୍ବରୁ କାହାକୁ ଦିଅନ୍ତୁ ନାହିଁ।",
    },
  }[lang];

  return (
    <div className="min-h-screen bg-[#F6F5FF] text-[#111E55]">
      <header className="sticky top-0 z-30 border-b border-[#2448BF]/25 bg-[#F6F5FF]/95 backdrop-blur">
        <div className="mx-auto flex max-w-2xl items-center justify-between px-4 py-3">
          <button onClick={onBack} className="inline-flex items-center gap-1.5 text-sm font-medium text-[#2448BF]">
            <ArrowLeft className="h-4 w-4" /> Back
          </button>
          <span className="font-mono text-[11px] font-medium uppercase tracking-widest text-[#047857]">
            No Login · s.134A Safe
          </span>
          <button
            onClick={() => setLang(lang === "en" ? "or" : "en")}
            className="border border-[#2448BF] px-2.5 py-1 text-xs font-medium text-[#2448BF]"
          >
            {lang === "en" ? "ଓଡ଼ିଆ" : "EN"}
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-2xl px-4 py-6 pb-16">
        {result ? (
          <div className="space-y-4">
            <div className="border-2 border-[#047857] bg-[#ECFDF5] p-6 text-center">
              <CheckCircle2 className="mx-auto h-10 w-10 text-[#047857]" />
              <h1 className="font-display mt-2 text-3xl font-normal text-[#064E3B]">{t.done}</h1>
              <p className="mt-1 font-mono text-sm font-bold text-[#047857]">
                Case {result.incident_id} · DIGIPIN {result.digipin_formatted}
              </p>
              <div className="mt-5 border border-[#047857]/40 bg-white p-4">
                <div className="font-mono text-[10px] font-bold uppercase tracking-widest text-[#B45309]">{t.pinTitle}</div>
                <div className="mt-1 font-mono text-4xl font-bold tracking-[0.28em] text-[#111E55]">
                  {result.private_pin6}
                </div>
                <p className="mt-2 text-xs text-slate-600">{t.pinNote}</p>
              </div>
              <div className="mt-4 border border-[#2448BF]/30 bg-[#F6F5FF] p-3 text-left text-xs text-[#111E55]">
                <div className="font-mono text-[10px] uppercase text-[#2448BF]">Recommended Ready Hospital</div>
                <div className="mt-0.5 text-sm font-bold">{result.recommended_hospital.name}</div>
                <div className="text-[#047857]">
                  Est. {result.recommended_hospital.etdc_min}m ETDC · 24×7 CT: {result.recommended_hospital.has_ct_24x7 ? "YES" : "NO"} · PS: {result.ps_code}
                </div>
              </div>
            </div>

            <a href={result.sms_uri_112} className="flex w-full items-center justify-center gap-2 bg-[#111E55] py-4 text-sm font-semibold text-white">
              📩 Also Send Offline Backup SMS to 112 ({result.sms_ascii_frame.ascii_bytes} B)
            </a>
            <a href="tel:112" className="flex w-full items-center justify-center gap-2 border-2 border-[#2448BF] bg-white py-3.5 text-sm font-semibold text-[#2448BF]">
              <PhoneCall className="h-4 w-4" /> Voice Call 112 Directly
            </a>
            <button onClick={() => setResult(null)} className="w-full py-2 text-xs font-medium text-[#2448BF] underline">
              Report another incident
            </button>
          </div>
        ) : (
          <div className="space-y-5">
            <div>
              <h1 className="font-display text-3xl font-normal text-[#111E55] sm:text-4xl">{t.title}</h1>
              <p className="mt-1.5 text-sm text-[#2448BF]/80">{t.sub}</p>
            </div>

            {/* Step 1: Location (Auto GPS or 1-tap corridor) */}
            <div className="border border-[#2448BF] bg-white p-4">
              <div className="flex items-center justify-between gap-2">
                <span className="font-mono text-xs font-bold uppercase tracking-wide text-[#2448BF]">{t.loc}</span>
                <span className="inline-flex items-center gap-1 font-mono text-[10px] text-[#047857]">
                  <LocateFixed className="h-3.5 w-3.5" /> {gpsStatus}
                </span>
              </div>
              <div className="mt-3 grid grid-cols-2 gap-2">
                <button
                  onClick={() => { setDistrict("SNG"); setLat(21.8832); setLon(84.9381); setGpsStatus("NH-143 selected"); }}
                  className={`border py-2.5 text-xs font-semibold ${district === "SNG" ? "border-[#2448BF] bg-[#2448BF] text-white" : "border-[#2448BF]/40 text-[#111E55]"}`}
                >
                  Sundargarh (NH-143)
                </button>
                <button
                  onClick={() => { setDistrict("KHR"); setLat(20.2230); setLon(85.6765); setGpsStatus("NH-16 selected"); }}
                  className={`border py-2.5 text-xs font-semibold ${district === "KHR" ? "border-[#2448BF] bg-[#2448BF] text-white" : "border-[#2448BF]/40 text-[#111E55]"}`}
                >
                  Khordha (NH-16)
                </button>
              </div>
              <div className="mt-2.5 flex items-center justify-between text-[11px] text-[#2448BF]/80">
                <code className="font-mono">{lat.toFixed(4)}, {lon.toFixed(4)}</code>
                <button onClick={() => setShowMap(!showMap)} className="font-semibold underline">
                  {showMap ? "Hide map" : "Fine-tune pin on map"}
                </button>
              </div>
              {showMap && (
                <div className="mt-3">
                  <LiveStreetMap
                    centerLat={lat}
                    centerLon={lon}
                    crashLat={lat}
                    crashLon={lon}
                    hospitals={hosps}
                    heightClass="h-[260px]"
                    onPickLocation={(la, lo) => { setLat(la); setLon(lo); setGpsStatus("Map pin updated ✓"); }}
                  />
                </div>
              )}
            </div>

            {/* Step 2: 2–3 Big Thumb Buttons */}
            <div className="border border-[#2448BF] bg-white p-4">
              <div className="font-mono text-xs font-bold uppercase tracking-wide text-[#2448BF]">{t.what}</div>
              <div className="mt-3 grid grid-cols-2 gap-3">
                {[
                  { k: "moi", active: flags.moi === "M2", toggle: () => setFlags((f) => ({ ...f, moi: f.moi === "M2" ? "M1" : "M2" })), emoji: "🛵", label: lang === "en" ? "Bike / Truck" : "ବାଇକ୍ / ଟ୍ରକ୍", danger: false },
                  { k: "bleed", active: flags.bleeding === "B1", toggle: () => setFlags((f) => ({ ...f, bleeding: f.bleeding === "B1" ? "B0" : "B1" })), emoji: "🩸", label: lang === "en" ? "Heavy Bleeding" : "ରକ୍ତସ୍ରାବ", danger: true },
                  { k: "unr", active: flags.unresponsive === "U1", toggle: () => setFlags((f) => ({ ...f, unresponsive: f.unresponsive === "U1" ? "U0" : "U1" })), emoji: "⚠️", label: lang === "en" ? "Unresponsive" : "ଅଚେତ", danger: true },
                  { k: "hel", active: flags.helmet === "H0", toggle: () => setFlags((f) => ({ ...f, helmet: f.helmet === "H0" ? "H1" : "H0" })), emoji: "⛑️", label: lang === "en" ? "No Helmet" : "ହେଲମେଟ୍ ନାହିଁ", danger: false },
                ].map((b) => (
                  <button
                    key={b.k}
                    onClick={b.toggle}
                    className={`flex min-h-[88px] flex-col items-center justify-center gap-1 border-2 px-3 py-4 text-sm font-semibold transition active:scale-[0.98] ${
                      b.active
                        ? b.danger
                          ? "border-[#DC2626] bg-[#FEF2F2] text-[#991B1B]"
                          : "border-[#2448BF] bg-[#E8ECFF] text-[#111E55]"
                        : "border-slate-200 bg-[#F6F5FF] text-slate-600"
                    }`}
                  >
                    <span className="text-2xl">{b.emoji}</span>
                    <span>{b.label}</span>
                    <span className={`font-mono text-[9px] uppercase tracking-wider px-1.5 py-0.5 ${b.active ? (b.danger ? "bg-[#DC2626] text-white" : "bg-[#2448BF] text-white") : "bg-slate-200 text-slate-600"}`}>
                      {b.active ? (lang === "en" ? "ACTIVE ✓" : "ସକ୍ରିୟ ✓") : (lang === "en" ? "Tap to add" : "ଯୋଡ଼ନ୍ତୁ")}
                    </span>
                  </button>
                ))}
              </div>
            </div>

            {err && <div className="border border-[#DC2626] bg-[#FEF2F2] p-3 text-xs font-semibold text-[#991B1B]">{err}</div>}

            {/* Step 3: One Giant Send Button */}
            <button
              onClick={sendAlert}
              disabled={submitting}
              className="w-full bg-[#047857] py-4.5 text-base font-bold text-white shadow-sm transition hover:bg-[#065F46] active:scale-[0.99] disabled:opacity-60"
            >
              {submitting ? "Sending Alert…" : t.send}
            </button>

            <a href="tel:112" className="flex w-full items-center justify-center gap-2 border border-[#2448BF] bg-white py-3 text-sm font-medium text-[#2448BF]">
              <PhoneCall className="h-4 w-4" /> Weak signal? Call 112 directly (no internet needed)
            </a>

            <div className="flex items-center justify-center gap-1.5 text-[11px] text-[#2448BF]/70">
              <ShieldCheck className="h-3.5 w-3.5" /> Zero personal info required at scene · Outside CDSCO diagnostic scope
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
