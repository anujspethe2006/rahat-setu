import { useEffect, useRef, useState } from "react";
import { motion, useScroll, useSpring, useTransform } from "framer-motion";
import { Ambulance, ArrowRight, Clock, Hospital, Lock, PhoneCall, ShieldCheck } from "lucide-react";
import { api } from "../api";
import type { HospitalRow, PublicStats } from "../types";
import { LiveStreetMap } from "./LiveStreetMap";

interface Props {
  onOpenHelper: () => void;
  onOpenLogin: () => void;
}

const EASE_OUT_CUBIC: [number, number, number, number] = [0.33, 1, 0.68, 1];

function MaskedWords({ text, className = "", delay = 0 }: { text: string; className?: string; delay?: number }) {
  const words = text.split(" ");
  return (
    <span className={className}>
      {words.map((w, i) => (
        <span key={i} className="inline-block overflow-hidden align-top pb-[0.14em] -mb-[0.14em] mr-[0.22em]">
          <motion.span
            className="inline-block"
            initial={{ y: "85%", opacity: 0.4 }}
            animate={{ y: "0%", opacity: 1 }}
            transition={{ duration: 0.4, delay: delay + i * 0.03, ease: EASE_OUT_CUBIC }}
          >
            {w}
          </motion.span>
        </span>
      ))}
    </span>
  );
}

const PIPELINE_STEPS = [
  {
    id: "helper",
    index: "01",
    role: "Public Witness · No Login",
    title: "Two or three taps. Zero personal data at the crash.",
    body: "Anyone passing by reports a crash in under 5 seconds — via this mobile-first web trigger, offline 4-icon PWA, or a plain 2G missed call / Odia IVR. Only a 4m × 4m DIGIPIN and a salted SHA-256 commitment leave the scene, keeping the bystander shielded under MV Act s.134A.",
    meta: "38 B ASCII SMS  ·  4.3 KB Offline PWA  ·  0 Login Wall",
    icon: PhoneCall,
    accent: "#B45309",
  },
  {
    id: "dispatch",
    index: "02",
    role: "108 EMRI Control · Authenticated",
    title: "Routes to a ready trauma centre — not a transfer trap.",
    body: "Under Odisha’s 10 Dec 2026 108 SOP, dropping a severe victim at a CT-less clinic blocks 108 secondary transfer afterward. RAHAT-SETU gates routing on live 24×7 CT, ICU, and trauma readiness across real OpenStreetMap hospitals and OSRM road curves.",
    meta: "Real OSM + OSRM Roads  ·  4h TTL Freshness Decay",
    icon: Ambulance,
    accent: "#2448BF",
  },
  {
    id: "hospital",
    index: "03",
    role: "Arogya Mitra Desk · Scoped RBAC",
    title: "Zero new nurse clicks. Zero gate biometrics.",
    body: "Pre-arrival notices hit Odisha’s already-mandated 24×7 Arogya Mitra help desk — scoped strictly to its own hospital ID. One tap accepts the bed (90s web / 180s SMS cascade), waives upfront deposit delays, and verifies the bystander’s secret PIN once.",
    meta: "Scoped Hospital JWT  ·  Anti-Hijack Commit-Reveal",
    icon: Hospital,
    accent: "#047857",
  },
  {
    id: "police",
    index: "04",
    role: "Police SI (eDAR) · Scoped Badge",
    title: "A live 24h / 48h clock so cashless care never stalls.",
    body: "Police stations receive pre-filled eDAR coordinates, DIGIPIN, hospital ID, and TMS 2.0 treatment drafts — with a T-6h SMS nudge ahead of the statutory PM-RAHAT deadline. One 2-minute confirmation unlocks Days 2–7 cashless care and queues the ₹25,000 Rah-Veer reward.",
    meta: "NRCeS FHIR R4  ·  Tamper-Evident Audit Chain",
    icon: Clock,
    accent: "#DC2626",
  },
];

