"""Gas for heating and for hot water, as long-term statistics for the Home Assistant Energy dashboard.

Two sensors on the product device, "Gas for heating" and "Gas for hot water"
(state class ``total_increasing``), so Home Assistant keeps long-term
statistics and shows them per day, week and month in the Energy dashboard
(add them under "Gas consumption"). They appear once the E32 reports the
boiler's burner modulation and hot-water state (boiler fields); without that
there is nothing to split and no entity is created.

How the gas is counted (attribute ``method``):

* ``gas_meter``: with a gas meter in the energy options, the meter's real
  increase is shared out between heating and hot water by what the boiler did
  meanwhile (burner modulation, split by the boiler's hot-water state). Gas
  used while the burner was off the whole time (a gas stove) goes to neither.
  A meter that stays still for six hours while the boiler burns counts as
  broken: that stretch is estimated instead and the meter starts afresh.
* ``estimate``: without a meter, burner modulation x the boiler's power
  (energy options; else the E32's default of 22 kW) x time. Rough, and the
  attributes say so. The modulation is a share of the boiler's heating power and
  some boilers report up to 140 % while they heat hot water (a Nefit TopLine:
  23.9 kW heating, 33.4 kW hot water); 0 to 250 % counts (1.4.2, review R142 F1).

An OpenTherm boiler (1.4.14, burner_load.py) says 0 % on its lowest flame. Once the Hub has sent that lowest flame, the
burner's load takes the place of the modulation in both methods, also at 0 %; until then everything counts as above.

On a boiler without a storage tank hot water is split once more, into tapping
and keeping warm (two more sensors, "Gas for tapping hot water" and "Gas for
keeping hot water warm"; hot water stays the total: unsorted episodes and the
ones Home Assistant could not match with an E32 count only count there). The
E32 sorts each hot-water episode with the most direct source its boiler reports
(a DHW flow, else the DHW temperature: ``dhw_method``). With a water meter in
the energy options Home Assistant decides instead (``dhw_method``
"water_meter"): a round with water flowing during it, or in the 2 minutes
before it (a small tap cools the exchanger before the boiler fires), is
tapping, one without is keeping warm. A round the meter did not cover (no
reading) stays in hot water only. The gas of the burner during an episode the
E32 counts as tapping or keeping warm goes to that post, in the same proportion
as the meter shared out the hot water. Per day: the rounds, burner minutes and
gas. Keeping warm is the boiler reheating its store or exchanger without a tap,
nothing more: the owner's comfort mode ran 15-35 rounds a day (Oct 2026).

A storage tank (heating_link.dhw_tank, 1.4.2) has no such split: all its gas
is hot water. A tap there draws from the tank and a charge heats it again,
often in one hot-water period, so the burner's gas cannot be told apart (review
R142 F2, G4); the E32 counts the taps from the hot water flow (``tap_flow``, E32
1.4.2) and the charges, which the day records keep (``taps``, ``charges``). The
tapping and keeping-warm sensors are not created for a tank, and go once the
E32 has reported a tank for a full day (heating_link.DhwTankWatch).

The unit follows the meter: kWh for a meter in Wh/kWh/MWh, m³ otherwise (and
without a meter). Per day the counts are kept for 15 days (heating, hot water,
other gas, burner time, hot-water taps and the night-setback saving the E32
estimates), in a small Home Assistant store; the weekly summary reads them.
Nothing here writes a setting.
"""
import math
import time
from datetime import date, datetime, timedelta, timezone

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import UnitOfEnergy, UnitOfVolume
from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.storage import Store

from .burner_load import CHANGED_PCT, is_rough, least_of, load_pct
from .const import DOMAIN
from .energy_input import (CONF_BOILER_KW, CONF_GAS_METER, CONF_WATER_METER, ENERGY_UNITS, VOLUME_UNITS, BOILER_KW_LIMITS,
                           energy_options, kwh_per_m3, water_reading)

SAMPLE_SECONDS = 10
# Two samples further apart than this are not one observation: nothing is counted in between.
MAX_STEP_SECONDS = 60
# A meter that does not move while the boiler burns this long is taken as broken.
METER_STALE_SECONDS = 6 * 3600
# A meter jump above max(2 m³, 10 m³ per hour since its last change) is a replaced or reset meter.
METER_JUMP_M3 = 2.0
METER_JUMP_M3_PER_HOUR = 10.0
DEFAULT_BOILER_KW = 22.0  # the E32's own default (FlowLearner::Params::nominalKw)
DAYS_KEPT = 15
# One write waits at a time: Home Assistant moves a waiting write to the newest request, so asking again at every tick
# would put it off for as long as something is counted (GitHub #3: a day came back from an older copy).
SAVE_DELAY_SECONDS = 300
WRITE_SECONDS = 60
KINDS = ("heating", "hot_water")
KEEP_WARM, TAPPING = "keep_warm", "tapping"  # parts of hot water: own totals, never in the pending shares
SUB_KINDS = (TAPPING, KEEP_WARM)
SENSOR_KINDS = KINDS + SUB_KINDS
# A closed hot-water episode waits this long for the E32 to count it; unmatched, it stays in hot water only.
EPISODE_MATCH_SECONDS = 300
# The highest burner modulation that counts (% of the heating power; 140 % on a TopLine heating hot water).
MODULATION_MAX = 250
# After a gap in the samples (a Home Assistant restart) a meter rise is shared like the last known split when the
# boiler was burning at the last sample, at most this long before (review R142 F14).
RESTART_SHARE_SECONDS = 3600
# G1: gas while the boiler was not seen is "other" only when at most this share of the time between two meter readings
# was unseen (or every unseen stretch lies between two samples that saw the burner off).
UNSEEN_SHARE_MAX = 0.1
# G8: a burning flame at a reported modulation of 0 % counts as burning at this weight (% of the heating power) when
# the gas meter is shared out. Without a gas meter the power is unknown there: burner time counts, no gas is estimated.
FLAME_FLOOR_PCT = 1.0
# Water meter: water this long before a hot-water round, or until this long after it (meter delay), makes it a tap.
WATER_BEFORE_SECONDS, WATER_AFTER_SECONDS = 120, 60
METHODS = ("gas_meter", "estimate")
HOLD = object()  # _unseen_share: wait for the unseen stretch to end
UNIT_M3, UNIT_KWH = UnitOfVolume.CUBIC_METERS, UnitOfEnergy.KILO_WATT_HOUR
STORE_VERSION = 1


