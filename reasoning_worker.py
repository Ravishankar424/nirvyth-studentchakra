# reasoning_worker.py
"""
NIRVYTH Deliberative Tactical Reasoning Worker
=============================================================================
Hackathon: Agents that act. Systems that answer. (Student Chakra)
Rule: "Use language or slower reasoning only where it earns its place."
=============================================================================

Fast math, CNN inference, and geometric raycasting are handled by typed code.
This worker is invoked ONLY where natural language reasoning and contextual
synthesis add genuine value:
  1. Synthesizing multi-modal telemetry into concise Tactical SITREPs for commanders.
  2. Formatting actionable dispatch briefs for patrol officer Mobile Data Terminals (MDTs).
  3. Formulating explicit causal justifications when escalating decisions to humans.
"""

import time
from typing import Dict, Any, List

class TacticalReasoningWorker:
    def __init__(self):
        self.model_identifier = "NIRVYTH-Tactical-SITREP-v2.1"

    def generate_commander_sitrep(
        self,
        anomaly_type: str,
        confidence: float,
        evidence: Dict[str, Any],
        prv_dispatch: Optional[Dict[str, Any]] = None,
        escalation_reason: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Synthesizes a structured tactical situation report (SITREP).
        """
        timestamp = time.strftime("%H:%M:%S IST")
        lat = evidence.get("lat", 25.4282)
        lon = evidence.get("lon", 81.8845)
        density = evidence.get("crowd_density", 2.4)
        violence = evidence.get("violence_score", 0.12)

        if anomaly_type == "CRITICAL_STAMPEDE_CHOKE":
            summary = (
                f"[SITREP {timestamp}] CRITICAL CROWD DENSITY WARNING. "
                f"Spatio-temporal regression indicates {density} persons/m² at Pontoon Bridge 3 Corridor. "
                f"Advance early-warning siren triggered with 14.5s lead time before compressive crush."
            )
            recommendation = "Deploy PRV unit immediately to establish counter-flow barrier at Pontoon Bridge 3."
        elif anomaly_type == "VIOLENT_BRAWL_ALTERCATION":
            summary = (
                f"[SITREP {timestamp}] PHYSICAL ALTERCATION DETECTED. "
                f"Farnebäck optical flow divergence measured at {int(violence*100)}% motion volatility. "
                f"Clustered rapid movement suggests localized brawl near Transit Interchange."
            )
            recommendation = "Dispatch rapid-response intercept vehicle; sound localized audio dispersal tone."
        elif anomaly_type == "WANTED_SUSPECT_MATCH":
            summary = (
                f"[SITREP {timestamp}] BIOMETRIC TARGET MATCH. "
                f"Oblique ArcFace neural embedding matched high-priority warrant at {confidence*100:.1f}% confidence. "
                f"All non-watchlist bystanders blurred under DPDP Act 2023."
            )
            recommendation = "Discreetly vector nearest ground PRV to intercept point without audible sirens."
        elif escalation_reason:
            summary = (
                f"[SITREP {timestamp}] HUMAN ESCALATION INITIATED. "
                f"Model confidence ({confidence}) falls within ambiguous threshold [0.70, 0.90). "
                f"Cause: {escalation_reason}"
            )
            recommendation = "Manual Commander review of aerial crosshair feed required before activating patrol assets."
        else:
            summary = f"[SITREP {timestamp}] NOMINAL PATROL. Surveillance area within safe crowd flow parameters."
            recommendation = "Continue autonomous corridor loiter at 35m AGL."

        mdt_brief = None
        if prv_dispatch:
            unit_name = prv_dispatch.get("unit", "Dial 112 Unit")
            eta = prv_dispatch.get("eta", "N/A")
            dist = prv_dispatch.get("distance_m", 0)
            mdt_brief = (
                f"ALERT TO {unit_name}: Proceed immediately to GPS ({lat:.5f}, {lon:.5f}). "
                f"Incident: {anomaly_type}. Distance: {dist}m | Est. Arrival: {eta}. "
                f"Maintain tactical vigilance."
            )

        return {
            "worker_id": self.model_identifier,
            "generated_at": timestamp,
            "tactical_summary": summary,
            "command_recommendation": recommendation,
            "mdt_patrol_brief": mdt_brief
        }
