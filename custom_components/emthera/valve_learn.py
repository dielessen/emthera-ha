"""VALVE-PAGE-1: "The Hub learns the valve" for a Smart manifold, as Home Assistant shows it.

The switch is the record's ``valve_learn`` member (``true``, or ``{"open": n}`` once the Hub has stored the valve's open
position; absent: off), written through the Shelly record like the pump's settings. What the Hub says about it is the
circuit's ``learn`` object (fw/state/circuit/<id>, src/control/CircuitControl.h addLearn). Offered only for a manifold
in use that has its valve, its probe and the pump the Hub switches (ShellyConfig.h, ``valve_learn_needs_parts``).

``lines`` gives one entry per thing to say, [key, parameters]; the panel (frontend/emthera-settings-heating.js) has the
sentence of each key, word for word the Hub's own (data/html/floor.js, ui-messages-rooms.js; test_valve_learn_ha.py reads
both). The valve that does not open is the circuit's problem ``valve_does_not_open``: the problem sensor and a Repair
(e32_shelly.py); the telemetry carries it in ``learn.fault`` only (the pages' ``fault`` member is not on MQTT).
"""
from __future__ import annotations

FAULT = "valve_does_not_open"
MIN_OPEN = 40  # the Hub refuses to learn a valve that stands below this (valve_learn_valve_not_open)


def offered(circuit):
    """True for a manifold in use with its valve, its probe and the pump the Hub switches."""
    if type(circuit) is not dict or circuit.get("in_use") is False:
        return False
    pump, probes, manifold = circuit.get("pump"), circuit.get("probes"), circuit.get("manifold")
    return (circuit.get("kind") == "floor" and type(pump) is dict and pump.get("control") is True
            and type(manifold) is dict and type(manifold.get("valve")) is str and bool(manifold["valve"])
            and type(probes) is dict and type(probes.get("supply")) is str and bool(probes["supply"]))


def capable(hub, circuit, document):
    """True when the Hub's firmware has the function: its status for the circuit carries the ``learn`` object, or the record
    already has the member, or the firmware reports a version that has it (1.4.9-rc.2 and later: the object exists only once a
    learner exists, so a manifold that never had the switch on says nothing yet). A firmware before that (1.4.6 and the old
    gateway) is shown as it always was: read only, nothing offered."""
    import re
    if learn_of(document) is not None or is_on(circuit):
        return True
    found = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)-hub(?:-rc\.(\d+))?(?:-.*)?", str(getattr(hub, "firmware_version", None) or ""))
    if found is None:
        return False
    main, rc = tuple(int(x) for x in found.groups()[:3]), found.group(4)
    return main > (1, 4, 9) or (main == (1, 4, 9) and (rc is None or int(rc) >= 2))


def is_on(circuit):
    member = (circuit or {}).get("valve_learn")
    return member is True or type(member) is dict


def stored_open(circuit):
    member = (circuit or {}).get("valve_learn")
    value = member.get("open") if type(member) is dict else None
    return value if type(value) is int and not isinstance(value, bool) else None


def learn_of(document):
    learn = (document or {}).get("learn")
    return learn if type(learn) is dict else None


def fault(document):
    """The valve that does not open, from a circuit document (the telemetry's learn object, or the pages' fault)."""
    return (document or {}).get("fault") == FAULT or (learn_of(document) or {}).get("fault") == FAULT


def with_member(record, circuit_id, on):
    """The record to POST with one circuit's ``valve_learn`` switched; None without such a circuit or a usable record.

    Only what POST /config/shelly takes (schema, devices without "password", circuits); an ``{"open": n}`` the Hub stored is
    kept when it stays on (a write never sets it), the member is left out when off."""
    if type(record) is not dict or record.get("schema") != 1 or type(record.get("devices")) is not list:
        return None
    circuits = record.get("circuits")
    if type(circuits) is not list:
        return None
    circuits = [dict(c) for c in circuits if type(c) is dict and type(c.get("id")) is str]
    circuit = next((c for c in circuits if c["id"] == circuit_id), None)
    if circuit is None:
        return None
    if on:
        circuit.setdefault("valve_learn", True)
    else:
        circuit.pop("valve_learn", None)
    devices = [{k: v for k, v in d.items() if k != "password"} for d in record["devices"] if type(d) is dict]
    return {"schema": 1, "devices": devices, "circuits": circuits}


def _number(value):
    return value if type(value) in (int, float) and not isinstance(value, bool) else None


def lines(circuit, document):
    """What the card says, one entry [key, parameters] per line, in the order of the Hub's own page."""
    learn, out = learn_of(document), []
    if fault(document):
        out.append(["fault", {}])
    if not is_on(circuit):
        return out + ([["after_off", {}]] if learn and learn.get("after_off") else [])
    state = learn.get("state", "waiting") if learn else "waiting"
    open_pct = _number(learn.get("open_pct")) if learn else None
    if open_pct is None:
        open_pct = stored_open(circuit)
    if state == "open_too_low" or (stored_open(circuit) is not None and stored_open(circuit) < MIN_OPEN):
        return out + [["too_low", {"n": open_pct}]]
    if state == "no_effect":
        return out + [["no_effect", {}]]
    learn = learn or {}
    steps = learn.get("steps") if type(learn.get("steps")) is int else 0
    if state == "stepping":
        out.append(["stepping", {"p": _number(learn.get("step_pct"))}])
    elif learn.get("closed_why") == "hot_water":
        out.append(["closed_hot", {}])
    elif learn.get("closed_why") == "others_ask":
        out.append(["closed_others", {}])
    elif learn.get("held_open") == "cold_room":
        out.append(["held", {}])
    elif learn.get("no_closing") or learn.get("held_open") == "mark_not_stored":
        out.append(["no_closing", {}])
    if state == "learned" or steps > 0:
        step, gap, delay = _number(learn.get("step_pct")), _number(learn.get("gap_share")), _number(learn.get("delay_min"))
        points = open_pct - step if open_pct is not None and step is not None else 0
        share = int(100 * gap * points + 0.5) if gap is not None and points > 0 else 0
        out.append(["learned", {"k": max(steps, 1), "open": open_pct, "step": step,
                                "share": share if delay is not None and share >= 1 else None, "delay": delay}])
    else:
        out.append(["waiting", {}])
    return out
