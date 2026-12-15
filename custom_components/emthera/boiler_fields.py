"""Immutable boiler.fields.v1 IDs; source values are read-only, never control evidence."""
import json
import math
import re

CAPABILITY = "boiler.fields.v1"
MAX_BYTES = 2048
PER_GROUP = 10
GROUPS = 7
# The source TTL of a setting the boiler reports only on request (0x16 heating, 0x33 hot water; the E32 reads 0x16
# at boot and every 6 hours): none. Its last value is shown until the E32 reports a new one, and its sensor says when
# it was read (the owner, 4 Nov 2026: show what is read only at start-up or once, with a remark). The firmware marks
# the same fields (src/EMS/ClassicBoilerMonitor.h; test_boiler_fields keeps the two catalogs equal).
REQUEST_ONLY = None
# name, unit, raw divisor, original source TTL ms, telegram type
FIELDS = (
    ('reported_selected_flow_temperature', 'degC', 100, 30000, 24),
    ('measured_flow_temperature', 'degC', 100, 30000, 24),
    ('measured_return_temperature', 'degC', 100, 30000, 24),
    ('outdoor_temperature', 'degC', 100, 180000, 25),
    ('reported_burner_modulation', '%', 1, 30000, 24),
    ('reported_requested_power_limit', '%', 1, 30000, 24),
    ('pressure', 'bar', 10, 30000, 24),
    ('raw_burner_bit', 'bool', 1, 30000, 24),
    ('raw_pump_bit', 'bool', 1, 30000, 24),
    ('raw_fan_bit', 'bool', 1, 30000, 24),
    ('raw_boiler_state', 'bits', 1, 30000, 24),
    ('heating_active', 'bool', 1, 30000, 24),
    ('dhw_active', 'bool', 1, 30000, 24),
    ('selected_dhw_temperature', 'degC', 100, REQUEST_ONLY, 51),
    ('measured_dhw_temperature', 'degC', 100, 30000, 52),
    ('dhw_flow', 'L/min', 10, 30000, 52),
    ('heating_enabled', 'bool', 1, REQUEST_ONLY, 22),
    ('dhw_enabled', 'bool', 1, REQUEST_ONLY, 51),
    ('reported_burner_starts', 'starts', 1, 180000, 25),
    ('reported_burner_runtime', 'min', 1, 180000, 25),
    ('reported_heating_runtime', 'min', 1, 180000, 25),
    ('reported_heating_starts', 'starts', 1, 180000, 25),
    ('reported_dhw_runtime', 'min', 1, 30000, 52),
    ('reported_dhw_starts', 'starts', 1, 30000, 52),
    ('display_code', 'text', 1, 30000, 24),
    ('service_number', 'code', 1, 30000, 24),
    ('maximum_burner_power', '%', 1, REQUEST_ONLY, 22),
    ('pump_run_on', 'min', 1, REQUEST_ONLY, 22),
    ('configured_heating_temperature', 'degC', 100, REQUEST_ONLY, 22),
    ('reported_dhw_target', 'degC', 100, 30000, 52),
    ('storage_temperature_1', 'degC', 100, 30000, 24),
    ('storage_temperature_2', 'degC', 100, 30000, 24),
    ('ionisation_current', 'uA', 10, 30000, 24),
    ('raw_second_burner_bit', 'bool', 1, 30000, 24),
    ('raw_ignition_bit', 'bool', 1, 30000, 24),
    ('raw_oil_preheat_bit', 'bool', 1, 30000, 24),
    ('raw_dhw_valve_bit', 'bool', 1, 30000, 24),
    ('raw_dhw_circulation_bit', 'bool', 1, 30000, 24),
    ('boiler_temperature', 'degC', 100, 180000, 25),
    ('exhaust_temperature', 'degC', 100, 180000, 25),
    ('hydraulic_switch_temperature', 'degC', 100, 180000, 25),
    ('reported_heating_pump_modulation', '%', 1, 180000, 25),
    ('reported_second_burner_runtime', 'min', 1, 180000, 25),
    ('heating_hysteresis_off', 'K', 1, REQUEST_ONLY, 22),
    ('heating_hysteresis_on', 'K', 1, REQUEST_ONLY, 22),
    ('minimum_burner_period', 'min', 1, REQUEST_ONLY, 22),
    ('pump_modulation_maximum', '%', 1, REQUEST_ONLY, 22),
    ('pump_modulation_minimum', '%', 1, REQUEST_ONLY, 22),
    ('configured_pump_mode', 'code', 1, REQUEST_ONLY, 22),
    ('secondary_heating_hysteresis_off', 'K', 1, REQUEST_ONLY, 22),
    ('secondary_heating_hysteresis_on', 'K', 1, REQUEST_ONLY, 22),
    ('pump_start_temperature', 'degC', 100, REQUEST_ONLY, 22),
    ('dhw_hysteresis_on', 'K', 1, REQUEST_ONLY, 51),
    ('dhw_charge_optimisation_enabled', 'bool', 1, REQUEST_ONLY, 51),
    ('dhw_flow_temperature_offset', 'K', 1, REQUEST_ONLY, 51),
    ('dhw_circulation_enabled', 'bool', 1, REQUEST_ONLY, 51),
    ('configured_dhw_circulation_mode', 'code', 1, REQUEST_ONLY, 51),
    ('dhw_disinfection_temperature', 'degC', 100, REQUEST_ONLY, 51),
    ('configured_dhw_charge_type', 'code', 1, REQUEST_ONLY, 51),
    ('configured_dhw_comfort_mode', 'code', 1, REQUEST_ONLY, 51),
    ('secondary_dhw_temperature', 'degC', 100, 30000, 52),
    ('solar_dhw_temperature', 'degC', 100, 30000, 52),
    ('reported_dhw_type', 'code', 1, 30000, 52),
    ('raw_dhw_one_time_bit', 'bool', 1, 30000, 52),
    ('raw_dhw_disinfection_bit', 'bool', 1, 30000, 52),
    ('raw_dhw_charging_bit', 'bool', 1, 30000, 52),
    ('raw_dhw_recharging_bit', 'bool', 1, 30000, 52),
    ('raw_dhw_temperature_ok_bit', 'bool', 1, 30000, 52),
    ('raw_dhw_active_bit', 'bool', 1, 30000, 52),
)