def _float(value):
    if type(value) is bool:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def _round(value, digits):
    value = round(value, digits)
    return int(value) if value == int(value) else value


def meter_reading(state, options):
    """(m³, kWh, unit family "m3"/"kwh") of a gas meter state, or None."""
    if state is None or state.state in ("unavailable", "unknown"):
        return None
    value = _float(state.state)
    unit = state.attributes.get("unit_of_measurement")
    if value is None or value < 0:
        return None
    calorific = kwh_per_m3(options)
    if unit in VOLUME_UNITS:
        return value, value * calorific, "m3"
    if unit in ENERGY_UNITS:
        kwh = value * ENERGY_UNITS[unit]
        return kwh / calorific, kwh, "kwh"
    return None


def boiler_power(options, header=None):
    """(kW, known): the boiler power from the energy options, else what the E32 uses, else its default."""
    value = _float(options.get(CONF_BOILER_KW))
    if value is not None and BOILER_KW_LIMITS[0] <= value <= BOILER_KW_LIMITS[1]:
        return value, True
    from .heating_link import learned_inputs
    inputs = learned_inputs(header)
    value = _float(inputs.get("boiler_kw"))
    if value is not None and BOILER_KW_LIMITS[0] <= value <= BOILER_KW_LIMITS[1]:
        return value, inputs.get("boiler_kw_source") == "ha"
    return DEFAULT_BOILER_KW, False


def boiler_sample(client):
    """(modulation %, hot water) from the boiler fields, or None while either is unknown."""
    from .heating_advice import _either
    modulation = _either(client, ("reported_burner_modulation", "plus_burner_modulation"), 0, MODULATION_MAX)
    hot_water = _either(client, ("dhw_active", "plus_dhw_valve"), 0, 1)
    if modulation is None or hot_water is None:
        return None
    return modulation, bool(hot_water)


def boiler_flame(client):
    """The boiler's own flame signal (the burner bit of EMS, EMS+ and OpenTherm) as a bool, or None while unknown."""
    from .heating_advice import _either
    flame = _either(client, ("raw_burner_bit", "plus_burner_on"), 0, 1)
    return None if flame is None else bool(flame)


def boiler_code_fault(client):
    """Whether the display code the boiler reports now is a fault on this boiler (display_codes.FAULTS)."""
    from .boiler_fields import INDEX_BY_NAME, printable_text, text_value
    from .display_codes import describe
    cache, now = client.boiler_fields, client.clock()
    for code_name, cause_name in (("display_code", "service_number"), ("plus_display_code", "plus_cause_code")):
        code = cache.reading(INDEX_BY_NAME[code_name], now)
        if not code or not code["usable"] or code["raw"] is None or not printable_text(INDEX_BY_NAME[code_name], code["raw"]):
            continue
        cause = cache.reading(INDEX_BY_NAME[cause_name], now)
        said = describe(text_value(INDEX_BY_NAME[code_name], code["raw"]),
                        cause["raw"] if cause and cause["usable"] else None, cache.display_model)
        if said and said["fault"]:
            return True
    return False


def burner_sample(client, least=None):
    """(modulation %, hot water, flame at 0 %) for the counting, or None while the boiler fields are unknown.

    least (heating_link.burner_least): the lowest flame of an OpenTherm boiler; then the first value is the burner's load
    (burner_load.load_pct) and there is no unknown power at 0 %. None: as before 1.4.14.

    G8: when the boiler gives a flame signal it decides whether the burner burns, not "modulation above 0": a flame
    at a reported 0 % burns at FLAME_FLOOR_PCT (the third value says so); no flame means no burning whatever the
    modulation says. Without a flame signal the modulation decides, as before, except for a boiler that says it does
    nothing: a fault code with heating and hot water both off burns nothing, whatever the modulation it keeps reporting
    (EISEN-KETEL-IN-STORING-1414 B1)."""
    if least is not None:
        from .heating_advice import _either
        hot_water = _either(client, ("dhw_active", "plus_dhw_valve"), 0, 1)
        modulation = _either(client, ("reported_burner_modulation", "plus_burner_modulation"), 0, MODULATION_MAX)
        load = load_pct(boiler_flame(client), modulation, least.pct)
        return None if load is None or hot_water is None else (load, bool(hot_water), False)
    sample = boiler_sample(client)
    if sample is None:
        return None
    flame = boiler_flame(client)
    modulation, hot_water = sample
    if flame is None:
        from .heating_advice import _either
        if (not hot_water and _either(client, ("heating_active", "plus_heating_active"), 0, 1) is False
                and boiler_code_fault(client)):
            return 0, hot_water, False
        return modulation, hot_water, False
    if not flame:
        return 0, hot_water, False
    return (modulation, hot_water, False) if modulation > 0 else (FLAME_FLOOR_PCT, hot_water, True)


def night_savings(hub):
    """{room id: (m³, money or None)} of tonight's night-setback estimate per room (0 when the program is best)."""
    from .heating_link import number
    from .learned_overview import room_model_state
    from .night_advice import TRUSTED, amounts
    result = {}
    for room_id, plan in (hub.warmup.items() if hub is not None and hub.fresh else ()):
        night = plan.get("night") if type(plan.get("night")) is dict else {}
        if night.get("reason") != "estimated":
            continue
        m3 = number(night.get("saving_m3"), 0, 100)
        if m3 is None:
            continue
        if night.get("recommended") in (None, "program"):
            m3 = 0.0
        elif room_model_state(hub.learned.get(room_id)) != TRUSTED:
            continue  # INFO-2B: as the Hub's House page: no amount before the Hub trusts its model of the room
        money = number(night.get("saving_eur"), 0, 1000) if m3 else None
        if m3:
            # The Hub's rounding (gas 0.1 m3, money 0.10); a saving that rounds to nothing counts as none (night_advice.py).
            m3, money, same = amounts({"saving_m3": m3, "saving_eur": money})
            if same:
                m3, money = 0.0, None
        result[room_id] = (m3, money)
    return result


