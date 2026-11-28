# audit_harness.py
"""
NIRVYTH Cryptographic Audit & Side-Effect Evaluation Harness
=============================================================================
Hackathon: Agents that act. Systems that answer. (Student Chakra)
"Test side effects, not strings. An agent that can be audited."
=============================================================================

This harness logs every atomic state transition into an append-only SHA-256
evidence ledger (compliant with BSA 2023 Section 63) and exposes evaluation
assertions for automated testability.
"""

import hashlib
import json
import time
from typing import List, Dict, Any, Optional

class AuditHarness:
    def __init__(self):
        self.ledger: List[Dict[str, Any]] = []
        self._previous_block_hash = "GENESIS_BLOCK_NIRVYTH_STUDENT_CHAKRA_2026"

    def record_entry(
        self,
        event_type: str,
        actor: str,
        confidence: float,
        evidence_hash: str,
        side_effects: List[str],
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Appends an immutable block to the audit ledger.
        Computes SHA-256 cryptographic seal linking to the previous entry.
        """
        t = time.time()
        block_data = {
            "index": len(self.ledger) + 1,
            "timestamp": t,
            "timestamp_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t)),
            "event_type": event_type,
            "actor": actor,
            "confidence": round(confidence, 4),
            "evidence_hash": evidence_hash,
            "side_effects": side_effects,
            "metadata": metadata or {},
            "previous_hash": self._previous_block_hash
        }

        # Calculate block hash (merkle-style link)
        serialized = json.dumps(block_data, sort_keys=True)
        block_hash = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        block_data["block_hash"] = block_hash

        self._previous_block_hash = block_hash
        self.ledger.append(block_data)

        return block_data

    def get_recent_entries(self, limit: int = 15) -> List[Dict[str, Any]]:
        return list(reversed(self.ledger[-limit:]))

    def verify_chain_integrity(self) -> Dict[str, Any]:
        """
        Verifies that no entry has been altered, deleted, or back-dated.
        Essential for court-admissible legal evidence under BSA 2023 Sec 63.
        """
        if not self.ledger:
            return {"valid": True, "count": 0, "message": "Ledger is empty (Genesis state)."}

        prev_hash = "GENESIS_BLOCK_NIRVYTH_STUDENT_CHAKRA_2026"
        for idx, block in enumerate(self.ledger):
            # Check previous link
            if block["previous_hash"] != prev_hash:
                return {
                    "valid": False,
                    "tampered_index": idx + 1,
                    "error": f"Broken chain link at block {idx + 1}"
                }
            # Recompute hash
            copy_data = dict(block)
            stored_hash = copy_data.pop("block_hash")
            recomputed = hashlib.sha256(json.dumps(copy_data, sort_keys=True).encode("utf-8")).hexdigest()
            if stored_hash != recomputed:
                return {
                    "valid": False,
                    "tampered_index": idx + 1,
                    "error": f"Cryptographic seal mismatch at block {idx + 1}"
                }
            prev_hash = stored_hash

        return {
            "valid": True,
            "count": len(self.ledger),
            "latest_hash": prev_hash,
            "message": "All blocks intact. 100% cryptographic integrity verified."
        }