QUALITIES = (0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0, 2, 2, 0, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1)
LIMITS = ((-6000, 13000), (-6000, 13000), (-6000, 13000), (-6000, 13000), (0, 100), (0, 100), (0, 254), (0, 1), (0, 1), (0, 1), (0, 255), (0, 1), (0, 1), (-6000, 13000), (-6000, 13000), (0, 254), (0, 1), (0, 1), (0, 16777214), (0, 16777214), (0, 16777214), (0, 16777214), (0, 16777214), (0, 16777214), (0, 65535), (0, 65534), (0, 100), (0, 16777214), (-6000, 13000), (-6000, 13000), (-6000, 13000), (-6000, 13000), (0, 65534), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (-6000, 13000), (-6000, 50000), (-6000, 13000), (0, 100), (0, 16777214), (-128, 254), (-128, 254), (0, 16777214), (0, 100), (0, 100), (0, 65534), (-128, 254), (-128, 254), (-6000, 13000), (-128, 254), (0, 1), (-128, 254), (0, 1), (0, 65534), (-6000, 13000), (0, 65534), (0, 65534), (-6000, 13000), (-6000, 13000), (0, 65534), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1))

# BEGIN GENERATED CATALOG FIELDS (scripts/generate_ems_fields.py)
# name, unit, raw divisor, source TTL ms (REQUEST_ONLY: sent only when asked, kept until a new
# report), telegram types, raw minimum, raw maximum
CATALOG_FIELDS = (
    ('thermostat_requested_flow_temperature', 'degC', 1, 180000, (26,), 0, 100),
    ('thermostat_requested_burner_power', '%', 1, 180000, (26,), 0, 100),
    ('thermostat_requested_pump_modulation', '%', 1, 180000, (26,), 0, 100),
    ('maintenance_message', 'code', 1, 600000, (28,), 0, 254),
    ('thermostat_setpoint', 'degC', 2, 180000, (177, 145, 174, 65, 62), 0, 70),
    ('thermostat_room_temperature', 'degC', 10, 180000, (177, 145, 174, 65, 62, 677), -300, 600),
    ('thermostat_target_flow_temperature', 'degC', 1, 180000, (62, 677), 0, 100),
    ('plus_selected_flow_temperature', 'degC', 1, 180000, (228,), 0, 100),
    ('plus_flow_temperature', 'degC', 10, 180000, (228,), 0, 1300),
    ('plus_requested_burner_power', '%', 1, 180000, (228,), 0, 100),
    ('plus_burner_modulation', '%', 1, 180000, (228,), 0, 100),
    ('plus_burner_on', 'bool', 1, 180000, (228,), 0, 1),
    ('plus_dhw_valve', 'bool', 1, 180000, (228,), 0, 1),
    ('plus_return_temperature', 'degC', 10, 180000, (228,), 1, 1300),
    ('plus_flame_current', 'uA', 10, 180000, (228,), 0, 1000),
    ('plus_pressure', 'bar', 10, 180000, (228,), 1, 40),
    ('plus_exhaust_temperature', 'degC', 10, 180000, (228,), 0, 5000),
    ('plus_heating_pump', 'bool', 1, 180000, (229,), 0, 1),
    ('plus_burner_starts', 'starts', 1, 180000, (229,), 0, 16777214),
    ('plus_burner_runtime', 'min', 1, 180000, (229,), 0, 16777214),
    ('plus_heating_runtime', 'min', 1, 180000, (229,), 0, 16777214),
    ('plus_heating_pump_modulation', '%', 1, 180000, (229,), 0, 100),
    ('plus_dhw_target', 'degC', 1, 180000, (233,), 0, 100),
    ('plus_dhw_temperature', 'degC', 10, 180000, (233,), 0, 1000),
    ('plus_dhw_flow', 'L/min', 10, 180000, (233,), 0, 250),
    ('plus_dhw_runtime', 'min', 1, 180000, (233,), 0, 16777214),
    ('plus_dhw_starts', 'starts', 1, 180000, (233,), 0, 16777214),
    ('plus_dhw_selected_temperature', 'degC', 1, REQUEST_ONLY, (234,), 0, 100),
    ('plus_heating_temperature', 'degC', 1, REQUEST_ONLY, (230,), 0, 100),
    ('plus_maximum_burner_power', '%', 1, REQUEST_ONLY, (230,), 0, 100),
    ('last_locking_error_code', 'text', 1, REQUEST_ONLY, (16,), 8224, 32382),
    ('last_locking_error_number', 'code', 1, REQUEST_ONLY, (16,), 0, 9999),
    ('last_blocking_error_code', 'text', 1, REQUEST_ONLY, (17,), 8224, 32382),
    ('last_blocking_error_number', 'code', 1, REQUEST_ONLY, (17,), 0, 9999),
    ('boiler_uptime', 'min', 1, REQUEST_ONLY, (20,), 0, 16777214),
    ('thermostat_requested_dhw_temperature', 'degC', 1, 180000, (51,), 0, 100),
    ('plus_status_info', 'bits', 1, 180000, (228,), 0, 254),
    ('plus_display_code', 'text', 1, 180000, (228,), 2105376, 8289918),
    ('plus_cause_code', 'code', 1, 180000, (228,), 0, 65534),
    ('plus_heating_active', 'bool', 1, 180000, (228,), 0, 1),
    ('plus_anti_cycle_time', 'min', 1, 180000, (228,), 0, 60),
    ('plus_dhw_three_way_valve', 'bool', 1, 180000, (229,), 0, 1),
    ('plus_heating_starts', 'starts', 1, 180000, (229,), 0, 16777214),
    ('plus_heating_enabled', 'bool', 1, REQUEST_ONLY, (230,), 0, 1),
    ('plus_dhw_enabled', 'bool', 1, REQUEST_ONLY, (234,), 0, 1),
)
# EMS 3-byte lifetime counters (EntityKind::u24): Home Assistant total_increasing
CATALOG_COUNTERS = frozenset({'plus_burner_starts', 'plus_burner_runtime', 'plus_heating_runtime', 'plus_dhw_runtime', 'plus_dhw_starts', 'boiler_uptime', 'plus_heating_starts'})
# Three-character texts (EntityKind::text3, the EMS+ status display code): c0 << 16 | c1 << 8 | c2
CATALOG_TEXT3 = frozenset({'plus_display_code'})
# (name, telegram type) rows decoded from real frames with plausible values
CATALOG_VERIFIED = frozenset({('thermostat_requested_flow_temperature', 26), ('thermostat_requested_burner_power', 26), ('thermostat_requested_pump_modulation', 26), ('thermostat_setpoint', 177), ('thermostat_room_temperature', 177), ('thermostat_requested_dhw_temperature', 51)})
# END GENERATED CATALOG FIELDS

