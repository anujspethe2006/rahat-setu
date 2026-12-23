/* Vanilla TS <50 KB gzipped offline Field Trigger PWA (Zero React runtime!) */
const GRID = [
  ["F", "C", "9", "8"],
  ["J", "3", "2", "7"],
  ["K", "4", "5", "6"],
  ["L", "M", "P", "T"],
];

function encodeDigipin(lat: number, lon: number): string {
  let minLat = 2.5, maxLat = 38.5, minLon = 63.5, maxLon = 99.5;
  let out = "";
  for (let i = 0; i < 10; i++) {
    const ld = (maxLat - minLat) / 4;
    const od = (maxLon - minLon) / 4;
    let r = Math.min(3, Math.max(0, 3 - Math.floor((lat - minLat) / ld)));
    let c = Math.min(3, Math.max(0, Math.floor((lon - minLon) / od)));
    out += GRID[r][c];
    maxLat -= ld * r;
    minLat = maxLat - ld;
    minLon += od * c;
    maxLon = minLon + od;
  }
  return `${out.slice(0, 3)}-${out.slice(3, 6)}-${out.slice(6)}`;
}

function randomPin6(): string {
  const buf = new Uint32Array(1);
  crypto.getRandomValues(buf);
  return String(buf[0] % 1_000_000).padStart(6, "0");
}

const state = {
  moi: "M2",
  helmet: "H0",
  bleeding: "B1",
  unresponsive: "U1",
  lat: 21.8832,
  lon: 84.9381,
  pin6: randomPin6(),
  lang: "en" as "en" | "or",
  lastResult: "",
};

const LBL = {
  en: {
    sub: "Zero-PII Offline Field Trigger · Repeat Rakshak / 108 Crew",
    b1: "2W + Truck",
    b2: "Heavy Bleeding",
    b3: "Unresponsive",
    b4: "No Helmet",
    sms: "Send Native 2G SMS to 112",
    gen: "Send Emergency Alert (Zero Login)",
    warn: "Keep this 6-digit PIN private — never share before hospital arrival.",
    call: "No data? Missed call / dial 112",
  },
  or: {
    sub: "ସୁରକ୍ଷିତ ଅଫଲାଇନ ସୂଚନା · ଶୂନ୍ୟ ବ୍ୟକ୍ତିଗତ ତଥ୍ୟ (s.134A)",
    b1: "ବାଇକ୍ + ଟ୍ରକ୍",
    b2: "ରକ୍ତସ୍ରାବ",
    b3: "ଅଚେତ",
    b4: "ହେଲମେଟ୍ ନାହିଁ",
    sms: "112 କୁ SMS ପଠାନ୍ତୁ (2G)",
    gen: "ଜରୁରୀ ଆଲର୍ଟ ପଠାନ୍ତୁ (ଲଗଇନ୍ ନାହିଁ)",
    warn: "ଏହି ୬-ଅଙ୍କ PIN ଗୁପ୍ତ ରଖନ୍ତୁ — ହସ୍ପିଟାଲ୍ ପୂର୍ବରୁ କାହାକୁ ଦିଅନ୍ତୁ ନାହିଁ।",
    call: "ନେଟ ନାହିଁ? 112 କୁ କଲ୍ କରନ୍ତୁ",
  },
};

function buildSms(): string {
  return `RS2 ${state.lat.toFixed(4)} ${state.lon.toFixed(4)} ${state.moi} ${state.helmet} ${state.bleeding} ${state.unresponsive} ${state.pin6}`;
}

