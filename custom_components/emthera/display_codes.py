"""The boiler's display code in words: what it means, how serious it is and what to do.

The tables come from the boiler profiles (docs/modern-thermostat/boiler-profiles, compiled
into display_code_table.py by scripts/generate_display_codes.py) and follow the type of the boiler
the owner chose on the Hub (``type`` in fw/config/boiler_choice, 1.4.12; a Hub before that says it as ``display_model`` in
fw/config/boiler_profile; boiler_choice.py). A model without its own
table, or firmware that does not say, uses the generic EMS table (display code + cause
number). A model table can also list a cause number without a display code (the manual
shows the number only); it matches that number with any display code. With a service
number a code reads as the chosen table's row for it. Without one it reads as what every
row of that code agrees on: in the chosen table, and where that table does not list the
code, across the tables of all EMS boilers; a code that any table calls normal running or
waiting is never a fault without a service number. A code these rows do not settle stays
the raw code with "unknown code, see your boiler manual".

A service number of 0 is no service number: adapters such as the Bosch EasyControl Adapter pass
none, so it reads as "not available". A code whose code-only row may not fit every cause
(UNCONFIRMED_WITHOUT_CAUSE) then reads as unconfirmed instead of a fault (R-L-01).

Without a service number, a code that no code-only row answers is judged by the table's own rows
(DISPLAY-JUDGE-1), never by a guess: the rows the sensor could pick for that code with SOME
service number (the code's own rows, and the table's rows of a service number with any code).
When they are all of one family (normal running or waiting; blocking, lockout or fault; service
or test mode) the code is of that family: its class is the rows' class when they agree, else
the plain word of the family; its meaning and advice are the rows' when they all say the same,
else one neutral sentence of the family (WITHOUT_CAUSE) and no advice. Only when the chosen table
has no such row at all may the generic table answer (its code-only row, else its rows when every
table the integration knows gives that code rows of one family); when the chosen table's rows
disagree, the generic table may only call the code normal running, and only when none of those
rows is a fault. So a code that is normal under any service number of the chosen table is never
a fault without one. Everything else stays an unknown code; with a service number nothing changes.

Round 2 (the lead's decisions after the third review): a code that ANY table lists as normal
running or waiting, under a service number or without one, is never a fault, a blocking or a
lockout without a service number, whatever the chosen table's rows say (F1: 2E 357 is the venting
programme on five tables; no false fault comes first, a missed fault on these few codes is the
price). Where the generic table answers for a chosen boiler whose own table does not list the code
and its rows do not say one meaning, the sentence says so (NOT_LISTED). The answer names the
chosen boiler's table (``table``, the sensor's ``code_table``), so whoever reads the words again
(the history) gets the same ones. With no boiler chosen, 0P (UNCONFIRMED_WITHOUT_CAUSE, listed by
the EcomLine tables) reads as unconfirmed, as it does on those tables.

Presentation only: the code sensor's state stays the raw code (history and automations keep
their meaning); the words are its attributes, in the Home Assistant language.
"""
import re

from .display_code_table import ADVICE, FALLBACK, GENERIC, LANGUAGES, MODELS, SEVERITIES, TABLES, UNKNOWN

FAULTS = frozenset({"blocking", "locking", "fault"})
# The families of the severities: what a code without a service number may be when its rows agree.
FAMILY = {"normal": "normal", "waiting": "normal", "service": "service",
          "blocking": "fault", "locking": "fault", "fault": "fault"}