def _count_of(today, kind):
    from .heating_link import _count, _dict
    return _count(_dict(today, kind).get("count")) if type(today) is dict else None


def is_tank(hub):
    """Whether the hot water is a storage tank (heating_link.dhw_tank): no tapping/keeping-warm split then."""
    from .heating_link import dhw_tank
    return dhw_tank(hub)


def hot_water_taps(hub):
    """Today's hot-water taps as the E32 counts them (held over its restarts), or None.

    A tank's taps come from the hot water flow (``tap_flow``, E32 1.4.2), never from ``tapping``; older firmware
    counts none there: None (the day keeps no taps rather than a 0 that is not true)."""
    if hub is None or not hub.fresh or hub.dhw is None:
        return None
    today = hub.dhw_today()
    if is_tank(hub):
        return _count_of(today, "tap_flow") if type((today or {}).get("tap_flow")) is dict else None
    return _count_of(today, "tapping")


def tank_charges(hub):
    """Today's charges of a storage tank as the E32 counts them, or None (no tank, no summary)."""
    if hub is None or not hub.fresh or hub.dhw is None or not is_tank(hub):
        return None
    return _count_of(hub.dhw_today(), "charging")


def dhw_method(hub):
    """How the E32 sorts hot water: storage, flow or dhw_temperature_fall (None without it)."""
    from .heating_link import _text
    dhw = hub.dhw if hub is not None and hub.fresh else None
    return _text(dhw, "method") if dhw is not None else None


def empty_day():
    return {"heating_m3": 0.0, "heating_kwh": 0.0, "hot_water_m3": 0.0, "hot_water_kwh": 0.0,
            "keep_warm_m3": 0.0, "keep_warm_kwh": 0.0, "tapping_m3": 0.0, "tapping_kwh": 0.0,
            "hot_water_burner_kwh": 0.0, "keep_warm_burner_kwh": 0.0, "tapping_burner_kwh": 0.0,
            "other_m3": 0.0, "unseen_s": 0, "unseen_m3": 0.0, "flame_zero_s": 0, "heating_s": 0, "hot_water_s": 0, "keep_warm_s": 0, "tapping_s": 0, "observed_s": 0,
            "meter": False, "estimate": False, "water": False}  # water: the water meter sorted the rounds


def empty_data():
    # last_burn: {"at", "hot_water"} of the last sample while the burner burned (None once it stopped); last_split:
    # {kind: share} of the last meter rise shared out (both 1.4.2, F14; an older release ignores them).
    return {"schema": 1, "created": False, "unit": UNIT_M3, "totals": {kind: 0.0 for kind in SENSOR_KINDS},
            "days": {}, "meter": None, "pending": {kind: 0.0 for kind in KINDS}, "pending_since": None,
            "last_burn": None, "last_split": None, "held": None}


def valid_data(value):
    """The stored data when it is a usable schema 1 document, else None."""
    if type(value) is not dict or value.get("schema") != 1 or value.get("unit") not in (UNIT_M3, UNIT_KWH):
        return None
    totals, days, pending = value.get("totals"), value.get("days"), value.get("pending")
    if type(totals) is not dict or type(days) is not dict or type(pending) is not dict:
        return None
    totals = {kind: _float(totals.get(kind)) for kind in KINDS} | {kind: _float(totals.get(kind, 0.0)) for kind in SUB_KINDS}
    pending = {kind: _float(pending.get(kind)) for kind in KINDS}
    if any(item is None or item < 0 for item in (*totals.values(), *pending.values())):
        return None
    result = empty_data()
    result.update(created=value.get("created") is True, unit=value["unit"], totals=totals, pending=pending,
                  pending_since=_float(value.get("pending_since")))
    burn = value.get("last_burn")
    if type(burn) is dict and _float(burn.get("at")) is not None and type(burn.get("hot_water")) is bool:
        result["last_burn"] = {"at": float(burn["at"]), "hot_water": burn["hot_water"]}
    split = value.get("last_split")
    shares = {kind: _float(split.get(kind)) for kind in KINDS} if type(split) is dict else {}
    if shares and all(v is not None and v >= 0 for v in shares.values()) and sum(shares.values()) > 0:
        result["last_split"] = shares
    kept = value.get("burner_least")  # 1.4.14: only there once the Hub sent it
    if type(kept) is dict and (least := least_of(kept.get("pct"), kept.get("source"))) is not None:
        result["burner_least"] = least._asdict()
    held = value.get("held")  # WP15: gas that waits for an unseen stretch to end
    if type(held) is dict and all(_float(held.get(key)) is not None and _float(held[key]) >= 0 for key in ("m3", "kwh", "at")):
        result["held"] = {key: float(held[key]) for key in ("m3", "kwh", "at")}
    meter = value.get("meter")
    if (type(meter) is dict and type(meter.get("entity")) is str and meter.get("family") in ("m3", "kwh")
            and _float(meter.get("value")) is not None and _float(meter.get("at")) is not None):
        result["meter"] = {"entity": meter["entity"], "family": meter["family"], "value": float(meter["value"]),
                           "at": float(meter["at"])}
    for key, day in days.items():
        try:
            date.fromisoformat(key)
        except (TypeError, ValueError):
            continue
        if type(day) is not dict:
            continue
        clean = empty_day()
        for field, default in clean.items():
            item = day.get(field)
            if type(default) is bool:
                clean[field] = item is True
            elif (number := _float(item)) is not None and number >= 0:
                clean[field] = type(default)(number)
        for count in ("taps", "keep_warm_rounds", "charges", "burner_least"):
            if type(day.get(count)) is int and day[count] >= 0:
                clean[count] = day[count]
        nights = day.get("nights")
        if type(nights) is dict:
            clean["nights"] = {room: [_float(v[0]), _float(v[1])] for room, v in nights.items()
                               if type(room) is str and type(v) is list and len(v) == 2
                               and _float(v[0]) is not None and _float(v[0]) >= 0}
        result["days"][key] = clean
    for key in sorted(result["days"])[:-DAYS_KEPT]:
        del result["days"][key]
    return result


