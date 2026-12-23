import { useEffect, useRef } from "react";
import L from "leaflet";
import type { HospitalRow } from "../types";

interface Props {
  centerLat: number;
  centerLon: number;
  crashLat?: number | null;
  crashLon?: number | null;
  hospitals: HospitalRow[];
  winnerId?: string | null;
  blindId?: string | null;
  winnerRoute?: [number, number][];
  blindRoute?: [number, number][];
  onPickLocation?: (lat: number, lon: number) => void;
  onSelectHospital?: (h: HospitalRow) => void;
  heightClass?: string;
}

/** Real interactive Leaflet + OpenStreetMap street map (pan/zoom, real NH roads, real OSRM polylines). */
export function LiveStreetMap({
  centerLat,
  centerLon,
  crashLat,
  crashLon,
  hospitals,
  winnerId,
  blindId,
  winnerRoute,
  blindRoute,
  onPickLocation,
  onSelectHospital,
  heightClass = "h-[400px]",
}: Props) {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current, {
      center: [centerLat, centerLon],
      zoom: 10,
      zoomControl: true,
      scrollWheelZoom: true,
    });

    // Real OpenStreetMap street tiles ("Google Maps style" real roads, towns, NH-143/NH-16!)
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 18,
    }).addTo(map);

    layerRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    if (onPickLocation) {
      map.on("click", (e: L.LeafletMouseEvent) => {
        onPickLocation(Number(e.latlng.lat.toFixed(6)), Number(e.latlng.lng.toFixed(6)));
      });
    }

    return () => {
      map.remove();
      mapRef.current = null;
      layerRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Re-draw overlays when route/hospitals/crash changes
  useEffect(() => {
    const map = mapRef.current;
    const group = layerRef.current;
    if (!map || !group) return;
    group.clearLayers();

    const boundsPts: L.LatLngExpression[] = [];

    // 1. Real OSRM polylines
    if (blindRoute && blindRoute.length >= 2 && blindId !== winnerId) {
      L.polyline(blindRoute, {
        color: "#DC2626",
        weight: 4,
        dashArray: "9 7",
        opacity: 0.9,
      }).bindTooltip("Blind Nearest Route (Secondary-Transfer Trap Risk)").addTo(group);
      boundsPts.push(...blindRoute.filter((_, i) => i % 25 === 0 || i === blindRoute.length - 1));
    }
    if (winnerRoute && winnerRoute.length >= 2) {
      L.polyline(winnerRoute, {
        color: "#047857",
        weight: 5,
        opacity: 0.95,
      }).bindTooltip("RAHAT-SETU Recommended Route (CT-Ready)").addTo(group);
      boundsPts.push(...winnerRoute.filter((_, i) => i % 25 === 0 || i === winnerRoute.length - 1));
    }

    // 2. Real OSM Hospital markers
    hospitals.forEach((h) => {
      const isWin = h.hospital_id === winnerId;
      const isBlind = h.hospital_id === blindId && h.hospital_id !== winnerId;
      const ctUp = h.has_ct_24x7 && !h.forced_ct_down;
      const color = isWin ? "#047857" : isBlind ? "#DC2626" : ctUp ? "#2448BF" : "#64748B";
      const radius = isWin ? 10 : isBlind ? 9 : ctUp ? 6 : 4;

      const marker = L.circleMarker([h.lat, h.lon], {
        radius,
        color: "#FFFFFF",
        weight: isWin || isBlind ? 3 : 1.5,
        fillColor: color,
        fillOpacity: isWin || isBlind ? 1 : 0.82,
      });

      const badge = isWin ? "WINNER · " : isBlind ? "BLIND TRAP · " : "";
      const cap = ctUp ? "24×7 CT/Trauma" : "No CT Listed";
      const src = h.osm_id ? `OSM ${h.osm_id}` : "Public Ref";
      marker.bindPopup(
        `<div style="min-width:180px;font-family:'DM Sans',sans-serif">
          <div style="font-size:10px;font-weight:700;color:${color}">${badge}${h.ownership}</div>
          <div style="font-weight:700;font-size:13px;color:#111E55;margin:2px 0">${h.name}</div>
          <div style="font-size:11px;color:#334155">${cap} · ICU free: ${h.icu_free}</div>
          ${h.etdc_min != null ? `<div style="font-size:11px;font-weight:700;margin-top:3px;color:${color}">ETDC: ${h.etdc_min} min (drive ${h.drive_min}m)</div>` : ""}
          <div style="font-size:9.5px;color:#64748B;margin-top:4px">${src}</div>
        </div>`
      );
      marker.on("click", () => onSelectHospital?.(h));
      marker.addTo(group);
      if (isWin || isBlind) boundsPts.push([h.lat, h.lon]);
    });

    // 3. Crash Pin
    if (crashLat != null && crashLon != null) {
      L.circleMarker([crashLat, crashLon], {
        radius: 16,
        color: "#D97706",
        fillColor: "#F59E0B",
        fillOpacity: 0.25,
        weight: 2,
      }).addTo(group);
      L.circleMarker([crashLat, crashLon], {
        radius: 8,
        color: "#111E55",
        fillColor: "#F59E0B",
        fillOpacity: 1,
        weight: 2.5,
      })
        .bindPopup(`<div style="font-family:'DM Sans',sans-serif"><strong>Crash Location</strong><br/><code>${crashLat.toFixed(4)}, ${crashLon.toFixed(4)}</code></div>`)
        .addTo(group);
      boundsPts.push([crashLat, crashLon]);
    }

    if (boundsPts.length >= 2) {
      map.fitBounds(L.latLngBounds(boundsPts), { padding: [36, 36], maxZoom: 13 });
    } else if (crashLat != null && crashLon != null) {
      map.setView([crashLat, crashLon], 12);
    } else {
      map.setView([centerLat, centerLon], 10);
    }
  }, [centerLat, centerLon, crashLat, crashLon, hospitals, winnerId, blindId, winnerRoute, blindRoute, onSelectHospital]);

  return (
    <div className="overflow-hidden border border-[#2448BF]">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#2448BF] bg-[#F6F5FF] px-3.5 py-2 text-[11px] font-medium text-[#111E55]">
        <span className="font-mono uppercase tracking-wider text-[#2448BF]">
          Live OpenStreetMap + OSRM Roads
        </span>
        <div className="flex flex-wrap items-center gap-3 text-[10.5px]">
          <span className="flex items-center gap-1"><span className="inline-block h-2.5 w-2.5 rounded-full bg-[#F59E0B] ring-1 ring-[#111E55]" /> Crash</span>
          <span className="flex items-center gap-1"><span className="inline-block h-2.5 w-2.5 rounded-full bg-[#047857]" /> CT-Ready Pick</span>
          <span className="flex items-center gap-1"><span className="inline-block h-2.5 w-2.5 rounded-full bg-[#DC2626]" /> Trap Risk</span>
          <span className="flex items-center gap-1"><span className="inline-block h-2 w-2 rounded-full bg-[#2448BF]" /> OSM CT Hosp</span>
        </div>
      </div>
      <div ref={containerRef} className={`${heightClass} w-full`} />
    </div>
  );
}