# The meaning of a code without a service number whose rows agree on the family but not on the meaning: never one
# row's meaning picked from several.
WITHOUT_CAUSE = {
    "fault": ("The cause is not passed on; your boiler manual lists the possible causes of this code.",
              "De oorzaak wordt niet doorgegeven; de handleiding van je ketel noemt de mogelijke oorzaken van deze "
              "code."),
    "normal": ("Normal running or waiting; your boiler manual says what this code means.",
               "Normaal bedrijf of wachten; de handleiding van je ketel zegt wat deze code betekent."),
    "service": ("Service or test mode; your boiler manual says what this code means.",
                "Service- of testbedrijf; de handleiding van je ketel zegt wat deze code betekent."),
}
# The same, where the generic table answers for a chosen boiler whose own table does not list the code: that boiler's
# manual is not known to list it, so the sentence says what the code is on other EMS boilers (every table here is one).
NOT_LISTED = {
    "fault": ("This code is not in the list for this boiler; on other EMS boilers it is a fault.",
              "Deze code staat niet in de lijst van deze ketel; bij andere EMS-ketels is het een storing."),
    "normal": ("This code is not in the list for this boiler; on other EMS boilers it is normal running or waiting.",
               "Deze code staat niet in de lijst van deze ketel; bij andere EMS-ketels is het normaal bedrijf of "
               "wachten."),
    "service": ("This code is not in the list for this boiler; on other EMS boilers it is service or test mode.",
                "Deze code staat niet in de lijst van deze ketel; bij andere EMS-ketels is het service- of testbedrijf."),
}
# R-L-01: on the owner's HRC 22 behind the EasyControl Adapter 0P shows for 10-20 s before every burner start, with
# no service number; the tables' code-only row calls it a fault. Until the Nefit manual settles its meaning for that
# case, a code listed here without a service number reads as unconfirmed (the rows themselves stay as they are).
UNCONFIRMED_WITHOUT_CAUSE = frozenset({"0P"})
UNCONFIRMED = ("Code {code} (meaning not confirmed for this boiler)",
               "Code {code} (betekenis voor deze ketel niet bevestigd)")
CODE = re.compile(r"[-=0-9A-Za-z]{1,2}")
# A text code field and the number field that goes with it (boiler_fields.py names).
CODE_FIELDS = {"display_code": "service_number",
               "last_locking_error_code": "last_locking_error_number",
               "last_blocking_error_code": "last_blocking_error_number"}


def language_index(language):
    """English or Dutch; English for any other Home Assistant language."""
    base = str(language or "en").lower().replace("_", "-").split("-")[0]
    return LANGUAGES.index(base) if base in LANGUAGES else 0


def normalise(code):
    """"0H", "-H", "=H": the display's dots and padding are not part of the code; "--" is no code."""
    if type(code) is not str:
        return None
    raw = "".join(ch for ch in code if not ch.isspace() and ch != ".")
    return raw if CODE.fullmatch(raw) and raw != "--" else None


def _rows_by_code():
    """Per table: {code: {service number: row}} and {service number: row} of the rows without a code; per code: every
    row of that code in every table (with and without a service number)."""
    own, only, every = {}, {}, {}
    for table, rows in TABLES.items():
        own[table], only[table] = {}, {}
        for (code, number), row in rows.items():
            if code is None:
                only[table][number] = row
                continue
            every.setdefault(code, []).append(row)
            if number is not None:
                own[table].setdefault(code, {})[number] = row
    return own, only, every


_OWN, _ONLY, _EVERY = _rows_by_code()


def _reach(table, code):
    """The rows the sensor could pick for this code with some service number: the code's own rows, and the rows of a
    service number with any code where the code has no row of its own for that number."""
    own = _OWN[table].get(code, {})
    return [*own.values(), *(row for number, row in _ONLY[table].items() if number not in own)]


def _settle(rows):
    """(severity, advice id or None, texts or None) when the rows are all of one family, else None. The class is the
    rows' class when they agree, else the plain word of the family; texts and advice only when every row says the same
    (texts None: the neutral sentence of the family)."""
    families = {FAMILY.get(row[0]) for row in rows}
    if len(families) != 1 or None in families:
        return None
    (family,) = families
    severities, advice, texts = ({row[k] for row in rows} for k in range(3))
    return (severities.pop() if len(severities) == 1 else family,
            advice.pop() if len(advice) == 1 else None, texts.pop() if len(texts) == 1 else None)


def _generic_without_cause(code):
    """The generic table without a service number: its code-only row, else its rows of this code when every row of
    that code in every table the integration knows is of one family (the generic table stands for every boiler)."""
    row = TABLES[GENERIC].get((code, None))
    if row is not None:
        return row
    return _settle(_EVERY[code]) if _OWN[GENERIC].get(code) else None


def _normal_anywhere(code):
    """Whether any table lists this display code (with a service number or without) as normal running or waiting."""
    return any(FAMILY.get(row[0]) == "normal" for row in _EVERY.get(code, ()))