# boiler.fields.v2: the same route with whole groups 7.. holding the EMS entity
# catalog from index 70 (src/EMS/EmsEntityTable.h is the single source).
CAPABILITY_V2 = "boiler.fields.v2"
CATALOG_BASE = 70
GROUPS_V2 = GROUPS + (len(CATALOG_FIELDS) + PER_GROUP - 1) // PER_GROUP
INDEXES = tuple(range(len(FIELDS))) + tuple(range(CATALOG_BASE, CATALOG_BASE + len(CATALOG_FIELDS)))
INDEX_SET = frozenset(INDEXES)
# Retained state (E32 beta.19): valid while the E32's heartbeat (every 60 s) is
# current; three missed heartbeats make it unavailable (its last will only before
# it was heard in this run, 1.4.10: BoilerFieldCache.alive).
STATE_STALE_SECONDS = 3 * 60 + 15


def spec(index):
    """(name, unit, raw divisor, source TTL ms) of a v1 or catalog field; the TTL is REQUEST_ONLY (None) for a
    setting the boiler reports only on request."""
    if index < len(FIELDS):
        return FIELDS[index][:4]
    return CATALOG_FIELDS[index - CATALOG_BASE][:4]


def request_only(index):
    """A setting the boiler reports only on request: kept until the E32 reports a new value, never expired."""
    return spec(index)[3] is REQUEST_ONLY


def quality(index):
    return QUALITIES[index] if index < len(FIELDS) else 0


# 1.4.2 (P7): raw fields that are off by default although the boiler reports them reliably (quality 0): a raw value
# is for diagnosis, not for every day. Not a quality: the E32 sends the quality with each value and the decoder checks
# it against QUALITIES (the wire contract), so this is Home Assistant's own rule (v1_boiler_fields).
RAW_OFF_BY_DEFAULT = frozenset({"raw_boiler_state"})


def off_by_default(index):
    """Whether the field's entity is created disabled: an unreliable one (quality 1) or one of RAW_OFF_BY_DEFAULT."""
    return quality(index) == 1 or (index < len(FIELDS) and FIELDS[index][0] in RAW_OFF_BY_DEFAULT)


# One physical value, two wire families (F28): each EMS+ catalog field and the
# Classic field the same boiler quantity arrives in (EMS-ESP decodes both
# telegrams into one value: 0xE4/0x18 monitor, 0xE5/0x19 counters, 0xE9/0x34
# hot water, 0xE6/0x16 and 0xEA/0x33 settings). Home Assistant shows one
# entity per pair and names the source family in an attribute. Catalog fields
# not listed here (thermostat rows, records, uptime) have no Classic twin.
PLUS_CLASSIC_TWINS = {
    'plus_selected_flow_temperature': 'reported_selected_flow_temperature',
    'plus_flow_temperature': 'measured_flow_temperature',
    'plus_requested_burner_power': 'reported_requested_power_limit',
    'plus_burner_modulation': 'reported_burner_modulation',
    'plus_burner_on': 'raw_burner_bit',
    'plus_dhw_valve': 'raw_dhw_valve_bit',
    'plus_return_temperature': 'measured_return_temperature',
    'plus_flame_current': 'ionisation_current',
    'plus_pressure': 'pressure',
    'plus_exhaust_temperature': 'exhaust_temperature',
    'plus_heating_pump': 'raw_pump_bit',
    'plus_burner_starts': 'reported_burner_starts',
    'plus_burner_runtime': 'reported_burner_runtime',
    'plus_heating_runtime': 'reported_heating_runtime',
    'plus_heating_pump_modulation': 'reported_heating_pump_modulation',
    'plus_dhw_target': 'reported_dhw_target',
    'plus_dhw_temperature': 'measured_dhw_temperature',
    'plus_dhw_flow': 'dhw_flow',
    'plus_dhw_runtime': 'reported_dhw_runtime',
    'plus_dhw_starts': 'reported_dhw_starts',
    'plus_dhw_selected_temperature': 'selected_dhw_temperature',
    'plus_heating_temperature': 'configured_heating_temperature',
    'plus_maximum_burner_power': 'maximum_burner_power',
    # E4: E1's EMS+ fields appended to the catalog. Their status display (0xE4 1-5) is the Classic display
    # and service code (0x18); the status info byte, the anti-cycle time left and the 3-way valve relay
    # have no Classic field (plus_dhw_valve already pairs with the Classic valve bit).
    'plus_display_code': 'display_code',
    'plus_cause_code': 'service_number',
    'plus_heating_active': 'heating_active',
    'plus_heating_starts': 'reported_heating_starts',
    'plus_heating_enabled': 'heating_enabled',
    'plus_dhw_enabled': 'dhw_enabled',
}
# EMS+ catalog fields with no Classic field of the same value: an entity of their own.
PLUS_WITHOUT_TWIN = frozenset({'plus_status_info', 'plus_anti_cycle_time', 'plus_dhw_three_way_valve'})
INDEX_BY_NAME = {spec(index)[0]: index for index in INDEXES}
_TWIN = {}
for _plus, _classic in PLUS_CLASSIC_TWINS.items():
    if _plus in INDEX_BY_NAME and _classic in INDEX_BY_NAME:
        _TWIN[INDEX_BY_NAME[_plus]] = INDEX_BY_NAME[_classic]
        _TWIN[INDEX_BY_NAME[_classic]] = INDEX_BY_NAME[_plus]