class EnergyUse:
    """Counts the boiler's gas for heating and for hot water; owns the two sensors and their store."""

    def __init__(self, hass, entry, hub, connection, clock=time.time, local_date=None, store=None):
        self.hass, self.entry, self.hub, self.connection, self.clock = hass, entry, hub, connection, clock
        self._local_date = local_date
        self.store = store if store is not None else Store(hass, STORE_VERSION,
                                                           f"{DOMAIN}.energy_use.{entry.entry_id}")
        self.data = empty_data()
        self.sensors = []
        self._add = None
        self._previous = None  # (time, modulation %, hot water, kW) of the last usable sample
        self._written = None
        self._dirty = False
        self._save_waits = False  # a write was asked for and Home Assistant has not made it yet
        self._episode = None  # the open hot-water episode: [burner kWh, burner seconds]
        self._closed = []  # closed episodes waiting for the E32's count: (closed at, kWh, seconds)
        self._credits = []  # (time, kind): E32 counts that arrived before Home Assistant saw the episode close
        self._seen = None  # the E32's carried counts per kind at the last look
        self._water = None  # the water meter's last reading: (time, "flow"/"total", value)
        self._water_since = None  # since when its readings are usable without a break
        self._wet = []  # (from, to): water flowed (the last hour)
        self._burn_before_start = None  # the stored last_burn of the run before this one (F14), until the first rise
        # G1/G2: what was seen of the burner since the meter last changed, and the unseen stretches' edges.
        self._tick_at = None  # the time of the previous tick
        self._known = None  # "burn" or "off": the last known sample
        self._stretch = None  # while the burner is not seen: [the state before it]
        self._closed_bounded = None  # how the last stretch ended: between two samples that saw the burner off, or not
        self._last_burn_at = None  # the last sample that saw the burner burn: its time and hot-water flag
        self._last_burn_hw = None
        self._interval = self._new_interval()

    @staticmethod
    def _new_interval():
        return {"off": 0.0, "unseen": 0.0, "unbounded": False}

    def _take_interval(self):
        taken, self._interval = self._interval, self._new_interval()
        return taken

    # -- time ------------------------------------------------------------------

    def today(self, now=None):
        now = self.clock() if now is None else now
        if self._local_date is not None:
            return self._local_date(now)
        from homeassistant.util import dt as dt_util
        return dt_util.as_local(datetime.fromtimestamp(now, timezone.utc)).date()

    def day(self, now=None):
        days = self.data["days"]
        key = self.today(now).isoformat()
        if key not in days:
            days[key] = empty_day()
            for old in sorted(days)[:-DAYS_KEPT]:
                del days[old]
        return days[key]

    # -- what is configured ---------------------------------------------------

    @property
    def options(self):
        return energy_options(self.entry)

    @property
    def unit(self):
        return self.data["unit"]

    @property
    def method(self):
        return "gas_meter" if self.options.get(CONF_GAS_METER) else "estimate"

    def power(self):
        header = self.hub.learned_header if self.hub is not None and self.hub.fresh else None
        return boiler_power(self.options, header)

    # -- the lowest flame of an OpenTherm boiler (1.4.14) --------------------------

    @property
    def least(self):
        from .heating_link import burner_least
        return burner_least(self.hub)

    def _keep_least(self):
        """The store follows what the Hub sent last (heating_link.HeatingHub.least_kept); nothing for an EMS Hub."""
        from .heating_link import forget_burner_least
        if self.hub is None:
            return
        forget_burner_least(self.hub)
        kept = getattr(self.hub, "least_kept", None)
        if (kept._asdict() if kept is not None else None) == self.data.get("burner_least"):
            return
        if kept is not None:
            self.data["burner_least"] = kept._asdict()
        else:
            self.data.pop("burner_least", None)
        self._dirty = True

    def _note_way(self, day):
        """Which lowest flame this day's estimate counted with (``burner_least``; no key: modulation x power). 0: a day
        with two ways. The weekly summary compares two weeks only when they were counted the same way."""
        least, way = self.least, day.get("burner_least")
        if least is None:
            if way is not None:
                day["burner_least"] = 0
        elif way is None:
            day["burner_least"] = 0 if day["estimate"] else least.pct
        elif way and abs(way - least.pct) >= CHANGED_PCT:
            day["burner_least"] = 0

    # -- counting ----------------------------------------------------------------

    def _add_gas(self, kind, m3, kwh, method, now):
        if m3 <= 0 and kwh <= 0:
            return
        self.data["totals"][kind] += kwh if self.unit == UNIT_KWH else m3
        day = self.day(now)
        day[f"{kind}_m3"] += m3
        day[f"{kind}_kwh"] += kwh
        day["meter" if method == "gas_meter" else "estimate"] = True
        self._dirty = True

    def _set_unit(self, unit):
        """The meter's unit family changed: convert the totals once (Home Assistant then asks to fix the statistics)."""
        if unit == self.unit:
            return
        calorific = kwh_per_m3(self.options)
        factor = calorific if unit == UNIT_KWH else 1 / calorific
        self.data["totals"] = {kind: value * factor for kind, value in self.data["totals"].items()}
        self.data["unit"] = unit
        self._dirty = True

    def _flush_pending(self, now):
        """Count what waits for the meter as an estimate (a broken meter, or no meter any more)."""
        calorific = kwh_per_m3(self.options)
        if any(self.data["pending"].values()):
            self._note_way(self.day(now))
        for kind in KINDS:
            kwh = self.data["pending"][kind]
            self._add_gas(kind, kwh / calorific, kwh, "estimate", now)
        self.data["pending"] = {kind: 0.0 for kind in KINDS}
        self.data["pending_since"] = None

    def _integrate(self, now, sample):
        """Count the previous sample's burner power over the time since then."""
        previous = self._previous
        if sample is not None:
            kw, _ = self.power()
            self._previous = (now, sample[0], sample[1], kw, sample[2])
            # Kept in the store without a save of its own: the next save (or the one at unload) takes it along.
            self.data["last_burn"] = {"at": now, "hot_water": bool(sample[1])} if sample[0] > 0 else None
        else:
            self._previous = None
        self._observe(now, previous, sample)
        if previous is None:
            return
        at, modulation, hot_water, kw, flame_zero = previous
        if hot_water and self._episode is None:
            self._episode = [0.0, 0, at]
        if self._episode is not None and not (sample is not None and sample[1]):
            self._closed.append((now, *self._episode))  # the hot water ended (or the boiler went quiet)
            self._episode = None
        seconds = now - at
        if not 0 < seconds <= MAX_STEP_SECONDS:
            return
        kind = "hot_water" if hot_water else "heating"
        day = self.day(now)
        day["observed_s"] += round(seconds)
        if modulation <= 0:
            self._dirty = True
            return
        day[f"{kind}_s"] += round(seconds)
        if flame_zero:
            day["flame_zero_s"] += round(seconds)
            if self.method != "gas_meter":  # G8: the power at 0 % is not known: the time counts, no gas is guessed
                self._dirty = True
                return
        kwh = modulation / 100 * kw * seconds / 3600
        if hot_water:
            day["hot_water_burner_kwh"] += kwh
            if self._episode is not None:
                self._episode[0] += kwh
                self._episode[1] += round(seconds)
            elif self._closed:  # the last step of an episode that just closed
                when, ekwh, es, start = self._closed[-1]
                self._closed[-1] = (when, ekwh + kwh, es + round(seconds), start)
        if self.method == "gas_meter":
            if self.data["pending_since"] is None:
                self.data["pending_since"] = at
            self.data["pending"][kind] += kwh
            self._dirty = True
        else:
            self._note_way(day)
            self._add_gas(kind, kwh / kwh_per_m3(self.options), kwh, "estimate", now)

    def _observe(self, now, previous, sample):
        """G1/G2: per step, was the burner seen? The unseen time, and whether each unseen stretch lies between two
        samples that saw the burner off."""
        last, self._tick_at = self._tick_at, now
        if last is not None and now > last:
            seconds = now - last
            if previous is not None and seconds <= MAX_STEP_SECONDS:
                if self._stretch is not None:  # the stretch ends with a sample that was seen
                    self._closed_bounded = self._stretch[0] == "off" and previous[1] <= 0
                    if not self._closed_bounded:
                        self._interval["unbounded"] = True
                    self._stretch = None
                if previous[1] <= 0:
                    self._interval["off"] += seconds
            else:
                self._interval["unseen"] += seconds
                self.day(now)["unseen_s"] += round(seconds)
                if self._stretch is None:
                    self._stretch = [self._known]
                    self._closed_bounded = None
        if sample is not None:
            self._known = "burn" if sample[0] > 0 else "off"
            if sample[0] > 0:
                self._last_burn_at, self._last_burn_hw = now, bool(sample[1])

    def _follow_meter(self, now):
        """Share each real meter increase out between heating and hot water."""
        options = self.options
        entity = options.get(CONF_GAS_METER)
        if not entity:
            if self.data["meter"] is not None or any(self.data["pending"].values()):
                self._flush_pending(now)
                self.data["meter"] = None
                self._dirty = True
            return
        reading = meter_reading(self.hass.states.get(entity), options)
        pending = self.data["pending"]
        since = self.data["pending_since"]
        if since is not None and now - since > METER_STALE_SECONDS:
            self._flush_pending(now)
            self.data["meter"] = None  # start afresh: the stretch just estimated is not counted twice
        if reading is None:
            return
        m3, kwh, family = reading
        self._set_unit(UNIT_KWH if family == "kwh" else UNIT_M3)
        value = kwh if family == "kwh" else m3
        meter = self.data["meter"]
        if meter is None or meter["entity"] != entity or meter["family"] != family or value < meter["value"]:
            if meter is not None and meter["entity"] != entity:
                self._flush_pending(now)
            self.data["meter"] = {"entity": entity, "family": family, "value": value, "at": now}
            self._take_interval()
            self._dirty = True
            return
        if value == meter["value"]:
            return
        calorific = kwh_per_m3(options)
        delta = value - meter["value"]
        delta_m3, delta_kwh = (delta / calorific, delta) if family == "kwh" else (delta, delta * calorific)
        hours = max(0.0, now - meter["at"]) / 3600
        self.data["meter"] = {"entity": entity, "family": family, "value": value, "at": now}
        self._dirty = True
        seen = self._take_interval()
        if delta_m3 > max(METER_JUMP_M3, hours * METER_JUMP_M3_PER_HOUR):
            return  # a replaced or reset meter: no gas counted for the jump
        total = sum(pending.values())
        burn, self._burn_before_start = self._burn_before_start, None
        if total > 0:
            shares = {kind: pending[kind] / total for kind in KINDS}
            self.data["last_split"] = shares
        elif (shares := self._unseen_share(now, seen)) is HOLD:
            held = self.data["held"] or {"m3": 0.0, "kwh": 0.0, "at": now}
            self.data["held"] = {"m3": held["m3"] + delta_m3, "kwh": held["kwh"] + delta_kwh, "at": held["at"]}
            shares = False
        elif shares is not None:
            # G2: the boiler was not seen for a good part of this time: shared like the boiler last burned.
            self.day(now)["unseen_m3"] += delta_m3
        elif burn is not None and 0 <= now - burn["at"] <= RESTART_SHARE_SECONDS:
            # The first rise after a Home Assistant restart, nothing counted since, while the boiler was burning at
            # the last sample before the restart: the boiler's gas, shared like the last known split (F14).
            shares = self.data.get("last_split") or {kind: float((kind == "hot_water") == burn["hot_water"])
                                                     for kind in KINDS}
        else:
            shares = None
        if shares is None:
            self.day(now)["other_m3"] += delta_m3  # the burner was off: another appliance
        elif shares is False:
            pass  # held, see _release_held
        else:
            for kind in KINDS:
                share = shares[kind]
                self._add_gas(kind, delta_m3 * share, delta_kwh * share, "gas_meter", now)
        self.data["pending"] = {kind: 0.0 for kind in KINDS}
        self.data["pending_since"] = None

    def _unseen_share(self, now, seen):
        """G1/G2: what to do with gas that rose while nothing was seen burning and the boiler was not seen for more
        than UNSEEN_SHARE_MAX of the time: {kind: share} (shared like the boiler last burned), HOLD (the unseen stretch
        began after a sample that saw the burner off and has not ended: the gas waits to see whether it ends with one
        that saw it off too), or None ("other": every unseen stretch lies between two samples that saw it off, or
        there is nothing to go by: no burning seen within the last hour)."""
        total = seen["off"] + seen["unseen"]
        if seen["unseen"] <= 0 or seen["unseen"] <= UNSEEN_SHARE_MAX * total:
            return None
        if self._stretch is not None:  # a stretch that has not ended
            if self._stretch[0] == "off":
                if self._previous is None:
                    return HOLD
                if self._previous[1] <= 0:  # the sample of now saw it off: that stretch is bounded
                    return None if not seen["unbounded"] else self._last_shares(now)
            return self._last_shares(now)
        return self._last_shares(now) if seen["unbounded"] else None

    def _last_shares(self, now):
        """{kind: share} as the boiler last burned (the last split, else the last burning sample's hot-water flag),
        when it burned within the last hour; else None."""
        if self._last_burn_at is None or not 0 <= now - self._last_burn_at <= RESTART_SHARE_SECONDS:
            return None
        return self.data.get("last_split") or {kind: float((kind == "hot_water") == self._last_burn_hw)
                                               for kind in KINDS}

    def _release_held(self, now):
        """Gas that waited for an unseen stretch to end: another appliance's when the stretch ended between two
        samples that saw the burner off, or when it did not end within the hour; else shared like the boiler last
        burned (G2)."""
        held = self.data["held"]
        if held is None or (self._stretch is not None and now - held["at"] <= RESTART_SHARE_SECONDS):
            return
        self.data["held"] = None
        self._dirty = True
        shares = None if self._closed_bounded or self._stretch is not None else self._last_shares(now)
        if shares is None:
            self.day(now)["other_m3"] += held["m3"]
            return
        self.day(now)["unseen_m3"] += held["m3"]
        for kind in KINDS:
            self._add_gas(kind, held["m3"] * shares[kind], held["kwh"] * shares[kind], "gas_meter", now)

    def _follow_water(self, now):
        """When water flowed: a flow above zero, or a meter reading that went up since the last look."""
        entity = self.options.get(CONF_WATER_METER)
        reading = water_reading(self.hass.states.get(entity)) if entity else None
        last, self._water = self._water, (now, *reading) if reading is not None else None
        if reading is None:
            self._water_since = None
            return
        if self._water_since is None or last is None or last[1] != reading[0]:
            self._water_since = now
        if reading[0] == "flow" and reading[1] > 0:
            self._wet.append((last[0] if last is not None and last[1] == "flow" else now, now))
        elif reading[0] == "total" and last is not None and last[1] == "total" and reading[1] > last[2]:
            self._wet.append((last[0], now))
        self._wet = [item for item in self._wet if now - item[1] <= 3600]

    def _sort_by_water(self, now):
        """With a water meter: a closed round with water flowing around it is tapping, one without keeping warm."""
        day = self.day(now)
        while self._closed and now >= self._closed[0][0] + WATER_AFTER_SECONDS:
            closed_at, kwh, seconds, start = self._closed.pop(0)
            since = self._water_since
            if since is None or since > start - WATER_BEFORE_SECONDS:
                continue  # no reading all along: hot water only
            wet = any(a <= closed_at + WATER_AFTER_SECONDS and b >= start - WATER_BEFORE_SECONDS for a, b in self._wet)
            kind = TAPPING if wet else KEEP_WARM
            if not day["water"]:  # from now on today's rounds are the water meter's
                day["water"], day["taps"], day["keep_warm_rounds"] = True, 0, 0
            day["taps" if wet else "keep_warm_rounds"] += 1
            day[f"{kind}_burner_kwh"] += kwh
            day[f"{kind}_s"] += seconds
            self._dirty = True

    def _sort_episodes(self, now):
        """Match closed hot-water episodes with the E32's new counts; keep-warm ones count as keeping warm.

        A storage tank has no split (G4): its episodes stay in hot water, also with a water meter."""
        if is_tank(self.hub):
            self._closed, self._credits, self._seen = [], [], None
            return
        if self.options.get(CONF_WATER_METER):
            self._credits, self._seen = [], None
            self._sort_by_water(now)
            return
        today = self.hub.dhw_today() if self.hub is not None and self.hub.fresh and self.hub.dhw is not None else None
        if today is None:
            self._closed = [item for item in self._closed if now - item[0] <= EPISODE_MATCH_SECONDS]
            return
        counts = {kind: (today.get(kind) or {}).get("count") for kind in ("tapping", "keep_warm", "charging", "unknown")}
        counts = {kind: value for kind, value in counts.items() if type(value) is int and value >= 0}
        if self._seen is not None:
            for kind, value in counts.items():
                self._credits += [(now, kind)] * max(0, value - self._seen.get(kind, value))
        self._seen = counts
        day = self.day(now)
        while self._closed and self._credits:
            _, kwh, seconds, _ = self._closed.pop(0)
            kind = self._credits.pop(0)[1]
            if kind in SUB_KINDS:  # unsorted episodes (and 1.4.1's charging) stay in hot water only
                day[f"{kind}_burner_kwh"] += kwh
                day[f"{kind}_s"] += seconds
                self._dirty = True
        self._closed = [item for item in self._closed if now - item[0] <= EPISODE_MATCH_SECONDS]
        # A count without an episode Home Assistant saw (shorter than one sample) is dropped in time too.
        self._credits = [item for item in self._credits if now - item[0] <= EPISODE_MATCH_SECONDS][-8:]
        rounds = _count_of(today, KEEP_WARM)
        if rounds is not None and not day["water"] and rounds > day.get("keep_warm_rounds", -1):
            day["keep_warm_rounds"] = rounds
            self._dirty = True

    def _share_parts(self, now):
        """Tapping's and keeping warm's part of today's hot-water gas, from the burner's energy in their episodes.

        Each part only grows (total_increasing), and together they never pass hot water."""
        day = self.day(now)
        burner = day["hot_water_burner_kwh"]
        if burner <= 0:
            return
        for kind in SUB_KINDS:
            if day[f"{kind}_burner_kwh"] <= 0:
                continue
            share = min(1.0, day[f"{kind}_burner_kwh"] / burner)
            add_m3 = max(0.0, day["hot_water_m3"] * share - day[f"{kind}_m3"])
            add_kwh = max(0.0, day["hot_water_kwh"] * share - day[f"{kind}_kwh"])
            if add_m3 <= 0 and add_kwh <= 0:
                continue
            day[f"{kind}_m3"] += add_m3
            day[f"{kind}_kwh"] += add_kwh
            room = self.data["totals"]["hot_water"] - sum(self.data["totals"][k] for k in SUB_KINDS)
            self.data["totals"][kind] += max(0.0, min(add_kwh if self.unit == UNIT_KWH else add_m3, room))
            self._dirty = True

    def _note_day(self, now):
        day = self.day(now)
        taps = hot_water_taps(self.hub)
        if taps is not None and not day["water"] and taps > day.get("taps", -1):
            day["taps"] = taps
            self._dirty = True
        charges = tank_charges(self.hub)
        if charges is not None and charges > day.get("charges", -1):
            day["charges"] = charges
            self._dirty = True
        nights = night_savings(self.hub)
        if nights:
            stored = day.setdefault("nights", {})
            for room_id, (m3, money) in nights.items():
                if stored.get(room_id) != [m3, money]:
                    stored[room_id] = [m3, money]
                    self._dirty = True

    @callback
    def tick(self, _now=None):
        now = self.clock()
        self._keep_least()
        sample = burner_sample(getattr(self.connection, "client", None), self.least)
        self._integrate(now, sample)
        self._follow_meter(now)
        self._release_held(now)
        self._follow_water(now)
        self._sort_episodes(now)
        self._share_parts(now)
        self._note_day(now)
        if sample is not None and not self.data["created"]:
            self.data["created"] = True
            self._dirty = True
            self._create_sensors()
        elif self.data["created"]:
            self._create_sensors()  # the tapping and keep-warm sensors once the E32 sorts its hot water
        if self._dirty:
            self._dirty = False
            if not self._save_waits:
                self._save_waits = True
                self.store.async_delay_save(self._data_to_write, SAVE_DELAY_SECONDS)
            if self._written is None or now - self._written >= WRITE_SECONDS:
                self._write(now)

    def _data_to_write(self):
        """The data Home Assistant writes, at the moment it writes."""
        self._save_waits = False
        return self.data

    def _write(self, now):
        self._written = now
        for sensor in self.sensors:
            if sensor.added:  # never a removed or disabled sensor (it keeps its hass)
                sensor.async_write_ha_state()

    @callback
    def _create_sensors(self):
        if self._add is None:
            return
        have = {sensor.kind for sensor in self.sensors}
        wanted = list(KINDS) + (list(SUB_KINDS) if any(self.data["totals"][k] > 0 for k in SUB_KINDS) or (
            self.hub is not None and self.hub.fresh and self.hub.dhw is not None) or self.options.get(CONF_WATER_METER) else [])
        new = [GasUseSensor(self, kind) for kind in wanted if kind not in have and self._fits(kind)]
        if new:
            self.sensors += new
            self._add(new)

    def _fits(self, kind):
        """Heating and hot water always; tapping and keeping warm not on a storage tank (heating_link.DhwTankWatch
        removes their records once the tank is decided: a record still there, a customised one, keeps its entity),
        and without the E32's hot-water summary only on a decided boiler without a tank or with a water meter."""
        if kind in KINDS or self.hub is None:
            return True
        from .heating_link import dhw_entity_wanted, entity_was_there, is_opentherm, link_pending
        if entity_was_there(self.hub, f"hub_{kind}_gas"):
            return True
        if link_pending(self.hub):
            return False   # 1.4.11: the Hub's link is not known yet (see heating_link.LINK_WAIT_S)
        if is_opentherm(self.hub) and self.options.get(CONF_WATER_METER):
            return self.hub.dhw_tank is not True   # a water meter sorts the rounds itself (1.4.11: unchanged on OpenTherm)
        if self.hub.fresh and self.hub.dhw is not None:
            return dhw_entity_wanted(self.hub, f"hub_{kind}_gas")
        return self.hub.dhw_tank is not True and not is_opentherm(self.hub)

    # -- reading back ---------------------------------------------------------------

    def window(self, end, days):
        """The day records of ``days`` calendar days ending with ``end`` (missing days left out)."""
        keys = {date.fromordinal(end.toordinal() - i).isoformat() for i in range(days)}
        return [day for key, day in self.data["days"].items() if key in keys]

    def attributes(self, kind):
        today = self.today()
        days = self.window(today, 7)
        current = {**empty_day(), **self.data["days"].get(today.isoformat(), {})}
        days = [{**empty_day(), **day} for day in days]
        boiler = sum(day["heating_m3"] + day["hot_water_m3"] for day in days)
        mine = sum(day[f"{kind}_m3"] for day in days)
        in_kwh = self.unit == UNIT_KWH
        key = f"{kind}_kwh" if in_kwh else f"{kind}_m3"
        _, known = self.power()
        method = self.method
        result = {"method": method, "estimate": method == "estimate",
                  "rough": method == "estimate" and not known,
                  "today": _round(current[key], 3), "last_7_days": _round(sum(day[key] for day in days), 3),
                  "today_kwh": _round(current[f"{kind}_kwh"], 2),
                  "last_7_days_kwh": _round(sum(day[f"{kind}_kwh"] for day in days), 2),
                  "share_last_7_days": _round(100 * mine / boiler, 0) if boiler > 0 else None,
                  "burner_hours_last_7_days": _round(sum(day[f"{kind}_s"] for day in days) / 3600, 1)}
        if (least := self.least) is not None:  # 1.4.14: an OpenTherm boiler, what the count goes by and how sure it is
            rough = method == "estimate" and is_rough(least)
            result.update(burner_least_pct=least.pct, burner_least_source=least.source, burner_least_rough=rough,
                          rough=result["rough"] or rough, kwh_per_m3=kwh_per_m3(self.options))
        if kind in KINDS:  # G4: the gas meter's rise that was no boiler gas (a hob, a gas fire); not without a meter
            other = current["other_m3"] * (kwh_per_m3(self.options) if in_kwh else 1)
            result["other_today"] = _round(other, 3 if not in_kwh else 2) if method == "gas_meter" else None
        if kind in ("hot_water",) + SUB_KINDS:
            unit = "kwh" if in_kwh else "m3"
            tank = is_tank(self.hub)
            water = bool(self.options.get(CONF_WATER_METER)) and not tank
            from .heating_link import is_opentherm
            if water or not is_opentherm(self.hub):  # an OpenTherm Hub names no method (1.4.11)
                result["dhw_method"] = "water_meter" if water else dhw_method(self.hub)
            if tank and kind == "hot_water":  # a tank: no split, its taps and charges instead
                result["taps_today"] = current.get("taps")
                result["charges_today"] = current.get("charges")
            else:
                result["tapping_today"] = _round(current[f"tapping_{unit}"], 3)
                result["keep_warm_today"] = _round(current[f"keep_warm_{unit}"], 3)
        if kind in SUB_KINDS:
            hot = sum(day["hot_water_m3"] for day in days)
            count = "keep_warm_rounds" if kind == KEEP_WARM else "taps"
            result["share_of_hot_water_last_7_days"] = _round(100 * mine / hot, 0) if hot > 0 else None
            result["rounds_today"] = current.get(count)
            result["burner_minutes_today"] = _round(current[f"{kind}_s"] / 60, 0)
            # One line per day: rounds, burner minutes and gas (the last 15 days).
            result["days"] = {key: {"rounds": day.get(count), "burner_minutes": _round(day.get(f"{kind}_s", 0) / 60, 0),
                                    "gas": _round(day.get(f"{kind}_{unit}", 0.0), 3)}
                              for key, day in sorted(self.data["days"].items())}
        return result

    def diagnostics(self):
        days = {key: {field: (_round(value, 3) if type(value) is float else value)
                      for field, value in day.items() if field != "nights"}
                for key, day in sorted(self.data["days"].items())}
        kw, known = self.power()
        least = self.least
        return {**({"burner_least": least._asdict()} if least is not None else {}),
                "created": self.data["created"], "method": self.method, "unit": self.unit,
                "totals": {kind: _round(value, 3) for kind, value in self.data["totals"].items()},
                "pending_kwh": {kind: _round(value, 3) for kind, value in self.data["pending"].items()},
                "held_m3": _round(self.data["held"]["m3"], 3) if self.data["held"] else 0,
                "meter_seen": self.data["meter"] is not None, "boiler_kw": kw, "boiler_kw_known": known,
                "boiler_sample": boiler_sample(getattr(self.connection, "client", None)) is not None,
                "days": days}

    # -- life cycle -----------------------------------------------------------

    async def async_start(self, add_entities):
        self._add = add_entities
        stored = valid_data(await self.store.async_load())
        if stored is not None:
            self.data = stored
        kept = self.data.get("burner_least")
        if kept is not None and self.hub is not None and getattr(self.hub, "least_kept", None) is None:
            self.hub.least_kept = least_of(kept["pct"], kept["source"])  # a message that came first wins
        self._burn_before_start = self.data.get("last_burn")
        if self.data["created"]:
            self._create_sensors()
        self.entry.async_on_unload(async_track_time_interval(self.hass, self.tick,
                                                             timedelta(seconds=SAMPLE_SECONDS)))
        self.entry.async_on_unload(self.stop)

    def stop(self):
        """Save now; Home Assistant awaits the returned save before the entry is set up again (a reload)."""
        return self.store.async_save(self.data)


