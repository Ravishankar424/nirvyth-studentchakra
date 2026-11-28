# NIRVYTH: Accountability & Test Harness Design

**Hackathon**: Agents that act. Systems that answer. (Student Chakra)  
**Track 05 Focus**: Agent Infrastructure — *"Test side effects, not strings. An agent that can be audited."*  

---

## 1. Testing Side Effects, Not Strings

Traditional agent frameworks evaluate success by string-matching conversational outputs. In safety-critical infrastructure, **evaluating strings is meaningless—you must evaluate side effects**.

NIRVYTH models all real-world interactions as registered typed side effects:
- `DISPATCH_PRV_<ID>_TO_LAT_<LAT>_LON_<LON>`
- `ACTIVATE_EARLY_WARNING_SIREN_CHOKE_CORRIDOR`
- `APPLY_DPDP_CIVILIAN_FACE_BLURRING`
- `ROLLBACK_RECALL_DISPATCH_<ID>`

### Test Assertion Example:
```python
# Evaluators can assert exact side-effect emissions deterministically:
def test_high_density_triggers_prv_dispatch():
    engine = DecisionGraphEngine()
    result = engine.evaluate_triage_cycle(
        telemetry={"drone_id": "UAV-GARUDA-01", "altitude_m": 35.0},
        analytics={"crowd_density": 4.82, "violence_score": 0.10}, # Spikes above 4.5
        faces=[],
        raycast={"lat": 25.4282, "lon": 81.8845},
        nearest_prv={"selected_unit": {"unit_id": "UP112-PRV-4102", "callsign": "Garuda 1"}, "estimated_road_meters": 312}
    )
    
    # Assert side effects directly:
    assert result["gate_outcome"] == "AUTHORIZED_DISPATCH"
    assert "DISPATCH_PRV_UP112-PRV-4102_TO_LAT_25.4282_LON_81.8845" in result["side_effects"]
    assert result["dispatch_record"]["status"] == "EN_ROUTE_REVERSIBLE"
```

---

## 2. Cryptographic Ledger (BSA 2023 Section 63)

Every state transition is committed to an append-only block chain managed by `audit_harness.py`:

```
[Block #1: Genesis State]
         ^
         | SHA-256 Link
[Block #2: Telemetry Ingested - Hash #e8a21f]
         ^
         | SHA-256 Link
[Block #3: Anomaly Scored: Stampede Choke (Conf 0.94)]
         ^
         | SHA-256 Link
[Block #4: Side Effect Committed: DISPATCH_PRV_4102]
         ^
         | SHA-256 Link
[Block #5: Action Reversible until T+60s]
```

### Chain Verification:
The harness exposes a `verify_chain_integrity()` endpoint that recomputes Merkle-style hash links across all historical blocks. If any entry is modified, deleted, or backdated, the verification algorithm immediately flags the tampered block index.

---

## 3. Human Control & Action Reversibility

1. **Human Escalation Gate**: When model confidence falls into the ambiguous interval `[0.70, 0.90)`, the autonomous loop **stops**. A persistent Commander Approval Banner is surfaced in the UI. Automated asset dispatch is impossible without explicit human authorization.
2. **60-Second Rollback Window**: Even after an autonomous dispatch is committed, the action enters a 60-second reversibility state. The commander can click "REVERT DISPATCH", transmitting a stand-down order to the PRV vehicle's Mobile Data Terminal and restoring the asset to nominal patrol.
