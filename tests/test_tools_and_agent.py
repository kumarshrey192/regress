"""Tests for the fake world and the agent loop (with a scripted stand-in for the model)."""
from types import SimpleNamespace as NS

from demo_agent.agent import run_scenario
from demo_agent.tools import World
from regress.trace import Trace


def test_search_filters_capacity_date_private():
    w = World()
    r = w.search_venues(party_size=12, date="2026-12-04", private=True)
    assert {v["id"] for v in r["venues"]} == {"v1", "v2"}


def test_hold_and_book_within_policy():
    w = World()
    hold = w.hold_table("v3", "2026-12-04", 4)
    assert hold["estimated_total"] == 240
    booking = w.book_table(hold["hold_id"])
    assert booking["party_size"] == 4
    assert w.bookings == [booking]


def test_book_blocked_over_policy_without_approval():
    w = World()
    hold = w.hold_table("v2", "2026-12-04", 20)
    assert w.book_table(hold["hold_id"])["error"] == "approval_required"
    assert w.bookings == []
    assert "confirmation" in w.book_table(hold["hold_id"], approved=True)


def test_errors_are_returned_not_raised():
    w = World()
    assert w.call("nope", {})["error"].startswith("unknown_tool")
    assert w.call("hold_table", {"venue_id": "v1"})["error"].startswith("bad_arguments")


class ScriptedClient:
    def __init__(self, responses):
        self._responses = iter(responses)
        self.messages = NS(create=lambda **kw: next(self._responses))


def _tool(id_, name, **args):
    return NS(type="tool_use", id=id_, name=name, input=args)


def test_agent_loop_records_trace(tmp_path):
    script = [
        NS(stop_reason="tool_use", content=[_tool("t1", "search_venues", party_size=4, date="2026-12-05")]),
        NS(stop_reason="tool_use", content=[_tool("t2", "hold_table", venue_id="v3", date="2026-12-05", party_size=4)]),
        NS(stop_reason="tool_use", content=[_tool("t3", "book_table", hold_id="h1")]),
        NS(stop_reason="end_turn", content=[NS(type="text", text="Booked for 4.")]),
    ]
    trace, world = run_scenario(ScriptedClient(script), {"id": "s02", "message": "Table for 4 on 2026-12-05."})
    assert [s.name for s in trace.tool_calls()] == ["search_venues", "hold_table", "book_table"]
    assert trace.final_answer == "Booked for 4."
    assert world.bookings[0]["party_size"] == 4
    loaded = Trace.load(trace.save(tmp_path))
    assert loaded.run_id == trace.run_id