class GasUseSensor(RestoreEntity, SensorEntity):
    """The boiler's gas for heating or for hot water since counting began (total_increasing)."""

    _attr_should_poll = False
    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    # The day and week figures change with every count; the history keeps the total.
    _unrecorded_attributes = frozenset({"today", "last_7_days", "today_kwh", "last_7_days_kwh",
                                        "share_last_7_days", "burner_hours_last_7_days", "other_today", "tapping_today",
                                        "keep_warm_today", "share_of_hot_water_last_7_days", "rounds_today",
                                        "burner_minutes_today", "days", "taps_today", "charges_today"})

    def __init__(self, use, kind):
        self.use, self.kind = use, kind
        self.added = False  # in Home Assistant now (added, not removed or disabled)
        prefix = use.hub.prefix
        self._attr_unique_id = f"{prefix}_hub_{kind}_gas"  # hub_heating_gas / hub_hot_water_gas: unchanged
        self._attr_translation_key = f"{kind}_gas"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, prefix)})

    @property
    def native_unit_of_measurement(self):
        return self.use.unit

    @property
    def device_class(self):
        return SensorDeviceClass.ENERGY if self.use.unit == UNIT_KWH else SensorDeviceClass.GAS

    @property
    def suggested_display_precision(self):
        return 1 if self.use.unit == UNIT_KWH else 2

    @property
    def native_value(self):
        return _round(self.use.data["totals"][self.kind], 3)

    @property
    def extra_state_attributes(self):
        return self.use.attributes(self.kind)

    async def async_added_to_hass(self):
        """A total never goes down (Home Assistant would count a decrease as a new meter): at least the last state."""
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        value = _float(last.state) if last is not None else None
        if (value is not None and last.attributes.get("unit_of_measurement") == self.use.unit
                and value > self.use.data["totals"][self.kind]):
            self.use.data["totals"][self.kind] = value
        self.added = True

    async def async_will_remove_from_hass(self):
        self.added = False
        await super().async_will_remove_from_hass()


async def async_setup_energy_use(hass, entry, async_add_entities, options, hub, connection):
    """Product entries: count the gas; the sensors appear once the boiler reports its modulation (keeping warm
    once the E32 sorts its hot water)."""
    use = EnergyUse(hass, entry, hub, connection)
    hass.data[DOMAIN][entry.entry_id]["energy_use"] = use
    await use.async_start(lambda entities: async_add_entities(entities, **options))
    return use
