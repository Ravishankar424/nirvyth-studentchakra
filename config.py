# config.py
# ==============================================================================
# PROJECT NIRVYTH (निर्वीथ) - ACCOUNTABLE MULTI-MODAL DECISION SYSTEM
# ------------------------------------------------------------------------------
# Hackathon: Agents that act. Systems that answer.
# Organized by: Student Chakra (connect@studentchakra.com)
# Track: Track 03 (Public Life & Access) & Track 05 (Agent Infrastructure)
# Team Name: NIRVYTH
# Creator / Team Lead: Ravishankar Kushwaha (rs6816635@gmail.com)
# ==============================================================================

import os

HACKATHON_METADATA = {
    "project_name": "NIRVYTH (Fearless Sentinel)",
    "project_tagline": "A Dependable, Typed Decision System for Emergency Public Safety Triage & Accountable Ground Action",
    "event_name": "Agents that act. Systems that answer.",
    "organizer": "Student Chakra",
    "tracks": [
        "Track 03: Public life & access (A complaint that follows itself up)",
        "Track 05: Agent infrastructure (Test side effects, not strings | An agent that can be audited)"
    ],
    "team_name": "NIRVYTH",
    "team_creator": "Ravishankar Kushwaha (rs6816635@gmail.com)",
    "system_philosophy": "Action is easy. Accountability is the build.",
    "core_principles": [
        "1. Evidence Provenance & State Ingestion",
        "2. Typed Decision Graph (no stringly-typed prompt chains)",
        "3. Structured Judgment with explicit confidence values",
        "4. Deliberative Reasoning Workers (language only where it earns its place)",
        "5. Permission Verification & Bounded Side-Effect Registration",
        "6. Human Escalation Gates & 60-Second Action Reversibility (Rollback)"
    ],
    "target_workflow": "Messy UAV aerial video & 10Hz MAVLink telemetry -> Typed Decision Graph -> Bounded Dial 112 PRV Dispatch -> Cryptographic BSA 2023 Audit Ledger",
    "demo_url": "http://127.0.0.1:8080"
}

# --- SERVER SETTINGS ---
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8080

# --- DRONE TELEMETRY CONFIGURATION ---
DRONE_CONFIG = {
    "drone_id": "UAV-GARUDA-01",
    "platform": "DJI Matrice 300 RTK / PX4 Enterprise",
    "base_latitude": 25.4282,
    "base_longitude": 81.8845,
    "patrol_altitude_m": 35.0,
    "cruising_speed_kmh": 24.0,
    "sensor_modes": ["4K_OPTICAL_RGB", "FLIR_RADIOMETRIC_THERMAL"],
    "gimbal_pitch_default": -45.0,
    "telemetry_rate_hz": 10,
    "failsafe_battery_threshold": 20.0
}

# --- DECISION CONFIDENCE GATING THRESHOLDS ---
DECISION_THRESHOLDS = {
    "autonomous_action_floor": 0.90,     # >= 0.90: Auto-dispatch authorized
    "human_escalation_band": [0.70, 0.90],# [0.70, 0.90): Halts auto-dispatch, alerts commander
    "noise_rejection_ceiling": 0.70,    # < 0.70: Suppressed to prevent false alarms
    "stampede_density_critical": 4.5,   # persons / sq. meter (Early-warning siren trigger)
    "stampede_density_warning": 3.0,    # persons / sq. meter
    "reversibility_window_sec": 60.0    # 60s rollback window for commander to recall PRV
}

# --- CROWD KINETICS & LAW-AND-ORDER THRESHOLDS ---
ANALYTICS_THRESHOLDS = {
    "crowd_density_warning": 3.0,      # persons / sq. meter (Amber Alert)
    "crowd_density_critical": 4.5,     # persons / sq. meter (Stampede Risk Siren)
    "violence_motion_threshold": 0.78, # Spatio-temporal motion divergence for scuffles
    "perimeter_breach_dwell_sec": 5.0, # Seconds inside restricted cordon before tripwire alarm
    "lead_time_seconds": 14.5,         # Early warning lead time before stampede crush
    "triage_latency_budget_ms": 800    # Maximum allowable latency from video frame to PRV dispatch
}

# --- BIOMETRIC & PRIVACY THRESHOLDS ---
FACE_RECOGNITION = {
    "match_threshold": 0.85,
    "critical_threshold": 0.90,
    "embedding_dim": 512,
    "dpdp_privacy_masking": True
}

# --- TACTICAL RESPONSE UNITS (UP POLICE DIAL 112 PRVs) ---
PATROL_UNITS = [
    {
        "unit_id": "UP112-PRV-4102",
        "callsign": "Garuda 1 (Sangam Ghat Quick Reaction PRV)",
        "lat": 25.4295,
        "lon": 81.8820,
        "status": "PATROLLING",
        "officer": "Insp. R. Verma",
        "contact": "+91-9876543210"
    },
    {
        "unit_id": "UP112-PRV-4115",
        "callsign": "Cheetah 4 (Pontoon Bridge 3 Interceptor PRV)",
        "lat": 25.4260,
        "lon": 81.8860,
        "status": "STANDBY",
        "officer": "SI K. Sengar",
        "contact": "+91-9876543211"
    },
    {
        "unit_id": "UP112-PRV-4130",
        "callsign": "Vajra 9 (Transit Hub / Akshayvat Standby PRV)",
        "lat": 25.4310,
        "lon": 81.8890,
        "status": "STATIONARY",
        "officer": "Insp. M. Joshi",
        "contact": "+91-9876543212"
    }
]
