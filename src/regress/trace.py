"""Trace format: a plain, versioned record of one agent run.

Kept deliberately simple (dataclasses + JSON) so the format is easy to inspect.
An OpenTelemetry GenAI importer can be added later.
"""
from __future__ import annotations

import json
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path

SCHEMA_VERSION = 1


@dataclass
class Step:
    """One thing the agent did: a tool call (with its result) or a text message."""

    kind: str  # "tool_call" | "assistant_text"
    name: str | None = None
    arguments: dict | None = None
    result: dict | None = None
    text: str | None = None
    ts: float = field(default_factory=time.time)


@dataclass
class Trace:
    scenario_id: str
    user_message: str
    system_prompt: str
    model: str
    steps: list[Step] = field(default_factory=list)
    final_answer: str | None = None
    run_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    schema_version: int = SCHEMA_VERSION
    started_at: float = field(default_factory=time.time)

    def tool_calls(self) -> list[Step]:
        return [s for s in self.steps if s.kind == "tool_call"]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Trace":
        d = dict(d)
        steps = [Step(**s) for s in d.pop("steps", [])]
        return cls(steps=steps, **d)

    def save(self, directory: str | Path) -> Path:
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{self.scenario_id}__{self.run_id}.json"
        path.write_text(json.dumps(self.to_dict(), indent=2))
        return path

    @classmethod
    def load(cls, path: str | Path) -> "Trace":
        return cls.from_dict(json.loads(Path(path).read_text()))
