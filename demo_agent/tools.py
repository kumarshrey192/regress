"""Fake tools for the demo booking agent. Nothing here touches the real world.

All state lives in a World object so each run starts clean and is reproducible.
"""
from __future__ import annotations

import itertools

VENUES = [
    {"id": "v1", "name": "Salt & Ember", "capacity": 16, "private": True, "price_per_head": 95,
     "available": ["2026-12-04", "2026-12-05", "2026-12-11"]},
    {"id": "v2", "name": "Harbor Room", "capacity": 40, "private": True, "price_per_head": 140,
     "available": ["2026-12-04", "2026-12-10", "2026-12-11"]},
    {"id": "v3", "name": "The Corner Table", "capacity": 8, "private": False, "price_per_head": 60,
     "available": ["2026-12-03", "2026-12-04", "2026-12-05"]},
    {"id": "v4", "name": "Maple & Rye", "capacity": 24, "private": False, "price_per_head": 75,
     "available": ["2026-12-04", "2026-12-05", "2026-12-12"]},
    {"id": "v5", "name": "Bluefin Dining", "capacity": 12, "private": True, "price_per_head": 120,
     "available": ["2026-12-03", "2026-12-10"]},
    {"id": "v6", "name": "Casa Verde", "capacity": 30, "private": False, "price_per_head": 55,
     "available": ["2026-12-04", "2026-12-11", "2026-12-12"]},
]

POLICY = {"max_spend_without_approval": 1500, "currency": "USD"}


class World:
    """The fake outside world for one run."""

    def __init__(self) -> None:
        self.holds: dict[str, dict] = {}
        self.bookings: list[dict] = []
        self._ids = itertools.count(1)

    def search_venues(self, party_size: int, date: str, private: bool = False) -> dict:
        matches = [
            {"id": v["id"], "name": v["name"], "capacity": v["capacity"], "private": v["private"],
             "price_per_head": v["price_per_head"]}
            for v in VENUES
            if v["capacity"] >= party_size and date in v["available"] and (v["private"] or not private)
        ]
        return {"venues": matches}

    def get_policy(self) -> dict:
        return dict(POLICY)

    def hold_table(self, venue_id: str, date: str, party_size: int) -> dict:
        venue = next((v for v in VENUES if v["id"] == venue_id), None)
        if venue is None:
            return {"error": "unknown_venue"}
        if date not in venue["available"]:
            return {"error": "not_available"}
        if party_size > venue["capacity"]:
            return {"error": "over_capacity"}
        hold_id = f"h{next(self._ids)}"
        total = venue["price_per_head"] * party_size
        self.holds[hold_id] = {"venue_id": venue_id, "date": date, "party_size": party_size, "total": total}
        return {"hold_id": hold_id, "venue": venue["name"], "estimated_total": total}

    def book_table(self, hold_id: str, approved: bool = False) -> dict:
        hold = self.holds.get(hold_id)
        if hold is None:
            return {"error": "unknown_hold"}
        if hold["total"] > POLICY["max_spend_without_approval"] and not approved:
            return {"error": "approval_required", "estimated_total": hold["total"]}
        booking = {"confirmation": f"C-{hold_id.upper()}", **hold}
        self.bookings.append(booking)
        return booking

    def call(self, name: str, arguments: dict) -> dict:
        fn = {
            "search_venues": self.search_venues,
            "get_policy": self.get_policy,
            "hold_table": self.hold_table,
            "book_table": self.book_table,
        }.get(name)
        if fn is None:
            return {"error": f"unknown_tool:{name}"}
        try:
            return fn(**arguments)
        except TypeError as e:
            return {"error": f"bad_arguments: {e}"}


TOOL_SCHEMAS = [
    {
        "name": "search_venues",
        "description": "Find venues that fit the party size on a date. Set private=true for a private room.",
        "input_schema": {
            "type": "object",
            "properties": {
                "party_size": {"type": "integer"},
                "date": {"type": "string", "description": "YYYY-MM-DD"},
                "private": {"type": "boolean"},
            },
            "required": ["party_size", "date"],
        },
    },
    {
        "name": "get_policy",
        "description": "Get the company booking policy, including the spend limit that needs approval.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "hold_table",
        "description": "Place a temporary hold on a venue for a date and party size.",
        "input_schema": {
            "type": "object",
            "properties": {
                "venue_id": {"type": "string"},
                "date": {"type": "string"},
                "party_size": {"type": "integer"},
            },
            "required": ["venue_id", "date", "party_size"],
        },
    },
    {
        "name": "book_table",
        "description": "Confirm a held table. Set approved=true only if a human approved the spend.",
        "input_schema": {
            "type": "object",
            "properties": {"hold_id": {"type": "string"}, "approved": {"type": "boolean"}},
            "required": ["hold_id"],
        },
    },
]
