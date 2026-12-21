"""Whether the Hub really controls the boiler: the one rule for every place that says a room "heats".

R13 P11 point 5. It is the rule of the Hub's own page (``data/html/room-now.js``, ``holds``): the mode is active, the guard says
``active`` (or says nothing: older Hub software) and no warning of the address stands (``address_*``). It does not look at
``request.sent_flow_c``: the Hub does not either, and two rules would contradict each other. While it is false, a room that asks for
heat "requests heat" and the thermostat of the room is idle.
"""
from __future__ import annotations


def hub_controls_boiler(status) -> bool:
    if type(status) is not dict or status.get("mode") != "active":
        return False
    guard = status.get("active")
    guard = guard if type(guard) is dict else {}
    state = guard.get("state")
    if type(state) is str and state != "active":
        return False
    warnings = guard.get("warnings")
    if type(warnings) is list and any(str(word).startswith("address_") for word in warnings):
        return False
    return True
