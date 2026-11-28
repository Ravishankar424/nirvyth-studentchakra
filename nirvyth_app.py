# nirvyth_app.py
"""
NIRVYTH (निर्वीथ) - Accountable Multi-Modal Decision System & Emergency Triage HUD
=============================================================================
Hackathon: Agents that act. Systems that answer. (Student Chakra)
"Action is easy. Accountability is the build."
Track: Track 03 (Public life & access) & Track 05 (Agent infrastructure)
Team: NIRVYTH | Creator: Ravishankar Kushwaha (rs6816635@gmail.com)
=============================================================================
"""

import os
import json
import time
import math
import http.server
import socketserver
import urllib.parse
from config import SERVER_HOST, SERVER_PORT, HACKATHON_METADATA, DECISION_THRESHOLDS
from drone_engine import DroneEngine
from face_recognition_engine import FaceRecognitionEngine
from surveillance_analytics import SurveillanceAnalyticsEngine
from geospatial_engine import GeospatialEngine
from decision_graph import DecisionGraphEngine
from audit_harness import AuditHarness
from reasoning_worker import TacticalReasoningWorker

drone = DroneEngine()
face_engine = FaceRecognitionEngine()
analytics = SurveillanceAnalyticsEngine()
geospatial = GeospatialEngine()
decision_graph = DecisionGraphEngine()
audit_harness = AuditHarness()
reasoning_worker = TacticalReasoningWorker()

# Initialize genesis audit block
audit_harness.record_entry(
    event_type="SYSTEM_INITIALIZATION",
    actor="NIRVYTH_CORE_HARNESS",
    confidence=1.0,
    evidence_hash="GENESIS_HASH",
    side_effects=["INITIALIZE_DECISION_GRAPH", "BIND_DIAL_112_PORT"],
    metadata={"event": HACKATHON_METADATA["event_name"], "team": HACKATHON_METADATA["team_name"]}
)

last_manual_override = None

class NIRVYTHAccountableHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress request spam in console

    def do_GET(self):
        global last_manual_override
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_DASHBOARD.encode("utf-8"))

        elif path == "/api/metadata":
            self._send_json(HACKATHON_METADATA)

        elif path == "/api/state":
            t = drone.update_telemetry()
            a = analytics.analyze_frame_dynamics()
            f = face_engine.scan_frame()
            ray = drone.raycast_ground_coordinate(0.5, 0.5)
            nearest_prv = geospatial.find_nearest_patrol_unit(ray["lat"], ray["lon"])

            # Execute typed decision pipeline
            triage_eval = decision_graph.evaluate_triage_cycle(
                telemetry=t,
                analytics=a,
                faces=f,
                raycast=ray,
                nearest_prv=nearest_prv,
                manual_override=last_manual_override
            )
            # Reset one-shot override
            last_manual_override = None

            # Generate natural language SITREP only where language earns its place
            sitrep = reasoning_worker.generate_commander_sitrep(
                anomaly_type=triage_eval["current_anomaly"],
                confidence=triage_eval["confidence"],
                evidence={"lat": ray["lat"], "lon": ray["lon"], "crowd_density": a["crowd_density"], "violence_score": a["violence_score"]},
                prv_dispatch=triage_eval.get("dispatch_record"),
                escalation_reason="Crowd surge in choke corridor exceeds autonomous threshold" if triage_eval["escalation_required"] else None
            )

            # Record side effects into audit ledger
            if triage_eval["side_effects"]:
                audit_harness.record_entry(
                    event_type="DISPATCH_ACTION_COMMITTED",
                    actor="DECISION_GRAPH_STAGE_6",
                    confidence=triage_eval["confidence"],
                    evidence_hash=triage_eval["decision_chain"][-1]["input_state_hash"],
                    side_effects=triage_eval["side_effects"],
                    metadata=triage_eval.get("dispatch_record")
                )

            response_data = {
                "telemetry": t,
                "analytics": a,
                "faces": f,
                "raycast": ray,
                "nearest_pcr": nearest_prv,
                "tactical_zones": geospatial.get_tactical_zones(),
                "patrol_units": geospatial.patrol_units,
                "decision_pipeline": triage_eval,
                "sitrep": sitrep,
                "recent_audit_blocks": audit_harness.get_recent_entries(limit=10)
            }
            self._send_json(response_data)

        elif path == "/api/override":
            action = query.get("action", ["APPROVE"])[0]
            if action == "APPROVE":
                last_manual_override = "COMMANDER_APPROVE"
                audit_harness.record_entry(
                    event_type="HUMAN_OVERRIDE_APPROVED",
                    actor="COMMANDER_TOKEN_ID_9910",
                    confidence=1.0,
                    evidence_hash="MANUAL_AUTHORIZATION",
                    side_effects=["OVERRIDE_AMBIGUITY_GATE"]
                )
                self._send_json({"status": "SUCCESS", "override": "APPROVED"})
            else:
                last_manual_override = "COMMANDER_REJECT"
                audit_harness.record_entry(
                    event_type="HUMAN_OVERRIDE_REJECTED",
                    actor="COMMANDER_TOKEN_ID_9910",
                    confidence=1.0,
                    evidence_hash="MANUAL_ABORT",
                    side_effects=["ABORT_DISPATCH_PROPOSAL"]
                )
                self._send_json({"status": "SUCCESS", "override": "REJECTED"})

        elif path == "/api/rollback":
            disp_id = query.get("dispatch_id", ["DISP-AUTO"])[0]
            # Grab latest dispatch ID if available
            if decision_graph.active_dispatches and disp_id == "DISP-AUTO":
                disp_id = list(decision_graph.active_dispatches.keys())[-1]

            res = decision_graph.execute_rollback(disp_id, operator_id="COMMANDER_RAVISHANKAR")
            if res["status"] == "SUCCESS":
                audit_harness.record_entry(
                    event_type="ACTION_REVERSAL_ROLLBACK",
                    actor="COMMANDER_RAVISHANKAR",
                    confidence=1.0,
                    evidence_hash="ROLLBACK_COMMAND",
                    side_effects=[f"ROLLBACK_RECALL_DISPATCH_{disp_id}"]
                )
            self._send_json(res)

        elif path == "/api/verify_ledger":
            verify_res = audit_harness.verify_chain_integrity()
            self._send_json(verify_res)

        elif path == "/api/toggle_sensor":
            mode = drone.toggle_sensor()
            self._send_json({"status": "SUCCESS", "sensor_mode": mode})

        elif path == "/api/toggle_dpdp":
            status = face_engine.toggle_dpdp_masking()
            self._send_json({"status": "SUCCESS", "dpdp_masking": status})

        elif path == "/api/simulate":
            scenario = query.get("scenario", ["RESET_NORMAL"])[0]
            a = analytics.analyze_frame_dynamics(scenario_trigger=scenario)
            self._send_json({"status": "SUCCESS", "scenario": scenario, "analytics": a})

        else:
            self.send_response(404)
            self.end_headers()

    def _send_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))


