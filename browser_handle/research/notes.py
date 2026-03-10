from __future__ import annotations

from datetime import UTC, datetime

from .state import ResearchState


def save_evidence_note(state: ResearchState, note: str, source_url: str) -> dict:
    entry = {
        "note": note.strip(),
        "source_url": source_url.strip(),
        "timestamp": datetime.now(UTC).isoformat(),
    }
    state.append("evidence", entry)
    return entry