export function LandingPage({ onOpenHelper, onOpenLogin }: Props) {
  const [stats, setStats] = useState<PublicStats | null>(null);
  const [mapHosps, setMapHosps] = useState<HospitalRow[]>([]);
  const [district, setDistrict] = useState<"SNG" | "KHR">("SNG");
  const [demoRoute, setDemoRoute] = useState<Array<[number, number]>>([]);
  const [activeStep, setActiveStep] = useState(0);
  const heroRef = useRef<HTMLElement | null>(null);
  const stepRefs = useRef<Array<HTMLDivElement | null>>([]);

  const { scrollYProgress } = useScroll();
  const smoothProgress = useSpring(scrollYProgress, { stiffness: 160, damping: 28, restDelta: 0.001 });

  // Subtle capital.xyz-inspired hero scrub (GPU transform only)
  const { scrollYProgress: heroScroll } = useScroll({ target: heroRef, offset: ["start start", "end start"] });
  const heroScale = useTransform(heroScroll, [0, 1], [1, 0.94]);
  const heroY = useTransform(heroScroll, [0, 1], [0, 56]);
  const heroOpacity = useTransform(heroScroll, [0, 0.85], [1, 0.35]);

  useEffect(() => {
    api.publicStats().then(setStats).catch(() => {});
  }, []);

  useEffect(() => {
    api.publicHospitals(district).then((r) => setMapHosps(r.hospitals)).catch(() => {});
    if (district === "SNG") {
      api.publicRouteGeometry(21.8832, 84.9381, 22.2272, 84.8644, "NH143_TO_JPRKL01")
        .then((g) => setDemoRoute(g.coords_latlon))
        .catch(() => setDemoRoute([]));
    } else {
      api.publicRouteGeometry(20.223, 85.6765, 20.2817, 85.7647, "NH16_TO_SUMBBR1")
        .then((g) => setDemoRoute(g.coords_latlon))
        .catch(() => setDemoRoute([]));
    }
  }, [district]);

  // Step observer for sticky split-screen showcase & floating frosted dock
  useEffect(() => {
    const obs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const idx = Number(entry.target.getAttribute("data-step"));
            if (!Number.isNaN(idx)) setActiveStep(idx);
          }
        });
      },
      { rootMargin: "-38% 0px -38% 0px", threshold: 0.1 }
    );
    stepRefs.current.forEach((el) => el && obs.observe(el));
    return () => obs.disconnect();
  }, []);

  const currentStep = PIPELINE_STEPS[activeStep];
  const StepIcon = currentStep.icon;

  return (
    <div className="min-h-screen bg-[#F6F5FF] text-[#111E55]">
      {/* Top Scroll Progress Hairline */}
      <motion.div
        style={{ scaleX: smoothProgress, transformOrigin: "0% 50%" }}
        className="fixed left-0 right-0 top-0 z-50 h-[2.5px] bg-[#2448BF]"
      />

      {/* Minimal Architectural Header */}
      <header className="sticky top-0 z-40 border-b border-[#2448BF]/20 bg-[#F6F5FF]/85 backdrop-blur-md">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-3.5">
          <a href="#top" className="flex items-center gap-2.5">
            <span className="inline-flex h-8 w-8 items-center justify-center border border-[#2448BF] bg-[#F6F5FF] font-mono text-xs font-bold text-[#2448BF]">
              RS
            </span>
            <span className="font-display text-xl font-medium tracking-tight text-[#111E55]">
              Rahat-Setu
            </span>
          </a>
          <div className="hidden items-center gap-7 text-sm font-medium text-[#2448BF] md:flex">
            <a href="#evidence" className="hover:underline">Evidence</a>
            <a href="#pipeline" className="hover:underline">How It Works</a>
            <a href="#network" className="hover:underline">Live Map</a>
            <a href="#roles" className="hover:underline">Access</a>
          </div>
          <div className="flex items-center gap-2.5">
            <button
              onClick={onOpenLogin}
              className="hidden border border-[#2448BF] px-4 py-1.5 text-sm font-medium text-[#2448BF] transition hover:bg-[#2448BF]/10 sm:inline-block"
            >
              Official Sign In
            </button>
            <button
              onClick={onOpenHelper}
              className="bg-[#2448BF] px-4 py-1.5 text-sm font-medium text-white transition hover:bg-[#1A38A0]"
            >
              Report Crash
            </button>
          </div>
        </div>
      </header>

      {/* HERO — Sarvam Typography + Parable Soft Sky-to-Lavender Wash + Capital Scroll Scrub */}
      <section id="top" ref={heroRef} className="parable-hero-bg relative overflow-hidden border-b border-[#2448BF]/25">
        <motion.div
          style={{ scale: heroScale, y: heroY, opacity: heroOpacity }}
          className="mx-auto max-w-6xl px-5 pb-20 pt-20 md:pb-28 md:pt-28"
        >
          <motion.p
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.55, ease: EASE_OUT_CUBIC }}
            className="mb-6 font-mono text-[11px] font-medium uppercase tracking-[2.4px] text-[#2448BF]"
          >
            Odisha Road Safety Infrastructure  ·  Team Savyasachi  ·  Theme 03
          </motion.p>

          <h1 className="font-display max-w-4xl text-[42px] font-normal leading-[1.08] tracking-[-0.025em] text-[#111E55] sm:text-[58px] md:text-[72px]">
            <MaskedWords text="No hospital door stays closed in the Golden Hour." delay={0.02} />
          </h1>

          <motion.p
            initial={{ opacity: 0.4, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.16, ease: EASE_OUT_CUBIC }}
            className="mt-7 max-w-2xl text-base leading-[1.7] text-[#2448BF]/85 md:text-[19px]"
          >
            Connecting a witness’s 2G phone to a verified CT-ready hospital, Odisha’s existing 24×7{" "}
            <span className="font-medium text-[#111E55]">Arogya Mitra</span> desk, and the statutory{" "}
            <span className="font-medium text-[#111E55]">PM-RAHAT 24h / 48h eDAR</span> clock — with zero citizen hardware and zero login wall for bystanders.
          </motion.p>

          {/* Dual Action CTAs: Rotating Glow Helper (NO LOGIN) + Official Sign In */}
          <motion.div
            initial={{ opacity: 0.65, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.36, delay: 0.22, ease: EASE_OUT_CUBIC }}
            className="mt-10 flex flex-wrap items-center gap-4"
          >
            <div className="glow-cta-wrap">
              <button
                onClick={onOpenHelper}
                className="relative z-10 flex items-center gap-2.5 rounded-full bg-[#111E55] px-7 py-3.5 text-sm font-medium text-white transition hover:bg-[#1E3180]"
              >
                <PhoneCall className="h-4 w-4 text-[#FBBF24]" />
                Witnessed a Crash — Report Now (No Login)
                <ArrowRight className="h-4 w-4" />
              </button>
            </div>
            <button
              onClick={onOpenLogin}
              className="flex items-center gap-2 rounded-full border border-[#2448BF] bg-[#F6F5FF] px-6 py-3.5 text-sm font-medium text-[#2448BF] transition hover:bg-[#2448BF]/10"
            >
              <Lock className="h-4 w-4" />
              Official Portal Sign In
            </button>
          </motion.div>

          <p className="mt-5 font-mono text-[11px] text-[#2448BF]/70">
            Zero-login helper flow takes 2–3 taps  ·  MV Act s.134A anonymous  ·  Non-diagnostic logistics (outside CDSCO MDSW 2026)
          </p>
        </motion.div>
      </section>

      {/* REAL EVIDENCE — Parable 1px Cobalt Collapsed Grid */}
      <section id="evidence" className="mx-auto max-w-6xl px-5 py-20">
        <p className="font-mono text-[11px] font-medium uppercase tracking-[2.4px] text-[#2448BF]">
          Verified National &amp; Odisha Data
        </p>
        <h2 className="font-display mt-3 max-w-2xl text-[32px] font-normal leading-[1.16] text-[#111E55] md:text-[42px]">
          Three live mandates created today’s Golden-Hour gap.
        </h2>

        <div className="mt-10 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { num: "50.7", lbl: "Odisha 2025 Severity", sub: "Deaths per 100 crashes (+38.1% vs India 2025’s 36.7 · MoRTH 2025)." },
            { num: "67.7%", lbl: "Inter-Hospital Referrals", sub: "Severe trauma patients bounced between facilities (PubMed cohort)." },
            { num: stats ? String(stats.network.total_hospitals_osm) : "107+", lbl: "Real OSM Hospitals Loaded", sub: `${stats?.network.sundargarh_hospitals ?? 44} Sundargarh · ${stats?.network.khordha_hospitals ?? 63} Khordha (live Overpass records).` },
            { num: "₹1.5L", lbl: "PM-RAHAT Cashless Cover", sub: "7 days nationwide (13 Feb 2026) — hinges on 24h / 48h police eDAR auth." },
          ].map((item, idx) => (
            <motion.div
              key={item.lbl}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true, amount: 0.25 }}
              transition={{ duration: 0.6, delay: idx * 0.08, ease: EASE_OUT_CUBIC }}
              className="grid-cell-cobalt p-7"
            >
              <div className="font-display text-[44px] font-normal leading-none text-[#111E55]">{item.num}</div>
              <div className="mt-3 text-sm font-medium text-[#2448BF]">{item.lbl}</div>
              <p className="mt-2 text-[13px] leading-relaxed text-[#2448BF]/75">{item.sub}</p>
            </motion.div>
          ))}
        </div>
      </section>

      {/* STICKY SPLIT-SCREEN 4-ROLE PIPELINE (capital.xyz signature!) */}
      <section id="pipeline" className="border-y border-[#2448BF]/25 bg-[#F0F1FF]/60 py-20">
        <div className="mx-auto max-w-6xl px-5">
          <p className="font-mono text-[11px] font-medium uppercase tracking-[2.4px] text-[#2448BF]">
            Role-Separated Architecture
          </p>
          <h2 className="font-display mt-3 max-w-2xl text-[32px] font-normal leading-[1.16] text-[#111E55] md:text-[42px]">
            One workflow, four distinct role surfaces.
          </h2>

          <div className="mt-12 grid gap-10 lg:grid-cols-[420px_1fr] lg:items-start">
            {/* Sticky Left Card */}
            <div className="lg:sticky lg:top-28">
              <motion.div
                key={currentStep.id}
                initial={{ opacity: 0.35, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.45, ease: EASE_OUT_CUBIC }}
                className="border border-[#2448BF] bg-[#F6F5FF] p-8"
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono text-xs font-medium tracking-widest text-[#2448BF]">
                    STAGE {currentStep.index} / 04
                  </span>
                  <span className="inline-flex h-10 w-10 items-center justify-center border border-[#2448BF]/40 bg-white" style={{ color: currentStep.accent }}>
                    <StepIcon className="h-5 w-5" />
                  </span>
                </div>
                <div className="mt-6 font-mono text-[11px] uppercase tracking-[1.6px]" style={{ color: currentStep.accent }}>
                  {currentStep.role}
                </div>
                <h3 className="font-display mt-3 text-[28px] font-normal leading-[1.15] text-[#111E55]">
                  {currentStep.title}
                </h3>
                <div className="mt-6 border-t border-[#2448BF]/25 pt-4 font-mono text-[11px] text-[#2448BF]">
                  {currentStep.meta}
                </div>
              </motion.div>
            </div>

            {/* Right Scrolling Steps */}
            <div className="space-y-12 lg:space-y-24 lg:py-8">
              {PIPELINE_STEPS.map((st, idx) => (
                <div
                  key={st.id}
                  data-step={idx}
                  ref={(el) => { stepRefs.current[idx] = el; }}
                  className={`border-l-2 pl-6 transition-opacity duration-500 ${activeStep === idx ? "border-[#2448BF] opacity-100" : "border-[#2448BF]/20 opacity-50"}`}
                >
                  <div className="font-mono text-xs text-[#2448BF]">{st.index} · {st.role}</div>
                  <h3 className="font-display mt-2 text-2xl font-normal text-[#111E55]">{st.title}</h3>
                  <p className="mt-3 max-w-xl text-[15px] leading-[1.7] text-[#2448BF]/85">{st.body}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* LIVE REAL OPENSTREETMAP NETWORK */}
      <section id="network" className="mx-auto max-w-6xl px-5 py-20">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="font-mono text-[11px] font-medium uppercase tracking-[2.4px] text-[#2448BF]">
              Real Geospatial Infrastructure
            </p>
            <h2 className="font-display mt-3 text-[32px] font-normal leading-[1.16] text-[#111E55] md:text-[40px]">
              Explore real OpenStreetMap hospitals &amp; corridors.
            </h2>
          </div>
          <div className="flex border border-[#2448BF]">
            {(["SNG", "KHR"] as const).map((dc) => (
              <button
                key={dc}
                onClick={() => setDistrict(dc)}
                className={`px-4 py-2 font-mono text-xs font-medium transition ${
                  district === dc ? "bg-[#2448BF] text-white" : "bg-[#F6F5FF] text-[#2448BF] hover:bg-[#2448BF]/10"
                }`}
              >
                {dc === "SNG" ? "Sundargarh (NH-143)" : "Khordha (NH-16)"}
              </button>
            ))}
          </div>
        </div>
        <div className="mt-7">
          <LiveStreetMap
            centerLat={district === "SNG" ? 22.09 : 20.24}
            centerLon={district === "SNG" ? 84.72 : 85.76}
            crashLat={district === "SNG" ? 21.8832 : 20.223}
            crashLon={district === "SNG" ? 84.9381 : 85.6765}
            winnerId={district === "SNG" ? "JPRKL01" : "SUMBBR1"}
            winnerRoute={demoRoute}
            hospitals={mapHosps}
            heightClass="h-[420px]"
          />
        </div>
        <p className="mt-3 font-mono text-[11px] text-[#2448BF]/70">
          Source: OpenStreetMap Overpass API (ODbL) · Click any marker to inspect OSM ID and listed capability. Live CT/ICU status updates are authenticated via each hospital’s Arogya Mitra desk.
        </p>
      </section>

      {/* ROLE SELECTOR GRID (Parable Cobalt Grid) */}
      <section id="roles" className="mx-auto max-w-6xl px-5 pb-32 pt-6">
        <p className="font-mono text-[11px] font-medium uppercase tracking-[2.4px] text-[#2448BF]">
          Choose Your Access Surface
        </p>
        <h2 className="font-display mt-3 text-[32px] font-normal leading-[1.16] text-[#111E55] md:text-[40px]">
          Public rescue stays open. Official operations stay locked.
        </h2>

        <div className="mt-10 grid grid-cols-1 md:grid-cols-2">
          <div className="grid-cell-cobalt flex flex-col justify-between p-8">
            <div>
              <div className="inline-flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-widest text-[#B45309]">
                <PhoneCall className="h-4 w-4" /> Public · Zero Login
              </div>
              <h3 className="font-display mt-3 text-3xl font-normal text-[#111E55]">Emergency Witness / Helper</h3>
              <p className="mt-3 text-sm leading-relaxed text-[#2448BF]/85">
                No account, no Aadhaar, no app download. Use GPS + 2–3 taps to dispatch help, receive a private 6-digit <em>Rah-Veer</em> PIN, or trigger a native 38-byte SMS to 112.
              </p>
            </div>
            <button onClick={onOpenHelper} className="mt-7 inline-flex w-fit items-center gap-2 bg-[#111E55] px-6 py-3 text-sm font-medium text-white transition hover:bg-[#1E3180]">
              Launch Helper Flow <ArrowRight className="h-4 w-4" />
            </button>
          </div>

          <div className="grid-cell-cobalt flex flex-col justify-between p-8">
            <div>
              <div className="inline-flex items-center gap-2 font-mono text-[11px] font-medium uppercase tracking-widest text-[#2448BF]">
                <ShieldCheck className="h-4 w-4" /> Scoped RBAC · JWT Login
              </div>
              <h3 className="font-display mt-3 text-3xl font-normal text-[#111E55]">108, Hospital, Police &amp; Oversight</h3>
              <p className="mt-3 text-sm leading-relaxed text-[#2448BF]/85">
                Role-separated workspaces protected by scrypt-hashed passwords and signed JWT tokens. Hospitals only access their own desk; police only access their own station’s eDAR cases.
              </p>
            </div>
            <button onClick={onOpenLogin} className="mt-7 inline-flex w-fit items-center gap-2 border border-[#2448BF] bg-white px-6 py-3 text-sm font-medium text-[#2448BF] transition hover:bg-[#2448BF] hover:text-white">
              Sign In / Request Access <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>

        <footer className="mt-16 border-t border-[#2448BF]/25 pt-8 text-xs text-[#2448BF]/70">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <span><strong>RAHAT-SETU v2.1</strong> · Team Savyasachi (Rishabh Shah, Suraj Saggam, Anuj Pethe)</span>
            <span className="font-mono">MIT Code · Apache 2.0 DIGIPIN · ODbL OpenStreetMap</span>
          </div>
          <p className="mt-2 text-[11px]">
            Transparency notice: OpenStreetMap hospital coordinates and OSRM road curves are real. Live government write-APIs (NIC eDAR, NHA TMS 2.0, EMRI 108 CAD, telecom DLT SMS, PFMS) require institutional MoUs and operate via schema-validated local adapters in this deployment.
          </p>
        </footer>
      </section>

      {/* Floating Frosted Bottom Dock (capital.xyz signature!) */}
      <div className="fixed bottom-4 left-1/2 z-40 hidden -translate-x-1/2 md:block">
        <div className="frosted-dock flex items-center gap-1 rounded-full px-2 py-1.5">
          {[
            { label: "Witness", href: "#pipeline", idx: 0 },
            { label: "108", href: "#pipeline", idx: 1 },
            { label: "Desk", href: "#pipeline", idx: 2 },
            { label: "Police", href: "#pipeline", idx: 3 },
          ].map((item) => (
            <a
              key={item.label}
              href={item.href}
              onClick={() => setActiveStep(item.idx)}
              className={`relative rounded-full px-4 py-1.5 text-xs font-medium transition ${
                activeStep === item.idx ? "bg-[#2448BF] text-white" : "text-[#2448BF] hover:bg-[#2448BF]/10"
              }`}
            >
              {item.label}
            </a>
          ))}
          <span className="mx-1 h-4 w-[1px] bg-[#2448BF]/25" />
          <button
            onClick={onOpenHelper}
            className="rounded-full bg-[#111E55] px-4 py-1.5 text-xs font-medium text-white hover:bg-[#1E3180]"
          >
            Report Crash
          </button>
        </div>
      </div>
    </div>
  );
}