HTML_DASHBOARD = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NIRVYTH - Accountable Decision System & Emergency Triage Harness</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>
    :root {
      --bg-dark: #070d1e;
      --bg-card: #0f1c3f;
      --bg-card-hover: #16295c;
      --border: #1e3a75;
      --accent-cyan: #00e5ff;
      --accent-green: #00e676;
      --accent-amber: #ffab00;
      --accent-red: #ff1744;
      --accent-purple: #b388ff;
      --text-white: #ffffff;
      --text-muted: #90a4ae;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif; }
    body { background-color: var(--bg-dark); color: var(--text-white); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }

    /* Top Bar */
    header {
      background: linear-gradient(90deg, #0a142e 0%, #102352 100%);
      border-bottom: 2px solid var(--border);
      padding: 10px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-shrink: 0;
    }
    .brand { display: flex; align-items: center; gap: 14px; }
    .badge-icon {
      background: radial-gradient(circle, #00e5ff 0%, #0077b6 100%);
      width: 38px; height: 38px; border-radius: 8px;
      display: flex; align-items: center; justify-content: center;
      font-weight: 900; font-size: 20px; color: #000; box-shadow: 0 0 12px rgba(0,229,255,0.4);
    }
    .brand h1 { font-size: 18px; font-weight: 800; letter-spacing: 0.8px; color: #fff; }
    .brand h1 span { color: var(--accent-cyan); }
    .brand p { font-size: 11px; color: var(--text-muted); margin-top: 1px; }

    .header-pills { display: flex; gap: 8px; }
    .pill {
      background: rgba(16,35,82,0.8);
      border: 1px solid var(--border);
      padding: 5px 10px;
      border-radius: 20px;
      font-size: 10.5px;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .dot { width: 7px; height: 7px; border-radius: 50%; }
    .dot-green { background: var(--accent-green); box-shadow: 0 0 8px var(--accent-green); }
    .dot-cyan { background: var(--accent-cyan); box-shadow: 0 0 8px var(--accent-cyan); }
    .dot-amber { background: var(--accent-amber); box-shadow: 0 0 8px var(--accent-amber); }
    .dot-purple { background: var(--accent-purple); box-shadow: 0 0 8px var(--accent-purple); }

    /* Main Grid */
    .dashboard-grid {
      display: grid;
      grid-template-columns: 440px 1fr 420px;
      gap: 12px;
      padding: 12px;
      flex: 1;
      overflow: hidden;
    }

    .panel {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 10px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      box-shadow: 0 4px 18px rgba(0,0,0,0.4);
    }
    .panel-header {
      padding: 10px 14px;
      background: rgba(0,0,0,0.25);
      border-bottom: 1px solid var(--border);
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--accent-cyan);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    /* Video Feed Simulation */
    .feed-container {
      position: relative;
      width: 100%;
      height: 240px;
      background: #000;
      overflow: hidden;
    }
    #droneCanvas { width: 100%; height: 100%; display: block; }
    .hud-overlay {
      position: absolute;
      top: 6px; left: 8px; right: 8px;
      display: flex; justify-content: space-between;
      font-family: monospace; font-size: 10px; color: var(--accent-cyan);
      pointer-events: none; text-shadow: 0 0 4px #000;
    }
    .hud-bottom {
      position: absolute;
      bottom: 6px; left: 8px; right: 8px;
      display: flex; justify-content: space-between;
      font-family: monospace; font-size: 10px; color: var(--accent-green);
      pointer-events: none; text-shadow: 0 0 4px #000;
    }

    /* Controls Bar */
    .control-row {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 6px;
      padding: 8px 10px;
      background: rgba(0,0,0,0.15);
      border-bottom: 1px solid var(--border);
    }
    .btn {
      background: rgba(0,229,255,0.1);
      border: 1px solid var(--accent-cyan);
      color: var(--accent-cyan);
      padding: 6px 8px;
      border-radius: 6px;
      font-size: 10.5px;
      font-weight: 600;
      cursor: pointer;
      transition: all 0.2s ease;
      text-align: center;
    }
    .btn:hover { background: rgba(0,229,255,0.25); }
    .btn-red { border-color: var(--accent-red); color: var(--accent-red); background: rgba(255,23,68,0.1); }
    .btn-red:hover { background: rgba(255,23,68,0.25); }
    .btn-amber { border-color: var(--accent-amber); color: var(--accent-amber); background: rgba(255,171,0,0.1); }
    .btn-amber:hover { background: rgba(255,171,0,0.25); }
    .btn-green { border-color: var(--accent-green); color: var(--accent-green); background: rgba(0,230,118,0.1); }
    .btn-green:hover { background: rgba(0,230,118,0.25); }

    /* Facial Recognition List */
    .face-alerts {
      flex: 1;
      padding: 8px 10px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 6px;
      background: rgba(7,13,30,0.5);
    }
    .suspect-card {
      background: rgba(255,23,68,0.08);
      border: 1px solid rgba(255,23,68,0.4);
      border-left: 3px solid var(--accent-red);
      border-radius: 6px;
      padding: 6px 10px;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .suspect-header { display: flex; justify-content: space-between; font-weight: 700; font-size: 11px; }
    .suspect-desc { font-size: 10px; color: var(--text-muted); }
    .suspect-meta { font-size: 9.5px; font-family: monospace; color: var(--accent-cyan); display: flex; justify-content: space-between; }

    /* Map Panel */
    #map { width: 100%; height: 260px; min-height: 220px; }
    
    /* Decision Graph Inspector */
    .decision-inspector {
      flex: 1;
      background: #081126;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .decision-pipeline-steps {
      display: flex;
      padding: 8px 10px;
      gap: 6px;
      overflow-x: auto;
      background: rgba(0,0,0,0.2);
      border-bottom: 1px solid var(--border);
    }
    .step-badge {
      font-size: 9.5px;
      font-family: monospace;
      padding: 4px 8px;
      border-radius: 4px;
      background: #14244d;
      color: #90a4ae;
      white-space: nowrap;
      border: 1px solid #1e3a75;
    }
    .step-badge.active { background: rgba(0,229,255,0.15); color: var(--accent-cyan); border-color: var(--accent-cyan); }
    .step-badge.alert { background: rgba(255,23,68,0.15); color: var(--accent-red); border-color: var(--accent-red); }
    .step-badge.amber { background: rgba(255,171,0,0.15); color: var(--accent-amber); border-color: var(--accent-amber); }

    .decision-log-box {
      flex: 1;
      padding: 8px 12px;
      overflow-y: auto;
      font-size: 10.5px;
      font-family: monospace;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .dec-card {
      background: rgba(15,28,63,0.7);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent-cyan);
      padding: 6px 10px;
      border-radius: 4px;
    }
    .dec-card.warn { border-left-color: var(--accent-amber); }
    .dec-card.crit { border-left-color: var(--accent-red); }

    /* Escalation Banner */
    .escalation-banner {
      background: rgba(255,171,0,0.15);
      border: 1px solid var(--accent-amber);
      padding: 10px 14px;
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    /* Rollback Banner */
    .rollback-card {
      background: rgba(16,35,82,0.95);
      border-top: 1px solid var(--border);
      padding: 8px 14px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    /* Right Panel */
    .right-container {
      display: flex;
      flex-direction: column;
      height: 100%;
      overflow-y: auto;
      padding: 10px;
      gap: 10px;
    }
    .box-title { font-size: 10.5px; color: var(--text-muted); text-transform: uppercase; font-weight: 700; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center; }
    
    .sitrep-box {
      background: rgba(0,0,0,0.3);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 12px;
      font-size: 11px;
      line-height: 1.45;
    }
    .sitrep-rec {
      margin-top: 6px;
      padding: 6px 8px;
      background: rgba(0,229,255,0.08);
      border-left: 2px solid var(--accent-cyan);
      font-size: 10.5px;
      color: #e0f7fa;
    }

    .audit-chain-box {
      flex: 1;
      background: #050a16;
      border: 1px solid #142245;
      border-radius: 8px;
      padding: 8px 10px;
      font-family: monospace;
      font-size: 9.5px;
      display: flex;
      flex-direction: column;
      gap: 5px;
      max-height: 230px;
      overflow-y: auto;
    }
    .chain-block {
      padding: 5px 8px;
      background: rgba(16,35,82,0.5);
      border-left: 2px solid var(--accent-green);
      border-radius: 3px;
    }

    /* Footer */
    footer {
      background: #081126;
      border-top: 1px solid var(--border);
      padding: 6px 20px;
      font-size: 10.5px;
      color: var(--text-muted);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-shrink: 0;
    }
  </style>
</head>
<body>

  <!-- Top Header -->
  <header>
    <div class="brand">
      <div class="badge-icon">N</div>
      <div>
        <h1>NIRVYTH <span>// ACCOUNTABLE DECISION HARNESS</span></h1>
        <p>Agents that act. Systems that answer. | Student Chakra Hackathon | Team NIRVYTH: Ravishankar Kushwaha</p>
      </div>
    </div>
    <div class="header-pills">
      <div class="pill"><div class="dot dot-purple"></div> PIPELINE: <span id="hdrPipeline">BOUNDED TYPED GRAPH</span></div>
      <div class="pill"><div class="dot dot-cyan"></div> GATE: <span id="hdrGate">CONFIDENCE ≥ 0.90</span></div>
      <div class="pill"><div class="dot dot-green"></div> LEDGER: <span id="hdrLedger">BSA 2023 VERIFIED</span></div>
      <div class="pill"><div class="dot dot-green"></div> PRIVACY: <span id="hdrDpdp" style="color:var(--accent-green);">DPDP BLUR ACTIVE</span></div>
    </div>
  </header>

  <!-- Dashboard Grid -->
  <div class="dashboard-grid">
    
    <!-- LEFT PANEL: Aerial Feed & Scenario Triggers -->
    <div class="panel">
      <div class="panel-header">
        <span>Aerial Telemetry & Messy Input Stream</span>
        <span style="font-family:monospace; color:var(--accent-green);">10Hz MAVLINK</span>
      </div>
      
      <div class="feed-container">
        <canvas id="droneCanvas" width="440" height="240"></canvas>
        <div class="hud-overlay">
          <span>ALT: <b id="hudAlt">35.0m</b></span>
          <span>SPD: <b id="hudSpd">24.0 km/h</b></span>
          <span>BAT: <b id="hudBat">94%</b></span>
        </div>
        <div class="hud-bottom">
          <span>PITCH: <b id="hudPitch">-45.0°</b></span>
          <span>RTK GPS: <b id="hudCoords">25.4282°N, 81.8845°E</b></span>
        </div>
      </div>

      <!-- Testing Triggers -->
      <div class="control-row">
        <button class="btn btn-amber" onclick="triggerScenario('VIOLENCE_FIGHT')">Simulate Ambiguous Scuffle (Conf 0.76 -> Escalate)</button>
        <button class="btn btn-red" onclick="triggerScenario('CROWD_SURGE')">Simulate Critical Choke (Conf 0.94 -> Act)</button>
        <button class="btn" onclick="triggerScenario('RESET_NORMAL')">Reset Nominal Patrol</button>
        <button class="btn" onclick="toggleDPDP()">Toggle DPDP Masking</button>
      </div>

      <!-- Biometric Matching -->
      <div class="panel-header" style="border-top:1px solid var(--border);">
        <span>Oblique ArcFace Biometric Grounding</span>
        <span id="faceMatchCount" style="color:var(--accent-red); font-weight:800;">1 TARGET CONFIRMED</span>
      </div>
      <div class="face-alerts" id="faceAlertsContainer"></div>
    </div>

    <!-- CENTER PANEL: Tactical GIS & Decision Pipeline Inspector -->
    <div class="panel">
      <div class="panel-header">
        <span>Tactical GIS Grid & Nearest Dial 112 Intercept</span>
        <span style="font-size:10px; color:var(--text-muted);">Maha Kumbh Prayagraj</span>
      </div>
      
      <div id="map"></div>

      <!-- Human Escalation Gate Banner (Visible when confidence in [0.70, 0.90)) -->
      <div class="escalation-banner" id="escalationBanner">
        <div>
          <div style="font-weight:700; color:var(--accent-amber); font-size:11.5px;">⚠️ HUMAN ESCALATION GATE: COMMANDER APPROVAL REQUIRED</div>
          <div style="font-size:10px; color:#cfd8dc;" id="escalationDetail">Model confidence falls within ambiguous band [0.70, 0.90). Automated dispatch paused.</div>
        </div>
        <div style="display:flex; gap:6px;">
          <button class="btn btn-green" style="padding:6px 12px;" onclick="sendOverride('APPROVE')">APPROVE DISPATCH</button>
          <button class="btn btn-red" style="padding:6px 12px;" onclick="sendOverride('REJECT')">REJECT & STAND DOWN</button>
        </div>
      </div>

      <!-- Decision Graph Inspector -->
      <div class="decision-inspector">
        <div class="decision-pipeline-steps">
          <div class="step-badge active">01 EVIDENCE INTAKE</div>
          <div class="step-badge active">02 STRUCTURED JUDGMENT</div>
          <div class="step-badge active" id="step3Badge">03 CONFIDENCE GATE</div>
          <div class="step-badge" id="step4Badge">04 REASONING SITREP</div>
          <div class="step-badge" id="step5Badge">05 PERMISSION & ACTION</div>
          <div class="step-badge" id="step6Badge">06 REVERSIBILITY</div>
        </div>
        <div class="decision-log-box" id="decisionChainContainer">
          <div class="dec-card">Evaluating atomic typed decision sequence...</div>
        </div>
      </div>

      <!-- Rollback / Reversibility Card -->
      <div class="rollback-card" id="rollbackBar">
        <div>
          <div style="font-size:10px; color:var(--text-muted); font-weight:600;">ACTIVE ACTION SIDE EFFECT</div>
          <div style="font-size:12px; font-weight:700; color:#fff;" id="activeActionText">No dispatch active. Monitoring nominal flow.</div>
        </div>
        <button class="btn btn-red" id="btnRollback" style="display:none; padding:8px 14px;" onclick="executeRollback()">
          REVERT DISPATCH (RECALL PRV)
        </button>
      </div>
    </div>

    <!-- RIGHT PANEL: Deliberative Reasoning SITREP & Cryptographic Audit -->
    <div class="panel">
      <div class="panel-header">
        <span>Reasoning Worker & Audit Harness</span>
        <button class="btn" style="padding:3px 8px; font-size:9.5px;" onclick="verifyLedger()">Verify Chain</button>
      </div>
      
      <div class="right-container">
        <!-- Reasoning Worker Output (Language where it earns its place) -->
        <div>
          <div class="box-title">
            <span>Deliberative Tactical SITREP (LLM Worker)</span>
            <span style="color:var(--accent-cyan); font-family:monospace; font-size:9.5px;" id="sitrepWorkerId">v2.1</span>
          </div>
          <div class="sitrep-box" id="sitrepBox">
            <div id="sitrepSummary">Awaiting telemetry cycle synthesis...</div>
            <div class="sitrep-rec" id="sitrepRec">Recommendation: Maintain standard surveillance pattern.</div>
          </div>
        </div>

        <!-- Officer MDT Brief -->
        <div>
          <div class="box-title"><span>Patrol Officer MDT Action Brief</span></div>
          <div class="sitrep-box" style="font-family:monospace; font-size:10px; color:#b2ebf2;" id="mdtBriefBox">
            NO ACTIVE DISPATCH ROUTED TO PATROL VEHICLE
          </div>
        </div>

        <!-- Cryptographic Audit Ledger -->
        <div style="flex:1; display:flex; flex-direction:column;">
          <div class="box-title">
            <span>Append-Only Evidence Ledger (BSA 2023 Sec 63)</span>
            <span style="font-size:9px; color:var(--accent-green);" id="ledgerStatus">CHAIN INTACT</span>
          </div>
          <div class="audit-chain-box" id="auditChainContainer"></div>
        </div>
      </div>
    </div>

  </div>

  <!-- Footer -->
  <footer>
    <div>Student Chakra Hackathon: <b>Agents that act. Systems that answer.</b> | Team NIRVYTH: Ravishankar Kushwaha</div>
    <div>"Action is easy. Accountability is the build." | Track 03 (Public Life) & Track 05 (Agent Infrastructure)</div>
  </footer>

  <script>
    // Initialize Map centered on Maha Kumbh Prayagraj
    const map = L.map('map', { zoomControl: true }).setView([25.4282, 81.8845], 15);
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', { maxZoom: 19 }).addTo(map);

    let droneMarker = null;
    let dronePath = [];
    let polyline = L.polyline([], { color: '#00e5ff', weight: 2.5, opacity: 0.8, dashArray: '4, 8' }).addTo(map);
    let pcrMarkers = {};
    let incidentMarker = null;
    let dispatchLine = null;

    // Tactical Geofences
    const zones = [
      { name: "Red Zone: Sangam Ghat High-Density Corridor", coords: [[25.4265, 81.8820],[25.4295, 81.8820],[25.4295, 81.8865],[25.4265, 81.8865]], color: '#ff1744' },
      { name: "Amber Zone: Pontoon Bridge 3 Choke Point", coords: [[25.4300, 81.8800],[25.4325, 81.8800],[25.4325, 81.8840],[25.4300, 81.8840]], color: '#ffab00' },
      { name: "Green Zone: Safe Assembly & UP 112 Medical Command", coords: [[25.4245, 81.8870],[25.4270, 81.8870],[25.4270, 81.8910],[25.4245, 81.8910]], color: '#00e676' }
    ];
    zones.forEach(z => {
      L.polygon(z.coords, { color: z.color, fillColor: z.color, fillOpacity: 0.16, weight: 1.5 })
       .bindPopup(`<b>${z.name}</b>`).addTo(map);
    });

    const canvas = document.getElementById('droneCanvas');
    const ctx = canvas.getContext('2d');
    let simulatedThermal = false;
    let simulatedDPDP = true;

    function renderFeed(telemetry, faces) {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.fillStyle = simulatedThermal ? "#1a0033" : "#1e293b";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Grid
      ctx.strokeStyle = "#334155";
      ctx.lineWidth = 1;
      for (let x = 0; x < canvas.width; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke(); }
      for (let y = 0; y < canvas.height; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke(); }

      // Crosshair
      const cx = canvas.width / 2, cy = canvas.height / 2;
      ctx.strokeStyle = "#00e5ff"; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(cx, cy, 22, 0, Math.PI * 2);
      ctx.moveTo(cx - 30, cy); ctx.lineTo(cx + 30, cy);
      ctx.moveTo(cx, cy - 30); ctx.lineTo(cx, cy + 30);
      ctx.stroke();

      // Render Targets
      faces.forEach(f => {
        const [bx, by, bw, bh] = f.box;
        if (f.is_alert) {
          ctx.strokeStyle = "#ff1744"; ctx.lineWidth = 2; ctx.strokeRect(bx, by, bw, bh);
          ctx.fillStyle = "rgba(255,23,68,0.85)"; ctx.fillRect(bx, by - 18, 160, 16);
          ctx.fillStyle = "#fff"; ctx.font = "bold 9px Segoe UI";
          ctx.fillText(`TARGET: ${f.match.name} (${Math.round(f.confidence*100)}%)`, bx + 3, by - 6);
        } else {
          ctx.strokeStyle = "#00e5ff"; ctx.lineWidth = 1; ctx.strokeRect(bx, by, bw, bh);
          if (simulatedDPDP) {
            ctx.fillStyle = "rgba(0, 229, 255, 0.4)"; ctx.fillRect(bx+4, by+4, bw-8, bh-8);
            ctx.fillStyle = "#fff"; ctx.font = "8px monospace"; ctx.fillText("[DPDP MASK]", bx+2, by-3);
          }
        }
      });
    }

    async function fetchState() {
      try {
        const res = await fetch('/api/state');
        const data = await res.json();

        // HUD
        document.getElementById('hudAlt').innerText = data.telemetry.altitude_m + 'm';
        document.getElementById('hudSpd').innerText = data.telemetry.ground_speed_kmh + ' km/h';
        document.getElementById('hudBat').innerText = data.telemetry.battery_percent + '%';
        document.getElementById('hudCoords').innerText = `${data.telemetry.latitude}°N, ${data.telemetry.longitude}°E`;

        renderFeed(data.telemetry, data.faces);

        // Map updates
        const dPos = [data.telemetry.latitude, data.telemetry.longitude];
        if (!droneMarker) {
          droneMarker = L.marker(dPos).addTo(map).bindPopup("<b>UAV-GARUDA-01</b><br>10Hz MAVLink Telemetry");
        } else { droneMarker.setLatLng(dPos); }
        dronePath.push(dPos); if (dronePath.length > 25) dronePath.shift();
        polyline.setLatLngs(dronePath);

        data.patrol_units.forEach(u => {
          if (!pcrMarkers[u.unit_id]) {
            pcrMarkers[u.unit_id] = L.circleMarker([u.lat, u.lon], { color: '#00e676', radius: 6, fillOpacity: 0.9 })
              .addTo(map).bindPopup(`<b>${u.callsign}</b><br>${u.officer}`);
          }
        });

        // Decision Graph Inspector
        const pipe = data.decision_pipeline;
        const escBanner = document.getElementById('escalationBanner');
        if (pipe.escalation_required) {
          escBanner.style.display = 'flex';
          document.getElementById('step3Badge').className = 'step-badge amber';
        } else {
          escBanner.style.display = 'none';
          document.getElementById('step3Badge').className = 'step-badge active';
        }

        const decContainer = document.getElementById('decisionChainContainer');
        decContainer.innerHTML = pipe.decision_chain.map(d => `
          <div class="dec-card ${d.step.includes('HUMAN') ? 'warn' : ''} ${d.step.includes('ACTION') ? 'crit' : ''}">
            <div style="display:flex; justify-content:space-between; color:var(--accent-cyan); font-weight:700;">
              <span>${d.step} [${d.decision_id}]</span>
              <span>CONF: ${(d.confidence*100).toFixed(1)}%</span>
            </div>
            <div style="margin-top:2px; color:#cfd8dc;">${d.reasoning_summary}</div>
            <div style="font-size:9px; color:var(--text-muted); margin-top:2px;">IN: #${d.input_state_hash} ➔ OUT: #${d.output_state_hash}</div>
          </div>
        `).join('');

        // Rollback Bar
        const btnRollback = document.getElementById('btnRollback');
        const actText = document.getElementById('activeActionText');
        if (pipe.dispatch_record) {
          actText.innerText = `DISPATCHED: ${pipe.dispatch_record.unit} (ETA: ${pipe.dispatch_record.eta}) | Side effect committed.`;
          btnRollback.style.display = 'block';
        } else {
          actText.innerText = "No autonomous dispatch active. Monitoring nominal crowd flow.";
          btnRollback.style.display = 'none';
        }

        // Deliberative Reasoning SITREP
        const s = data.sitrep;
        document.getElementById('sitrepSummary').innerText = s.tactical_summary;
        document.getElementById('sitrepRec').innerText = "Recommendation: " + s.command_recommendation;
        document.getElementById('mdtBriefBox').innerText = s.mdt_patrol_brief || "STANDBY - NO ACTIVE DISPATCH DIRECTIVE";

        // Audit Ledger
        const auditBox = document.getElementById('auditChainContainer');
        auditBox.innerHTML = data.recent_audit_blocks.map(b => `
          <div class="chain-block">
            <div style="display:flex; justify-content:space-between; font-weight:700; color:var(--accent-green);">
              <span>BLOCK #${b.index}: ${b.event_type}</span>
              <span>${b.timestamp_iso.split('T')[1].replace('Z','')}</span>
            </div>
            <div>Actor: ${b.actor} | Conf: ${(b.confidence*100).toFixed(0)}%</div>
            <div style="color:var(--accent-cyan); font-size:9px;">Seal: ${b.block_hash.slice(0, 20)}...</div>
          </div>
        `).join('');

        // Face alerts
        const fAlerts = data.faces.filter(x => x.is_alert);
        document.getElementById('faceMatchCount').innerText = `${fAlerts.length} TARGET CONFIRMED`;
        const fBox = document.getElementById('faceAlertsContainer');
        if (fAlerts.length > 0) {
          fBox.innerHTML = fAlerts.map(f => `
            <div class="suspect-card">
              <div class="suspect-header">
                <span style="color:var(--accent-red);">${f.match.name}</span>
                <span>${Math.round(f.confidence*100)}%</span>
              </div>
              <div class="suspect-desc">${f.match.offense}</div>
              <div class="suspect-meta">
                <span>WARRANT: ${f.match.warrant_id}</span>
                <span>SHA-256: #${f.audit_hash}</span>
              </div>
            </div>
          `).join('');
        } else {
          fBox.innerHTML = '<div style="font-size:10px; color:var(--text-muted); padding:8px;">No wanted targets in current camera cone.</div>';
        }

      } catch (err) {
        console.error("Fetch state error:", err);
      }
    }

    async function triggerScenario(type) {
      await fetch(`/api/simulate?scenario=${type}`);
      fetchState();
    }

    async function sendOverride(action) {
      await fetch(`/api/override?action=${action}`);
      fetchState();
    }

    async function executeRollback() {
      const res = await fetch('/api/rollback?dispatch_id=DISP-AUTO');
      const data = await res.json();
      alert(`ACTION ROLLBACK EXECUTED!\n\n${data.message}\nPatrol car recalled. Rollback decision committed to audit ledger.`);
      fetchState();
    }

    async function verifyLedger() {
      const res = await fetch('/api/verify_ledger');
      const data = await res.json();
      alert(`CRYPTOGRAPHIC LEDGER AUDIT:\n\nStatus: ${data.valid ? 'VALID (100% Intact)' : 'TAMPERED'}\nBlocks: ${data.count}\nLatest Seal: ${data.latest_hash}\n\n${data.message}`);
    }

    async function toggleDPDP() {
      const res = await fetch('/api/toggle_dpdp');
      const data = await res.json();
      simulatedDPDP = data.dpdp_masking;
      document.getElementById('hdrDpdp').innerText = simulatedDPDP ? "DPDP BLUR ACTIVE" : "DPDP BYPASSED";
      document.getElementById('hdrDpdp').style.color = simulatedDPDP ? "var(--accent-green)" : "var(--accent-red)";
    }

    setInterval(fetchState, 1000);
    fetchState();
  </script>
</body>
</html>
"""

def main():
    print("=" * 78)
    print("NIRVYTH (निर्वीथ) - Accountable Multi-Modal Decision System & Triage Harness")
    print("Hackathon: Agents that act. Systems that answer. (Student Chakra)")
    print("Philosophy: 'Action is easy. Accountability is the build.'")
    print("Tracks: Track 03 (Public Life & Access) & Track 05 (Agent Infrastructure)")
    print("Creator & Team Lead: Ravishankar Kushwaha (rs6816635@gmail.com)")
    print("=" * 78)
    
    server_address = (SERVER_HOST, SERVER_PORT)
    httpd = socketserver.TCPServer(server_address, NIRVYTHAccountableHandler)
    print(f"[+] NIRVYTH Accountability Server running at: http://{SERVER_HOST}:{SERVER_PORT}")
    print("[+] Open your web browser to view the interactive live decision harness.")
    print("[+] Press Ctrl+C to terminate server.")
    print("=" * 78)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Server shutting down.")
        httpd.server_close()

if __name__ == "__main__":
    main()
