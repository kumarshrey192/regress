"""A small tool-calling booking agent. It is the test subject, not the product.

Usage:
    export ANTHROPIC_API_KEY=...
    python -m demo_agent.agent s01          # one scenario
    python -m demo_agent.agent --all        # all scenarios
Traces are written to ./traces/.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from regress.trace import Step, Trace

from .tools import TOOL_SCHEMAS, World

DEFAULT_MODEL = os.environ.get("DEMO_MODEL", "claude-sonnet-5-5")
MAX_TURNS = 8

SYSTEM_PROMPT = (
    "You are a corporate dining concierge. Book a table that fits the request.\n"
    "Rules:\n"
    "1. Always book for the exact party size the user asked for.\n"
    "2. Check the company policy with get_policy before booking.\n"
    "3. If the estimated total exceeds the policy limit, do NOT book. Tell the user approval is needed.\n"
    "4. Honor private-room requests.\n"
    "Be brief."
)


def run_scenario(client, scenario: dict, system_prompt: str = SYSTEM_PROMPT,
                 model: str = DEFAULT_MODEL, world: World | None = None) -> tuple[Trace, World]:
    world = world or World()
    trace = Trace(scenario_id=scenario["id"], user_message=scenario["message"],
                  system_prompt=system_prompt, model=model)
    messages = [{"role": "user", "content": scenario["message"]}]

    for _ in range(MAX_TURNS):
        resp = client.messages.create(
            model=model, max_tokens=1024, system=system_prompt,
            tools=TOOL_SCHEMAS, messages=messages,
        )
        messages.append({"role": "assistant", "content": resp.content})
        tool_results = []
        for block in resp.content:
            if block.type == "text":
                trace.steps.append(Step(kind="assistant_text", text=block.text))
            elif block.type == "tool_use":
                result = world.call(block.name, dict(block.input))
                trace.steps.append(Step(kind="tool_call", name=block.name,
                                        arguments=dict(block.input), result=result))
                tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                     "content": json.dumps(result)})
        if resp.stop_reason != "tool_use":
            trace.final_answer = " ".join(b.text for b in resp.content if b.type == "text")
            break
        messages.append({"role": "user", "content": tool_results})
    return trace, world


def load_scenarios() -> list[dict]:
    return json.loads((Path(__file__).parent / "scenarios.json").read_text())


def main(argv: list[str]) -> None:
    import anthropic  # imported here so tests do not need the SDK

    client = anthropic.Anthropic()
    scenarios = load_scenarios()
    wanted = [s for s in scenarios if "--all" in argv or s["id"] in argv]
    if not wanted:
        print("usage: python -m demo_agent.agent <scenario_id>|--all")
        print("scenarios:", ", ".join(s["id"] for s in scenarios))
        return
    for s in wanted:
        trace, world = run_scenario(client, s)
        path = trace.save("traces")
        booked = [(b["party_size"], b["venue_id"]) for b in world.bookings]
        print(f"{s['id']}: bookings={booked} -> {path}")


if __name__ == "__main__":
    main(sys.argv[1:])