def judge_without_cause(code, table):
    """(severity, advice id or None, texts or None, neutral sentences) for a code without a service number that the
    chosen table has no code-only row for, or None: an unknown code (see the module text). The neutral sentences are
    the ones for when ``texts`` is None. A code of UNCONFIRMED_WITHOUT_CAUSE is never judged here."""
    if code in UNCONFIRMED_WITHOUT_CAUSE:
        return None
    # The boiler's own table does not list the code: its manual is not known to say what the code is.
    neutral = NOT_LISTED if table != GENERIC and code not in _OWN[table] else WITHOUT_CAUSE
    if table == GENERIC:
        found = _generic_without_cause(code)
    else:
        reach = _reach(table, code)
        found = _settle(reach) if reach else None
        if found is None:
            found = _generic_without_cause(code)
            against = {FAMILY.get(row[0]) for row in reach}
            # The chosen table's own rows come first: the generic table adds only what none of them contradicts.
            if found is not None and reach and not (FAMILY.get(found[0]) == "normal" and "fault" not in against):
                found = None
    if found is None:
        return None
    # F1: normal running or waiting in any table is never a fault without a service number.
    if FAMILY.get(found[0]) == "fault" and _normal_anywhere(code):
        return None
    return (*found, neutral)


def describe(code, cause=None, model=None, language="en"):
    """{code, cause, known, table, severity, fault, meaning, advice, severity_text}; None without a code."""
    raw = normalise(code)
    if raw is None:
        return None
    number = cause if type(cause) is int and 0 < cause < 10000 else None
    i = language_index(language)
    chosen = table = MODELS.get(model, GENERIC) if type(model) is str else GENERIC
    while table is not None:
        rows = TABLES[table]
        hit = ((rows.get((raw, number)) or rows.get((None, number))) if number is not None else None)             or rows.get((raw, None))
        if hit and number is None and raw in UNCONFIRMED_WITHOUT_CAUSE:
            return {"code": raw, "cause": None, "known": True, "table": table, "severity": "unknown", "fault": False,
                    "meaning": UNCONFIRMED[i].format(code=raw), "advice": None,
                    "severity_text": SEVERITIES["unknown"][i]}
        if hit:
            severity, advice, text = hit
            return {"code": raw, "cause": number, "known": True, "table": table, "severity": severity,
                    "fault": severity in FAULTS, "meaning": text[i], "advice": ADVICE[advice][i] if advice else None,
                    "severity_text": SEVERITIES[severity][i]}
        table = FALLBACK.get(table)
    judged = judge_without_cause(raw, chosen) if number is None else None
    if judged is not None:
        severity, advice, text, neutral = judged
        return {"code": raw, "cause": None, "known": True, "table": chosen, "severity": severity,
                "fault": severity in FAULTS,
                "meaning": text[i] if text is not None else neutral[FAMILY[severity]][i],
                "advice": ADVICE[advice][i] if advice else None, "severity_text": SEVERITIES[severity][i]}
    if number is None and chosen == GENERIC and raw in UNCONFIRMED_WITHOUT_CAUSE and any(
            (raw, None) in rows for rows in TABLES.values()):
        # No boiler chosen: a code that a table does not confirm without a service number (0P) reads as it does there.
        return {"code": raw, "cause": None, "known": True, "table": GENERIC, "severity": "unknown", "fault": False,
                "meaning": UNCONFIRMED[i].format(code=raw), "advice": None, "severity_text": SEVERITIES["unknown"][i]}
    return {"code": raw, "cause": number, "known": False, "table": None, "severity": "unknown", "fault": False,
            "meaning": UNKNOWN[i], "advice": None, "severity_text": SEVERITIES["unknown"][i]}


def unconfirmed(code, severity, table):
    """True for the sensor's answer to a code its table lists but does not confirm without a service number (0P behind
    an adapter, R-L-01): no message and no unknown code for whoever follows the sensor (the history), nothing at all."""
    return severity == "unknown" and table in TABLES and normalise(code) in UNCONFIRMED_WITHOUT_CAUSE


def attributes(description):
    """The entity attributes of a description (empty without a code)."""
    if description is None:
        return {}
    return {"meaning": description["meaning"], "severity": description["severity"],
            "severity_text": description["severity_text"], "advice": description["advice"],
            "cause": description["cause"], "code_table": description["table"]}
