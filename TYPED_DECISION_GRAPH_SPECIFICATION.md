# NIRVYTH: Typed Decision Graph Specification

**Hackathon**: Agents that act. Systems that answer. (Student Chakra)  
**Philosophy**: *"Action is easy. Accountability is the build."*  
**Tracks**: Track 03 (Public Life & Access) & Track 05 (Agent Infrastructure)  
**Team**: NIRVYTH | Creator: Ravishankar Kushwaha (`rs6816635@gmail.com`)  

---

## 1. System Philosophy

A dependable decision agent cannot be built as a single prompt or an untyped chatbot wrapper. NIRVYTH models the public safety triage workflow as a **bounded chain of atomic, typed decisions with inspectable state transitions and reversible consequences**.

```
[Raw 10Hz MAVLink + RTSP] 
         |
         v
+-------------------------------+
| 01. EVIDENCE + STATE          | -> Ingests telemetry, binds RTK GNSS fix, computes SHA-256 state hash
+-------------------------------+
         |
         v
+-------------------------------+
| 02. STRUCTURED JUDGMENT       | -> Evaluates crowd density (<3.8% MAE) & optical flow motion divergence;
+-------------------------------+    attaches explicit confidence float (0.0 to 1.0)
         |
         v
+-------------------------------+
| 03. CONFIDENCE GATING         | -> Tri-band gate:
+-------------------------------+    • Conf >= 0.90: Auto-Action Authorized
                                     • 0.70 <= Conf < 0.90: Human Escalation Gate (Halts auto-dispatch)
                                     • Conf < 0.70: Noise Floor Rejection
         |
         +-----------------------+-----------------------+
         | (Conf >= 0.90)                                | (0.70 <= Conf < 0.90)
         v                                               v
+-------------------------------+               +-------------------------------+
| 04. DELIBERATIVE SITREP       |               | HUMAN ESCALATION BANNER       |
| (Language where it earns role)|               | (Commander token approval)   |
+-------------------------------+               +-------------------------------+
         |                                               |
         v                                               v (Approved)
+-------------------------------+ <----------------------+
| 05. PERMISSION & ACTION       | -> Validates DPDP Act 2023 edge blurring & Dial 112 CAD token;
+-------------------------------+    commits typed side effect (e.g. DISPATCH_PRV_4102)
         |
         v
+-------------------------------+
| 06. REVERSIBILITY & AUDIT     | -> 60-second commander rollback window; appends entry to
+-------------------------------+    BSA 2023 Section 63 cryptographic hash ledger
```

---

## 2. Typed Step Definitions

### Step 01: Evidence Intake (`DecisionStep.EVIDENCE_INTAKE`)
- **Input**: Raw 10Hz MAVLink telemetry stream, gimbal pitch angle, RTK GNSS coordinates.
- **Output**: Typed `EvidenceState` object containing SHA-256 payload hash and provenance chain.
- **Guarantee**: Guaranteed immutable origin; raw video frames are fingerprinted before neural ingestion.

### Step 02: Structured Judgment (`DecisionStep.STRUCTURED_JUDGMENT`)
- **Input**: `EvidenceState` + bounding box detections.
- **Logic**: Fast CNN regression on DroneCrowd dataset + Farnebäck optical flow divergence.
- **Output**: Classified anomaly type with an explicit, bounded confidence value:
  - Critical Stampede Choke: `confidence = min(0.96, 0.88 + (density - 4.5) * 0.05)`
  - Violent Brawl Altercation: `confidence = optical_flow_score`
  - Suspect Warrant Match: `confidence = arcface_cosine_similarity`

### Step 03: Confidence Gating (`DecisionStep.CONFIDENCE_GATING`)
- **Tri-Band Gating Rule**:
  1. `Confidence >= 0.90`: Meets high-certainty floor; moves to autonomous permission gate.
  2. `0.70 <= Confidence < 0.90`: **AMBIGUITY ZONE**. The system stops, raises an inspectable Human Escalation Banner, and requires a Commander cryptographic token to proceed.
  3. `Confidence < 0.70`: Noise floor. Event is suppressed to prevent PRV fleet burnout.

### Step 04: Deliberative Reasoning Worker (`DecisionStep.DELIBERATIVE_SITREP`)
- **Role**: Invoked *only where language earns its place*. Fast rules and trigonometry handle spatial math; the reasoning worker generates:
  - Formatted Commander Situation Reports (SITREPs).
  - Clear natural language instructions for the responding officer's Mobile Data Terminal (MDT).
  - Explicit causal explanations when decisions are escalated to humans.

### Step 05: Permission Check & Action Execution (`DecisionStep.ACTION_EXECUTION`)
- **Permission Check**: Verifies that non-watchlist civilians are blurred under the DPDP Act 2023 and that the CAD API dispatch token is active.
- **Action Execution**: Commits an explicit, inspectable side-effect string:
  `DISPATCH_PRV_4102_TO_LAT_25.4282_LON_81.8845`
- **Output**: Dispatch packet transmitted to UP Police Dial 112 CAD server.

### Step 06: Action Reversibility & Audit (`DecisionStep.REVERSAL_ROLLBACK`)
- **Reversibility Window**: All dispatched assets enter a **60-second rollback window**.
- **Rollback Action**: The commander can click "REVERT DISPATCH" at any time during this window. The system issues a `STAND_DOWN` command to the vehicle's MDT and logs the reversal in the immutable ledger.