def concept(index):
    """The field indexes that carry the same physical value as index.

    Preference order: reported (quality 0) fields before the unreliable
    Classic raw bits and OEM counters, then Classic before EMS+. A field
    without a twin is its own concept.
    """
    if index not in _TWIN:
        return (index,)
    return tuple(sorted((index, _TWIN[index]), key=lambda i: (quality(i) == 1, i >= CATALOG_BASE)))


# fw/config/boiler_profile (retained, E32 beta.19, src/EMS/BoilerProfile.h): which
# fields THIS boiler has, learned on the E32 from its own reports. A field in none
# of the lists is still "unknown" (too few observations). "supported" includes a
# not-fitted field the owner chose to show anyway on the E32 boiler page.
PROFILE_TOPIC = "fw/config/boiler_profile"
PROFILE_MAX_BYTES = 1024
PROFILE_LISTS = ("supported", "not_fitted", "not_reported")
DISPLAY_MODEL = re.compile(r"[a-z0-9-]{1,63}")  # a boiler-model selection (public/boilers/catalog-v1.json)


def validate_profile(value):
    """{index: state} of a boiler profile; indexes this HA does not know are ignored."""
    if (type(value) is not dict or value.get("schema") != 1 or type(value.get("boiler")) is not dict
            or not set(PROFILE_LISTS) <= set(value)):
        raise ValueError("boiler profile schema")
    states = {}
    for key in PROFILE_LISTS:
        items = value[key]
        if type(items) is not list or len(items) > 256:
            raise ValueError("boiler profile list")
        for index in items:
            if not _integer(index, 0, 255) or index in states:
                raise ValueError("boiler profile index")
            states[index] = key
    return {index: state for index, state in states.items() if index in INDEX_SET}


def combined_state(states):
    """One physical value (F28 concept) from the profile states of its fields:
    supported when any field is, unknown while any may still turn out, not
    fitted when one is and none is supported, else not reported."""
    for state in ("supported", "unknown", "not_fitted"):
        if state in states:
            return state
    return "not_reported"


def _integer(v, lo=0, hi=9007199254740991):
    return type(v) is int and lo <= v <= hi


def validate_field(field, index, sampled):
    """One [index, raw, observed_ms, quality, source type] row of the group or state wire."""
    integer = _integer
    if (type(field) is not list or len(field) != 5 or not integer(field[0], index, index)
            or not integer(field[3], 0, 2)):
        raise ValueError("boiler field shape")
    _, raw, observed, quality, source = field
    if observed is None:
        if raw is not None or type(source) is not int or source != 0 or quality != 0:
            raise ValueError("unobserved boiler field")
    elif index >= CATALOG_BASE:
        _, _, _, _, types, low, high = CATALOG_FIELDS[index - CATALOG_BASE]
        if (not integer(observed, 0, sampled) or quality != 0
                or type(source) is not int or source not in types
                or (raw is not None and not integer(raw, low, high))):
            raise ValueError("boiler catalog field value")
    elif (not integer(observed, 0, sampled)
          or quality != QUALITIES[index]
          or not integer(source, FIELDS[index][4], FIELDS[index][4])
          or (raw is not None and not integer(raw, *LIMITS[index]))):
        raise ValueError("boiler field value")
    if not printable_text(index, raw):
        raise ValueError("boiler display code")


def text_width(index):
    """The characters of a text field: three for the EMS+ status display code (CATALOG_TEXT3), else two."""
    return 3 if index >= CATALOG_BASE and spec(index)[0] in CATALOG_TEXT3 else 2


def text_value(index, raw):
    """A text field's raw value as its characters (c0 << 16 | c1 << 8 | c2 for three)."""
    width = text_width(index)
    return "".join(chr((raw >> (8 * k)) & 255) for k in range(width - 1, -1, -1))


def printable_text(index, raw):
    """True unless a display or error code holds a character that is not printable ASCII."""
    if spec(index)[1] != "text" or raw is None:
        return True
    width = text_width(index)
    return 0 <= raw < 1 << (8 * width) and all(32 <= (raw >> (8 * k)) & 255 <= 126 for k in range(width))


PROFILES = ("classic_observed", "plus_observed", "unknown", "conflicting_families")
VALUE_KEYS = ("schema", "sampled_at_ms", "profile", "fields")