function render(): void {
  const t = LBL[state.lang];
  const dp = encodeDigipin(state.lat, state.lon);
  const sms = buildSms();
  const uri = `sms:112?body=${encodeURIComponent(sms)}`;

  document.getElementById("app")!.innerHTML = `
  <style>
    :root{color-scheme:light;font-family:"Segoe UI","Nirmala UI",system-ui,sans-serif;}
    *{box-sizing:border-box}
    body{margin:0;background:#071030;color:#F8FAFC;min-height:100svh;display:flex;justify-content:center}
    .wrap{width:100%;max-width:440px;padding:16px 16px 28px}
    .hdr{display:flex;justify-content:space-between;align-items:center;border-bottom:3px dashed #F59E0B;padding-bottom:10px;margin-bottom:14px}
    .brand{font-weight:800;font-size:20px;letter-spacing:.4px}
    .brand span{color:#FBBF24}
    .lang{background:#1E3A8A;color:#fff;border:1px solid #67E8F9;border-radius:8px;padding:6px 10px;font-weight:700;cursor:pointer}
    .sub{font-size:12.5px;color:#CBD5E1;margin:0 0 12px}
    .grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:14px}
    .tile{padding:18px 10px;border-radius:14px;border:2px solid #334155;background:#10214E;color:#F8FAFC;font-size:15px;font-weight:700;cursor:pointer;text-align:center;min-height:82px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}
    .tile.on{border-color:#F59E0B;background:#1E3A8A;box-shadow:0 0 0 2px rgba(245,158,11,.3)}
    .tile.red.on{border-color:#EF4444;background:#7F1D1D}
    .tile small{font-size:11px;color:#CBD5E1;font-weight:600}
    .card{background:#0B163B;border:1.5px solid #06B6D4;border-radius:14px;padding:14px;margin-bottom:12px}
    .mono{font-family:Consolas,monospace}
    .dp{color:#67E8F9;font-size:18px;font-weight:700}
    .pin{color:#FBBF24;font-size:28px;font-weight:800;letter-spacing:5px;margin:4px 0}
    .warn{font-size:11.5px;color:#CBD5E1;margin:6px 0 0}
    .btn{display:block;width:100%;text-align:center;text-decoration:none;border:none;border-radius:12px;padding:14px;font-size:15px;font-weight:800;cursor:pointer;margin-bottom:9px}
    .btn-amber{background:#F59E0B;color:#071030}
    .btn-green{background:#059669;color:#FFFFFF}
    .btn-line{background:transparent;border:1.5px solid #67E8F9;color:#67E8F9}
    .sms{font-size:11.5px;background:#040A1E;padding:8px 10px;border-radius:8px;color:#93C5FD;word-break:break-all;margin-bottom:12px}
    .ok{background:#064E3B;border:1px solid #10B981;color:#ECFDF5;padding:10px;border-radius:10px;font-size:12.5px;margin-top:8px}
    .foot{text-align:center;font-size:11px;color:#94A3B8;margin-top:10px}
  </style>
  <main class="wrap">
    <div class="hdr">
      <div class="brand">RAHAT-<span>SETU</span></div>
      <button class="lang" id="langBtn">${state.lang === "en" ? "ଓଡ଼ିଆ" : "EN"}</button>
    </div>
    <p class="sub">${t.sub}</p>
    <div class="grid">
      <button class="tile ${state.moi === "M2" ? "on" : ""}" id="tMoi">🛵 ${t.b1}<small>${state.moi}</small></button>
      <button class="tile red ${state.bleeding === "B1" ? "on" : ""}" id="tBld">🩸 ${t.b2}<small>${state.bleeding}</small></button>
      <button class="tile red ${state.unresponsive === "U1" ? "on" : ""}" id="tUnr">⚠️ ${t.b3}<small>${state.unresponsive}</small></button>
      <button class="tile ${state.helmet === "H0" ? "on" : ""}" id="tHel">⛑️ ${t.b4}<small>${state.helmet}</small></button>
    </div>
    <div class="card">
      <div style="font-size:11px;color:#94A3B8;font-weight:700">DIGIPIN (4m × 4m · OFFLINE)</div>
      <div class="mono dp">${dp}</div>
      <div style="font-size:11px;color:#94A3B8;font-weight:700;margin-top:8px">SECRET RAH-VEER PIN (0 SCENE PII)</div>
      <div class="mono pin">${state.pin6}</div>
      <button class="btn-line" style="padding:5px 10px;border-radius:8px;font-size:11.5px;cursor:pointer" id="newPin">↻ Rotate PIN</button>
      <p class="warn">${t.warn}</p>
    </div>
    <div class="sms mono">SMS (${sms.length} B ASCII): ${sms}</div>
    <a class="btn btn-amber" href="${uri}">📩 ${t.sms}</a>
    <button class="btn btn-green" id="sendApi">🚑 ${t.gen}</button>
    <a class="btn btn-line" href="tel:112">📞 ${t.call}</a>
    ${state.lastResult ? `<div class="ok">${state.lastResult}</div>` : ""}
    <div class="foot">Non-diagnostic logistics only · MV Act s.134A · Team Savyasachi</div>
  </main>`;

  document.getElementById("langBtn")!.onclick = () => { state.lang = state.lang === "en" ? "or" : "en"; render(); };
  document.getElementById("tMoi")!.onclick = () => { state.moi = state.moi === "M2" ? "M1" : "M2"; render(); };
  document.getElementById("tBld")!.onclick = () => { state.bleeding = state.bleeding === "B1" ? "B0" : "B1"; render(); };
  document.getElementById("tUnr")!.onclick = () => { state.unresponsive = state.unresponsive === "U1" ? "U0" : "U1"; render(); };
  document.getElementById("tHel")!.onclick = () => { state.helmet = state.helmet === "H0" ? "H1" : "H0"; render(); };
  document.getElementById("newPin")!.onclick = () => { state.pin6 = randomPin6(); render(); };
  document.getElementById("sendApi")!.onclick = async () => {
    try {
      const r = await fetch("/v2/public/helper/alert", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          lat: state.lat,
          lon: state.lon,
          district_code: "SNG",
          flags: {
            moi: state.moi,
            helmet: state.helmet,
            bleeding: state.bleeding,
            unresponsive: state.unresponsive,
          },
          caller_phone: "0000000000",
          ingress_mode: "RAKSHAK_APP",
          pin6: state.pin6,
        }),
      });
      const j = await r.json();
      state.lastResult = r.ok
        ? `Sent! Case ${j.incident_id} → ${j.recommended_hospital.name} (${Math.round(j.recommended_hospital.etdc_min)}m ETDC) · PIN ${j.private_pin6}`
        : `Server response: ${j.detail?.message || r.status}`;
    } catch {
      state.lastResult = "Offline! Use the amber SMS button above — queues automatically on 2G.";
    }
    render();
  };
}

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/pwa/sw.js").catch(() => {});
}
render();
