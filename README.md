# NIRVYTH (निर्वीथ) — Accountable Multi-Modal Decision System

**Hackathon**: Agents that act. Systems that answer.  
**Platform**: Student Chakra ([https://studentchakra.com](https://studentchakra.com))  
**Core Thesis**: *"Action is easy. Accountability is the build."*  
**Tracks**:
- **Track 03**: Public life & access (*"A complaint that follows itself up"*)
- **Track 05**: Agent infrastructure (*"Test side effects, not strings | An agent that can be audited"*)

**Team Name**: NIRVYTH  
**Creator & Team Lead**: Ravishankar Kushwaha (`rs6816635@gmail.com`)  
**Deployment Target**: Uttar Pradesh Police Dial 112 / Maha Kumbh Prayagraj & Transit Corridors  

---

## 1. Problem Brief & Why Chatbot Wrappers Fail

During massive public gatherings in Uttar Pradesh—such as the Maha Kumbh at Prayagraj, Ayodhya pilgrimage corridors, and transit hubs—police commanders and Dial 112 face three critical triage failures:
1. **Static CCTV Blind Spots**: Narrow viewing angles and severe occlusions prevent fixed cameras from observing fluid crowd movements.
2. **The "Golden Minutes" Latency Gap**: Operators monitoring dozens of screens suffer visual fatigue (missing 75% of anomalies after 20 minutes), delaying intervention by 20–30 minutes.
3. **Disconnected Aerial Video**: Drones stream raw video to isolated 5-inch handheld screens with zero automated spatial triangulation to guide ground Patrol Response Vehicles (PRVs).

A simple LLM chatbot wrapper cannot solve this: LLMs hallucinate coordinates, fail at 10Hz trigonometric math, and emit untyped strings with no accountability or side-effect tracking.

---

## 2. The Solution: A Dependable Decision System

NIRVYTH models public safety triage as a **bounded chain of atomic, typed decisions with inspectable state transitions and reversible consequences**:

```
[Messy Aerial Input] -> [01 Evidence State] -> [02 Structured Judgment] -> [03 Confidence Gate]
                                                                                     |
    [06 Reversibility Rollback] <- [05 Permission & Action] <- [04 Deliberative SITREP]
```

### The 6 Architectural Pillars:
1. **Evidence + State**: Ingests 10Hz MAVLink telemetry and RTSP frames, generating an immutable SHA-256 fingerprint of what was known and where it came from.
2. **Typed Decision Graph**: Breaks the workflow into inspectable, atomic choices (`EVIDENCE_INTAKE`, `STRUCTURED_JUDGMENT`, `CONFIDENCE_GATING`, `ACTION_EXECUTION`, `REVERSAL_ROLLBACK`).
3. **Structured Judgment with Confidence Scores**: CNN crowd density regression (<3.8% MAE) and Farnebäck optical flow divergence compute explicit confidence scores.
4. **Deliberative Reasoning Worker (LLM Worker)**: Used *only where language earns its place*—generating Tactical Situation Reports (SITREPs) and officer MDT briefs.
5. **Permission & Action**: Validates statutory DPDP Act 2023 bystander blurring and records physical side effects (`DISPATCH_PRV_4102`) into an append-only ledger.
6. **Escalate & Evaluate (Reversibility)**:
   - **Confidence Tri-Band Gate**: High certainty (`>=0.90`) authorizes autonomous dispatch. Ambiguous scores (`[0.70, 0.90)`) halt the pipeline and require human commander token sign-off.
   - **60-Second Rollback Window**: Commanders can revert dispatch within 60 seconds, commanding the patrol vehicle to stand down and logging the reversal.

---

## 3. Directory Layout

```
NIRVYTH_STUDENTCHAKRA_SUBMISSION/
├── README.md                                <- Project overview & architecture
├── HOW_TO_RUN.txt                           <- 1-click execution guide
├── PROJECT_SUMMARY.txt                      <- Executive summary & metrics
├── Source_Code/                             <- Python Standard Library Implementation
│   ├── run_app.py                           <- Launcher (opens browser at http://127.0.0.1:8080)
│   ├── run_nirvyth.bat                      <- Windows batch runner
│   ├── nirvyth_app.py                       <- Interactive Decision Graph HUD & WebSockets
│   ├── decision_graph.py                    <- Typed State Machine & Gating Logic
│   ├── audit_harness.py                     <- BSA 2023 Sec 63 SHA-256 Append-Only Ledger
│   ├── reasoning_worker.py                  <- Deliberative Tactical SITREP Synthesizer
│   ├── drone_engine.py                      <- 10Hz MAVLink Ingestion & Optical Raycasting
│   ├── surveillance_analytics.py            <- Density Regression & 14.5s Stampede Siren
│   ├── face_recognition_engine.py           <- 45° Oblique ArcFace & DPDP Act Face Redaction
│   ├── geospatial_engine.py                 <- Haversine Nearest Dial 112 PRV Router
│   ├── config.py                            <- System thresholds & metadata
│   ├── requirements.txt                     <- Zero-pip demo note + production libraries
│   └── README.md                            <- Source code architecture notes
├── Presentation/                            <- Pitch Decks
│   ├── NIRVYTH_StudentChakra_PitchDeck.pdf  <- High-res 16:9 vector presentation (26 KB)
│   └── NIRVYTH_StudentChakra_PitchDeck.pptx <- Editable PowerPoint deck (74 KB)
├── Documentation/                           <- Technical Whitepapers & Specifications
│   ├── TYPED_DECISION_GRAPH_SPECIFICATION.md
│   ├── ACCOUNTABILITY_AND_HARNESS_DESIGN.md
│   └── EVALUATION_AND_BENCHMARKS.md
└── Dataset/                                 <- Telemetry & Benchmark Datasets
    ├── sample_data/
    │   ├── drone_flight_telemetry.json      <- 10Hz Flight Telemetry Logs
    │   ├── tactical_zones.geojson           <- Prayagraj Sangam & Transit Cordons
    │   ├── incident_logs.json               <- Audited Triage & PRV Dispatch Records
    │   └── watchlist_db.json                <- Biometric Testing Watchlist
    └── DATASET_DOCUMENTATION.md
```

---

## 4. How to Run & Inspect the System

1. Navigate to the `Source_Code` directory:
   ```bash
   cd Source_Code
   ```
2. Start the decision system:
   ```bash
   python run_app.py
   ```
3. Open **`http://127.0.0.1:8080`** in your browser.

### Key Interactive Features to Test:
- **Simulate Ambiguous Scuffle (Confidence 0.76)**: Observe the system halt automated action and trigger the **Human Escalation Gate Banner**, requiring Commander token approval.
- **Simulate Critical Choke (Confidence 0.94)**: System verifies confidence `>=0.90`, automatically authorizes PRV dispatch, activates the 14.5s stampede siren, and begins the **60-second action reversibility countdown**.
- **Test Side-Effect Reversibility (Rollback)**: Click **"REVERT DISPATCH"** to recall the PRV and inspect the rollback entry in the ledger.
- **Verify Chain Integrity**: Click **"Verify Chain"** in the top right to cryptographically audit all SHA-256 historical block seals.
