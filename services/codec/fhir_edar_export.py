"""NRCeS HL7 FHIR R4 (4.0.1) + MoRTH eDAR + NHA TMS 2.0 draft export builder.

Strictly non-diagnostic logistics & administrative handoff (outside CDSCO MDSW 2026).
DPDP Act 2023 s.7(f) minimization: helper commit_hash is EXCLUDED from clinical FHIR Bundle.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from .digipin_util import format_hyphenated


def build_interop_bundle(
    incident: dict[str, Any],
    hospital: dict[str, Any] | None,
    tms_treatment_id: str | None = None,
) -> dict[str, Any]:
    now_iso = datetime.now(timezone.utc).isoformat()
    inc_id = incident["incident_id"]
    tier = incident["severity_tier"]
    auth_window_hr = 48 if tier == "RED" else 24
    dp_fmt = format_hyphenated(incident["digipin"])
    flags = incident["triage_flags"]
    hosp_id = hospital["hospital_id"] if hospital else "UNASSIGNED"
    hosp_name = hospital["name"] if hospital else "Pending Hospital Selection"
    tms_id = tms_treatment_id or f"TMS2-{inc_id.replace('OD-', '')}"

    fhir_bundle = {
        "resourceType": "Bundle",
        "id": f"bundle-{inc_id}",
        "meta": {
            "profile": [
                "https://nrces.in/ndhm/fhir/r4/StructureDefinition/DocumentBundle"
            ],
            "tag": [
                {
                    "system": "https://rahat-setu.in/boundary",
                    "code": "logistics_only_non_diagnostic",
                },
                {
                    "system": "https://rahat-setu.in/data-origin",
                    "code": "SIMULATED_MVP_ADAPTER",
                },
            ],
        },
        "type": "document",
        "timestamp": now_iso,
        "identifier": {"system": "https://rahat-setu.in/incident", "value": inc_id},
        "entry": [
            {
                "resource": {
                    "resourceType": "Composition",
                    "status": "preliminary",
                    "type": {
                        "text": "Emergency Pre-Arrival Logistics Handoff (Non-Diagnostic)"
                    },
                    "title": f"RAHAT-SETU Handoff {inc_id}",
                    "date": now_iso,
                    "identifier": {"value": inc_id},
                    "subject": {"reference": f"Patient/temp-{inc_id}"},
                    "encounter": {"reference": f"Encounter/enc-{inc_id}"},
                    "section": [
                        {
                            "title": "Administrative Pre-Alert",
                            "text": {
                                "status": "generated",
                                "div": f"<div>Tier {tier} | Non-diagnostic flags {flags}</div>",
                            },
                        }
                    ],
                }
            },
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": f"temp-{inc_id}",
                    "identifier": [
                        {
                            "system": "https://rahat-setu.in/temp-uuid",
                            "value": f"TEMP-{inc_id}",
                        }
                    ],
                    "note": [
                        {
                            "text": "Zero gate biometrics — deferred ABHA linking post-stabilization (PM-RAHAT rollback compliant)."
                        }
                    ],
                }
            },
            {
                "resource": {
                    "resourceType": "Location",
                    "id": f"loc-{inc_id}",
                    "identifier": [
                        {"system": "https://indiapost.gov.in/digipin", "value": dp_fmt}
                    ],
                    "position": {
                        "latitude": incident["lat"],
                        "longitude": incident["lon"],
                    },
                }
            },
            {
                "resource": {
                    "resourceType": "Organization",
                    "id": f"org-{hosp_id}",
                    "identifier": [
                        {
                            "system": "https://facility.abdm.gov.in/hfr",
                            "value": f"SIM-HFR-{hosp_id}",
                        }
                    ],
                    "name": hosp_name,
                }
            },
            {
                "resource": {
                    "resourceType": "Encounter",
                    "id": f"enc-{inc_id}",
                    "status": "arrived"
                    if incident.get("reveal_state") == "REVEALED"
                    else "planned",
                    "class": {"code": "EMER", "display": "emergency"},
                    "period": {"start": incident["created_at"]},
                    "serviceProvider": {"reference": f"Organization/org-{hosp_id}"},
                }
            },
            {
                "resource": {
                    "resourceType": "Observation",
                    "id": f"obs-flags-{inc_id}",
                    "status": "preliminary",
                    "category": [{"text": "administrative-intake-note"}],
                    "code": {
                        "text": "Reported Crash & Logistics Flags (Non-Diagnostic)"
                    },
                    "valueString": f"MOI={flags.get('moi')}, Helmet={flags.get('helmet')}, BleedingReported={flags.get('bleeding')}, UnresponsiveReported={flags.get('unresponsive')}",
                }
            },
            {
                "resource": {
                    "resourceType": "Task",
                    "id": f"task-edar-{inc_id}",
                    "status": "completed"
                    if incident.get("edar_status") == "AUTHENTICATED"
                    else "requested",
                    "description": f"PM-RAHAT police eDAR authentication within {auth_window_hr}h statutory window",
                    "restriction": {"period": {"end": incident.get("sla_due_at")}},
                }
            },
        ],
    }

    edar_draft = {
        "Accident_ID": inc_id,
        "schema_mode": "MOCK_EDAR_ADAPTER",
        "GPS_Lat": incident["lat"],
        "GPS_Lon": incident["lon"],
        "DIGIPIN": dp_fmt,
        "Reported_Timestamp": incident["created_at"],
        "Hospital_ID": hosp_id,
        "Police_Station": incident.get("ps_code", "LAHN"),
        "MOI_Code": flags.get("moi"),
        "Helmet_Flag": flags.get("helmet"),
        "RahVeer_Commit_Ref": incident["commit_hash"],  # zero bystander PII
        "Auth_Window_Hours": auth_window_hr,
        "SLA_Due_At": incident.get("sla_due_at"),
        "Auth_Status": incident.get("edar_status", "PENDING"),
    }

    tms2_draft = {
        "Treatment_ID": tms_id,
        "schema_mode": "MOCK_TMS2_ADAPTER",
        "Scheme": "PM-RAHAT (MV Act s.162 — Rs 1,50,000 / 7 days)",
        "GJAY_Hospital_Code": hosp_id,
        "Temp_Beneficiary_UUID": f"TEMP-{inc_id}",
        "Gate_Biometrics_Required": False,
        "Life_Threatening_Tier": tier == "RED",
        "Stabilization_Window_Hours": auth_window_hr,
        "PreAuth_Cap_INR": 150000,
        "Linked_eDAR_ID": inc_id,
        "Days_2_to_7_Unlocked": incident.get("edar_status") == "AUTHENTICATED",
    }

    return {
        "incident_id": inc_id,
        "mdsw_boundary": "logistics_only_non_diagnostic",
        "fhir_r4_bundle": fhir_bundle,
        "edar_draft": edar_draft,
        "tms2_draft": tms2_draft,
    }