def _validate_values(value, topic):
    """The parts that say which document it is (schema 1, a known profile, the snapshot's clock), or ValueError; a key this
    version does not know is told once and left out (1.4.11, EISEN-WAARDEN-OPENTHERM-1411 H5). Returns whether one was."""
    if (type(value) is not dict or type(value.get("schema")) is not int or value["schema"] != 1
            or not _integer(value.get("sampled_at_ms")) or value.get("profile") not in PROFILES):
        raise ValueError("boiler group schema")
    unknown = [key for key in value if key not in VALUE_KEYS]
    for key in unknown:
        _note(topic, "key " + str(key))
    return bool(unknown)


def _note(topic, part):
    from .unknown_parts import note
    note(topic, part)


def _read_row(field, index, sampled, topic):
    """One ``[index, raw, observed_ms, quality, source type]`` row of a field this version knows: the row itself, its first five
    parts, or an unobserved row (no value) when a part is one this version does not understand (told once)."""
    row = field[:5] if len(field) > 5 else field
    if row is not field:
        _note(topic, "more parts in the row of field " + str(index))
    try:
        validate_field(row, index, sampled)
        return row
    except (ValueError, TypeError, IndexError):
        _note(topic, "value of field " + str(index))
        return [index, None, None, 0, 0]


def _read_rows(fields, sampled, topic, allowed):
    """The rows of the fields this version knows, each once (``allowed(index)``); the rest is told once and left out."""
    rows, seen, changed = [], set(), False
    for field in fields:
        index = field[0] if type(field) is list and field else None
        if type(index) is not int or index not in INDEX_SET or index in seen or not allowed(index):
            _note(topic, "field " + str(index))
            changed = True
            continue
        seen.add(index)
        row = _read_row(field, index, sampled, topic)
        rows.append(row)
        changed = changed or row is not field
    return rows, changed


def validate_rows(value):
    """``fw/state/boiler``: the same values with any known field indexes, each once.

    1.4.11 (H5): a field this version does not know, a repeat, or more than 32 rows is left out; a known field with a part it does
    not understand is unobserved (no value). Returns ``value`` itself when every part was understood, else a copy."""
    topic = "fw/state/boiler"
    changed = _validate_values(value, topic)
    fields = value.get("fields")
    if type(fields) is not list:
        _note(topic, "fields")
        fields, changed = [], True
    if len(fields) > 32:
        _note(topic, "more than 32 fields")
        fields, changed = fields[:32], True
    rows, altered = _read_rows(fields, value["sampled_at_ms"], topic, lambda index: True)
    if not (changed or altered):
        return value
    return {"schema": 1, "sampled_at_ms": value["sampled_at_ms"], "profile": value["profile"], "fields": rows}


def group_indexes(group):
    """The field indexes of one group that this version knows (a catalog group of an older E32 may send fewer)."""
    begin = group * PER_GROUP
    end = len(FIELDS) if group < GROUPS else CATALOG_BASE + len(CATALOG_FIELDS)
    return range(begin, min(begin + PER_GROUP, end))


def validate_group(value, group):
    """The ``values`` of one boiler group (``fw/state/boiler_fields/<g>`` or the session's), or ValueError (refused whole).

    Refused whole only when it cannot be this document: schema 1, a known profile, the snapshot's clock, a group this version
    knows. Since 1.4.11 (H5) the rest is read field by field: a field of another group, one this version does not know, or a
    repeat is left out; a field whose quality, source or value it does not understand is unobserved (no value); a missing
    ``fields`` has no rows. Each part left out is told once (unknown_parts.py). A field the group does not list keeps no old value
    (BoilerFieldCache.accept_state). Returns ``value`` itself when every part was understood, else a copy.
    """
    if not _integer(group, 0, GROUPS_V2 - 1):
        raise ValueError("boiler group schema")
    topic = "fw/state/boiler_fields/" + str(group)
    changed = _validate_values(value, topic)
    fields = value.get("fields")
    if type(fields) is not list:
        _note(topic, "fields")
        fields, changed = [], True
    indexes = group_indexes(group)
    rows, altered = _read_rows(fields, value["sampled_at_ms"], topic, lambda index: index in indexes)
    if not (changed or altered):
        return value
    return {"schema": 1, "sampled_at_ms": value["sampled_at_ms"], "profile": value["profile"], "fields": rows}


def validate_group_whole(value, group):
    """The session's boiler group (fw/telemetry/boiler_fields, BoilerFieldCache.accept), checked as in 1.4.10: refused whole on
    any slip. The session keeps its rules on purpose (a refused group makes every session value unusable, invalidate); the Hub
    sends the same rows there as in its retained groups, which 1.4.10 also reads (EISEN-WAARDEN-OPENTHERM-1411 H1, H3).
    """
    def integer(v, lo=0, hi=9007199254740991):
        return type(v) is int and lo <= v <= hi
    if (type(value) is not dict or set(value) != {"schema", "sampled_at_ms", "profile", "fields"}
            or type(value["schema"]) is not int or value["schema"] != 1
            or not integer(value["sampled_at_ms"])
            or value["profile"] not in ("classic_observed", "plus_observed", "unknown", "conflicting_families")
            or not integer(group, 0, GROUPS_V2-1)):
        raise ValueError("boiler group schema")
    fields = value["fields"]
    begin = group * PER_GROUP
    end = len(FIELDS) if group < GROUPS else CATALOG_BASE + len(CATALOG_FIELDS)
    expected = min(PER_GROUP, end-begin)
    # E4: a catalog group of an E32 with a smaller catalog (it only grows at its end; 1.0.1 has 36 fields, so its
    # group 10 holds 6) has fewer fields, each still checked by its index below.
    if type(fields) is not list or not (len(fields) == expected or group >= GROUPS and 1 <= len(fields) < expected):
        raise ValueError("boiler group size")
    for index, field in enumerate(fields, begin):
        if (type(field) is not list or len(field) != 5 or not integer(field[0], index, index)
                or not integer(field[3], 0, 2)):
            raise ValueError("boiler field shape")
        _, raw, observed, quality, source = field
        if observed is None:
            if raw is not None or type(source) is not int or source != 0 or quality != 0:
                raise ValueError("unobserved boiler field")
        elif index >= CATALOG_BASE:
            _, _, _, _, types, low, high = CATALOG_FIELDS[index - CATALOG_BASE]
            if (not integer(observed, 0, value["sampled_at_ms"]) or quality != 0
                    or type(source) is not int or source not in types
                    or (raw is not None and not integer(raw, low, high))):
                raise ValueError("boiler catalog field value")
        elif (not integer(observed, 0, value["sampled_at_ms"])
              or quality != QUALITIES[index]
              or not integer(source, FIELDS[index][4], FIELDS[index][4])
              or (raw is not None and not integer(raw, *LIMITS[index]))):
            raise ValueError("boiler field value")
        if not printable_text(index, raw):
            raise ValueError("boiler display code")
    return value


class BoilerFieldCache:
    """One session cache; an unchanged acquisition never gets a new deadline.

    Since E32 beta.19 the fields arrive as retained state instead
    (``accept_state``): not bound to a shadow session, the E32 itself sends a
    value that outlived its lifetime as null, and a value stays usable while
    the E32 is alive (``heartbeat``/``availability``), not for its own TTL.
    """
    def __init__(self):
        self.state_mode = False
        # The boiler profile is retained configuration, not session data: no reset clears it.
        self.field_profile = None   # {index: state}; None: no profile (older firmware)
        self.profile_boiler = None
        self.profile_settled = False
        self.profile_sequence = 0
        # The boiler choice the Hub keeps (1.4.12, boiler_choice.py): its message fw/config/boiler_choice and, from a Hub without
        # that message, the type in "display_model" of the profile (E32 1.0). ``display_model`` says which display-code table
        # applies (display_codes.py); None: no type chosen.
        from .boiler_choice import BoilerChoice   # here, as ot_fields below: the catalog of this module is also read on its own (tools/dev/ha-demo)
        self.choice = BoilerChoice()
        # boiler.fields.v3 (an OpenTherm boiler, ot_fields.py): its rows, and the link this device says it has
        # ("ems", "opentherm", "none"; from the hello or fw/config/boiler_link). Retained configuration like the
        # profile: no reset clears the link; the rows go with the other values.
        from .ot_fields import OtFieldCache
        self.ot = OtFieldCache()
        self.link = None
        self.hello_link = None   # what the last hello said; a retained document that says otherwise is stale
        # Whether the E32 is there (fw/availability, the heartbeat): about the E32, not about its values, so no reset
        # clears it (1.4.10: a retained will before the first value document still counts). ``heard``: a live heartbeat
        # or a live "online" came in this Home Assistant run (alive).
        self.online = None
        self.heartbeat_at = None
        self.heard = False
        self.reset()

    @property
    def opentherm(self):
        """The values in this cache come from an OpenTherm boiler (boiler.fields.v3)."""
        return self.profile == "opentherm_observed"

    @property
    def display_model(self):
        """The type of the boiler (an id) for the explanation of display codes, from the one source of the choice (A5)."""
        return self.choice.type(self.link)

    def set_choice_feature(self, feature):
        """The hello names boiler.choice.v1 (True) or does not (False): which source the choice comes from."""
        self.choice.feature = feature

    def accept_choice(self, raw):
        """A retained ``fw/config/boiler_choice``; empty clears it. True when it changed what this cache knows."""
        return self.choice.accept(raw)

    def shown(self):
        """The line "Your boiler" (boiler_choice.BoilerChoice.shown); ``update`` only once the Hub was heard at all."""
        heard = (self.state_mode or self.field_profile is not None or self.link is not None or self.online is not None
                 or self.choice.doc is not None)
        return self.choice.shown(self.link, heard)

    def set_link(self, link):
        """The hello's boiler_link: which boiler bus this device has (anything else is ignored)."""
        self.hello_link = link if link in ("ems", "opentherm", "none") else None
        if self.hello_link is not None:
            self.link = self.hello_link

    def accept_link(self, raw):
        """A retained ``fw/config/boiler_link``; empty clears it. True when it changed what this cache knows."""
        from .ot_fields import validate_link
        if raw in ("", b"", None):
            changed = self.ot.link is not None
            self.ot.link = None
            return changed
        try:
            document = validate_link(raw)
        except (ValueError, TypeError):
            return False  # invalid: ignored, the last valid document stays
        if self.state_mode and not self.opentherm and self.records:
            return False  # EMS values are here already: one boiler bus per device, the first family stays
        if self.hello_link is not None and document["link"] != self.hello_link:
            return False  # the hello of this session says another boiler bus: the retained document is a leftover
        changed = document != self.ot.link
        self.ot.link, self.link = document, document["link"]
        return changed

    def accept_ot_state(self, value, group, now):
        """A retained ``fw/state/ot_fields/<g>``: its ``values`` (ValueError when refused whole). A device that says
        its boiler bus is EMS is not an OpenTherm one: nothing is taken. True when the cache changed."""
        from .ot_fields import apply_group, validate_group
        value = validate_group(value, group)
        if self.link == "ems" or (self.state_mode and not self.opentherm and self.records):
            return False  # EMS values are here already: one boiler bus per device, the first family stays
        return apply_group(self, value, group, now)

    def reset_session(self):
        """A shadow session ended: only the session cache goes; the retained state stays."""
        if not self.state_mode:
            self.reset()

    def reset(self):
        self.state_mode = False
        self.first_state_at = None
        self.sampled_by_index = {}
        self.read_at = {}  # index: (E32 snapshot ms, local time it arrived) of the field's latest report (source_age_ms)
        self.sequence = 0
        self.sampled = -1
        self.profile = "unknown"
        self.invalid = False
        self.records = {}
        self.received = None
        self.retired = {}
        self.ot.clear()

    def accept_profile(self, raw):
        """A retained ``fw/config/boiler_profile``; empty clears it. False: invalid, ignored."""
        if raw in ("", b"", None):
            changed = self.field_profile is not None
            self.field_profile, self.profile_boiler, self.profile_settled = None, None, False
            self.choice.accept_profile_type(None)
        else:
            try:
                if not isinstance(raw, str) or len(raw) > PROFILE_MAX_BYTES:
                    raise ValueError("boiler profile bytes")
                value = json.loads(raw)
                states = validate_profile(value)
            except (ValueError, TypeError):
                return False
            settled = value.get("settled") is True
            changed = (states, value["boiler"], settled) != (self.field_profile, self.profile_boiler, self.profile_settled)
            self.field_profile, self.profile_boiler, self.profile_settled = states, value["boiler"], settled
            # Presentation only: a new model choice changes no entity, only the words of the codes. Read for the type only from
            # a Hub without boiler.choice.v1 (boiler_choice.BoilerChoice.type).
            model = value.get("display_model")
            self.choice.accept_profile_type(model if type(model) is str and DISPLAY_MODEL.fullmatch(model) else None)
        if changed:
            self.profile_sequence += 1
        return True

    def field_state(self, index):
        """This boiler's profile state of one field: supported, not_fitted, not_reported,
        unknown; None without a profile."""
        if self.field_profile is None:
            return None
        return self.field_profile.get(index, "unknown")

    def concept_state(self, members):
        """The profile state of one physical value (its F28 members); None without a profile."""
        if self.field_profile is None:
            return None
        return combined_state({self.field_state(index) for index in members})

    def invalidate(self):
        # A later valid GROUP cannot restore old permission for OTHER fields.
        # Keep acquisition fences separate from global stream availability.
        self.invalid = True
        for index, (field, _) in self.records.items():
            if field[2] is not None:
                self.retired[index] = max(self.retired.get(index, -1), field[2])

    def alive(self, now):
        """Retained state: heard within STATE_STALE_SECONDS, a live heartbeat or a live "online" (from the first state
        until the first one). 1.4.10 (EISEN-HAPERING-HA-1410), the rule of heating_link.HeatingHub.alive: the last will
        ("offline") counts only while the E32 was not heard in this run; once heard, the clock alone decides."""
        if self.online is False and not self.heard:
            return False
        since = self.heartbeat_at if self.heartbeat_at is not None else self.first_state_at
        return since is not None and 0 <= now - since <= STATE_STALE_SECONDS

    def heartbeat(self, now, uptime_s=None):
        """A live fw/heartbeat; an uptime below what was seen means the E32 restarted."""
        if (type(uptime_s) is int and self.sampled_by_index
                and uptime_s * 1000 + 60000 < max(self.sampled_by_index.values())):
            self.records, self.sampled_by_index, self.read_at = {}, {}, {}
            self.ot.clear()
        self.heartbeat_at, self.online, self.heard = now, True, True

    def availability(self, online, now, retained=False):
        """fw/availability: a live "online" is a sign of life (the E32 connected again); a retained one only starts
        the clock when nothing was heard yet."""
        self.online = online
        if online and not retained:
            self.heartbeat_at, self.heard = now, True
        elif online and self.heartbeat_at is None:
            self.heartbeat_at = now

    def accept_state(self, value, group, now):
        """A retained ``fw/state/boiler_fields/<g>`` (group) or ``fw/state/boiler`` (group None)."""
        value = validate_rows(value) if group is None else validate_group(value, group)
        if self.opentherm:
            if self.link == "opentherm":
                return  # a device with an OpenTherm boiler: EMS documents are leftovers of an earlier configuration
            self.reset()  # the link was not known: EMS values win (an EMS installation never shows an OpenTherm thing)
        if not self.state_mode:
            self.reset()
            self.state_mode = True
        sampled = value["sampled_at_ms"]
        rows = value["fields"]
        if group is not None:
            # 1.4.11 (H5): a field of this group that the document does not list (left out above, or not sent) has no value now;
            # no old value is kept without the Hub saying it still holds. A field never seen gets no record (no new entity).
            listed = {field[0] for field in rows}
            rows = rows + [[index, None, None, 0, 0] for index in group_indexes(group)
                           if index not in listed and index in self.records and self.records[index][0][2] is not None]
        for field in rows:
            index = field[0]
            if sampled < self.sampled_by_index.get(index, -1):
                continue  # a newer value of this field came on the other topic
            self.records[index] = (tuple(field), math.inf if field[2] is not None else None)
            self.sampled_by_index[index] = sampled
            self.read_at[index] = (sampled, now)
        self.profile = value["profile"]
        self.sampled = max(self.sampled, sampled)
        self.received = now
        self.invalid = False
        self.sequence += 1  # the entities write their state when this changes
        if self.first_state_at is None:
            self.first_state_at = now

    def accept(self, value, group, sequence, now):
        validate_group_whole(value, group)
        if type(sequence) is not int or not 1 <= sequence <= 4294967295:
            raise ValueError("boiler sequence")
        if sequence <= self.sequence:
            return
        if self.received is not None and now < self.received:
            raise ValueError("boiler local clock reversed")
        if value["sampled_at_ms"] < self.sampled:
            raise ValueError("boiler source clock reversed")
        pending = {}
        for field in value["fields"]:
            index, raw, observed, quality, source = field
            old = self.records.get(index)
            if old is not None and old[0][2] is not None:
                if observed is None or observed < old[0][2]:
                    raise ValueError("boiler acquisition reversed")
                if observed == old[0][2]:
                    if tuple(field) != old[0]:
                        # Firmware may withdraw a conflicting acquisition as
                        # null. This only restricts, preserving its old deadline.
                        if raw is None and old[0][1] is not None:
                            pending[index] = (tuple(field), old[1])
                            continue
                        raise ValueError("boiler acquisition changed")
                    # Even a different publication sequence cannot extend the deadline.
                    continue
            ttl = spec(index)[3]
            deadline = (None if observed is None else math.inf if ttl is REQUEST_ONLY else
                now + (ttl - (value["sampled_at_ms"] - observed)) / 1000)
            pending[index] = (tuple(field), deadline)
        if self.profile == "conflicting_families" and value["profile"] != self.profile:
            raise ValueError("boiler family conflict reverted")
        self.records.update(pending)
        self.read_at.update({index: (value["sampled_at_ms"], now) for index in pending})
        self.profile = value["profile"]
        self.sequence = sequence
        self.sampled = value["sampled_at_ms"]
        self.received = now
        self.invalid = False

    def reading(self, index, now):
        record = self.records.get(index)
        if record is None:
            return None
        field, deadline = record
        # The 69 v1 fields are Classic telegrams; catalog fields name their own family; boiler.fields.v3 feeds
        # the same fields from an OpenTherm boiler.
        family = self.profile in ("classic_observed", "opentherm_observed") or index >= CATALOG_BASE
        stream = (self.alive(now) if self.state_mode else
                  self.received is not None and 0 <= now-self.received < 20)
        usable = (not self.invalid and family and stream
                  and deadline is not None and now < deadline
                  and field[1] is not None and field[3] != 1
                  and field[2] > self.retired.get(index, -1))
        # Diagnostics preserve why a value is absent; they grant no authority.
        state = ("unknown" if field[2] is None else "invalid" if field[1] is None
                 else "stale" if deadline is None or now >= deadline else "valid")
        reason = ("invalid_packet" if self.invalid else
                  "protocol_unqualified" if not family else
                  "stream_unavailable" if not stream else
                  "not_observed" if field[2] is None else
                  "invalid_value" if field[1] is None else
                  "source_expired" if deadline is None or now >= deadline else
                  "unreliable" if field[3] == 1 else
                  "source_retired" if field[2] <= self.retired.get(index, -1) else "ready")
        return {"raw": field[1], "observed_at_ms": field[2], "quality": field[3],
                "source_type": field[4], "usable": usable, "profile": self.profile,
                "measurement_state": state, "availability_reason": reason}


    def source_age_ms(self, index, now):
        """How long ago (ms) the boiler reported this field's value: its age in the E32's snapshot plus the time since
        that snapshot arrived; None without an observed value."""
        record, read = self.records.get(index), self.read_at.get(index)
        if record is None or record[0][2] is None or read is None or now < read[1]:
            return None
        return max(0, read[0] - record[0][2]) + (now - read[1]) * 1000

    def diagnostic_snapshot(self, now):
        """Bounded public cache evidence, never a new measurement or permission."""
        clock_valid = (type(now) in (int, float) and math.isfinite(now) and now >= 0
                       and (self.received is None or now >= self.received))
        fields = {}
        for index in INDEXES:
            if index >= CATALOG_BASE and index not in self.records:
                continue  # catalog fields appear once a v2 session sent them
            name, unit, divisor, ttl = spec(index)
            value = self.reading(index, now) if clock_valid else None
            record = self.records.get(index)
            age = None
            if clock_valid and record is not None and record[1] is not None and ttl is REQUEST_ONLY:
                source_age = self.source_age_ms(index, now)  # kept until the next report: its age since the reading
                age = math.ceil(source_age) if source_age is not None else None
            elif clock_valid and record is not None and record[1] is not None:
                # The original deadline survives repeated publications/groups.
                elapsed = ttl + (now-record[1])*1000
                if math.isfinite(elapsed):
                    age = max(0, math.ceil(elapsed))
            fields[name] = {
                "raw": value["raw"] if value else None,
                "unit": unit, "raw_divisor": divisor, "source_ttl_ms": ttl,
                "measurement_state": value["measurement_state"] if value else "unknown",
                "availability_reason": ("local_clock_invalid" if not clock_valid else
                                        value["availability_reason"] if value else "not_received"),
                "source_type": value["source_type"] if value else None,
                "source_observed_at_ms": value["observed_at_ms"] if value else None,
                "quality": value["quality"] if value else None,
                "estimated_source_age_ms": age,
                "source_usable": bool(value and value["usable"]),
            }
        received_age = None
        if clock_valid and self.received is not None:
            elapsed = (now-self.received)*1000
            if math.isfinite(elapsed):
                received_age = math.ceil(elapsed)
        return {"schema": 1, "control_qualified": False,
                "scope": "current_native_session_cache_only",
                "source_clock": "firmware_boot_monotonic_ms",
                "age_basis": "firmware_snapshot_plus_local_elapsed; network transit unmeasured",
                "local_clock_valid": clock_valid,
                "profile": self.profile, "sequence": self.sequence,
                "source_snapshot_at_ms": self.sampled if self.sampled >= 0 else None,
                "snapshot_received_age_ms": received_age, "fields": fields}
