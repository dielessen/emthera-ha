"""The weekly summary: the last seven days of gas for heating and hot water, the night setback and the advice.

ADVICE ONLY: a text for a notification, nothing is changed. The "Heating
advice" sensor carries it as the attribute ``weekly_summary`` (title,
message and the figures), in the Home Assistant language (English or
Dutch); the blueprint ``blueprints/weekly_summary.yaml`` sends it once a
week when the owner creates that automation. Figures come from the day
records of ``energy_use`` (gas meter or estimate) and the current advice, and the week's missed comfort from the
daily summary where the E32 counts it itself (E32 SL-A; older firmware: no comfort line). Hot water says its taps
and, on a boiler without a tank, the keeping-warm part with its rounds; with a storage tank its charges instead
(1.4.2): a tank's gas is hot water only.
"""
from datetime import date

from .burner_load import CHANGED_PCT, is_rough
from .heating_advice import fmt
from .night_advice import NOT_ON_OPENTHERM

WEEK_DAYS = 7
# A week counts as complete for a comparison with at least 5.5 days observed.
FULL_WEEK_SECONDS = int(5.5 * 86400)
TOP_ADVICE = 3

TEXT = {
    "en": {
        "title": "Emthera: your week",
        "period": "The last 7 days ({start} to {end}):",
        "heating_m3": "Heating: {m3} m³ of gas ({kwh} kWh), burner {hours} h.",
        "heating_rough": "Heating: about {kwh} kWh of gas (rough estimate), burner {hours} h.",
        "hot_water_rough": "Hot water: about {kwh} kWh of gas (rough estimate), burner {hours} h.",
        "keep_warm_rough": " Of that, keeping the hot water warm: about {kwh} kWh ({rounds} rounds).",
        "heating_kwh": "Heating: {kwh} kWh of gas, burner {hours} h.",
        "hot_water_m3": "Hot water: {m3} m³ of gas ({kwh} kWh), burner {hours} h.",
        "hot_water_kwh": "Hot water: {kwh} kWh of gas, burner {hours} h.",
        "taps": " {taps} taps.",
        "keep_warm": " Of that, keeping the hot water warm: {m3} m³ ({rounds} rounds).",
        "charges": " Tank charges: {charges}.",
        "other": "Other gas use: {m3} m³ (for example a gas fire or hob).",
        "share": "Heating was {share} % of the boiler's gas.",
        "less": "That is {change} % less than the week before.",
        "more": "That is {change} % more than the week before.",
        "same": "That is about the same as the week before.",
        "no_gas": "No gas use counted yet: the Hub has not reported the boiler's burner power yet.",
        "night_saving": "Night setback: a different night temperature could have saved about {m3} m³ of gas "
                        "this week.",
        "night_money": " That is about {money} {currency}.",
        "night_best": "Night setback: your week program's night temperature is already the most economical "
                      "choice.",
        "comfort": "Comfort: together the rooms were more than 0.3 °C below their target for {hours} h this week "
                   "while in use.",
        "comfort_none": "Comfort: no room was more than 0.3 °C below its target this week while in use.",
        "advice": "Advice:",
        "no_advice": "No advice right now: the heating looks fine.",
        "gas_meter": "Measured with your gas meter; the split between heating and hot water follows what the "
                     "boiler did.",
        "estimate": "Estimated from the burner power and the boiler's heating power. Add your gas meter in the "
                    "integration options for real values.",
        "estimate_opentherm": "Calculated by the OpenTherm standard from burner power, the burner's lowest setting and "
                              "boiler power. This is an estimate. Add your gas meter in the integration options for real values.",
        "update_week": "The days before and after the update were counted differently.",
        "night_opentherm": NOT_ON_OPENTHERM["en"],
        "rough": "\n\nThe boiler's power is not set, so the estimate is rough.",
        "mixed": "Partly measured with your gas meter, partly estimated.",
        "partial": "Counted over {days} days so far.",
        "advice_only": "Advice only: nothing is changed automatically.",
    },
    "nl": {
        "title": "Emthera: je week",
        "period": "De afgelopen 7 dagen ({start} tot en met {end}):",
        "heating_m3": "Verwarmen: {m3} m³ gas ({kwh} kWh), brander {hours} uur.",
        "heating_rough": "Verwarmen: ongeveer {kwh} kWh gas (ruwe schatting), brander {hours} uur.",
        "hot_water_rough": "Warm water: ongeveer {kwh} kWh gas (ruwe schatting), brander {hours} uur.",
        "keep_warm_rough": " Daarvan voor warmhouden van het warme water: ongeveer {kwh} kWh ({rounds} keer).",
        "heating_kwh": "Verwarmen: {kwh} kWh gas, brander {hours} uur.",
        "hot_water_m3": "Warm water: {m3} m³ gas ({kwh} kWh), brander {hours} uur.",
        "hot_water_kwh": "Warm water: {kwh} kWh gas, brander {hours} uur.",
        "taps": " {taps} keer getapt.",
        "keep_warm": " Daarvan voor warmhouden van het warme water: {m3} m³ ({rounds} keer).",
        "charges": " Ladingen van het vat: {charges}.",
        "other": "Ander gasverbruik: {m3} m³ (bijvoorbeeld een gashaard of fornuis).",
        "share": "Verwarmen was {share} % van het gas van de ketel.",
        "less": "Dat is {change} % minder dan de week ervoor.",
        "more": "Dat is {change} % meer dan de week ervoor.",
        "same": "Dat is ongeveer evenveel als de week ervoor.",
        "no_gas": "Nog geen gasverbruik geteld: de Hub heeft het brandervermogen van de ketel nog niet gemeld.",
        "night_saving": "Nachtverlaging: een andere nachttemperatuur had deze week ongeveer {m3} m³ gas "
                        "kunnen besparen.",
        "night_money": " Dat is ongeveer {money} {currency}.",
        "night_best": "Nachtverlaging: de nachttemperatuur van je weekprogramma is al de zuinigste keuze.",
        "comfort": "Comfort: samen waren de ruimtes deze week {hours} uur meer dan 0,3 °C onder hun "
                   "streeftemperatuur terwijl ze in gebruik waren.",
        "comfort_none": "Comfort: deze week was geen ruimte meer dan 0,3 °C onder haar streeftemperatuur terwijl ze "
                        "in gebruik was.",
        "advice": "Advies:",
        "no_advice": "Op dit moment geen advies: de verwarming ziet er goed uit.",
        "gas_meter": "Gemeten met je gasmeter; de verdeling tussen verwarmen en warm water volgt wat de ketel "
                     "deed.",
        "estimate": "Geschat uit het brandervermogen en het vermogen van de ketel. Voeg je gasmeter toe in de "
                    "opties van de integratie voor echte waarden.",
        "estimate_opentherm": "Berekend volgens de norm van OpenTherm uit brandervermogen, laagste stand van de brander en "
                              "ketelvermogen. Dit is een schatting. Voeg je gasmeter toe in de opties van de integratie "
                              "voor echte waarden.",
        "update_week": "De dagen voor en na de update zijn verschillend geteld.",
        "night_opentherm": NOT_ON_OPENTHERM["nl"],
        "rough": "\n\nHet vermogen van de ketel is niet ingesteld, dus de schatting is grof.",
        "mixed": "Deels gemeten met je gasmeter, deels geschat.",
        "partial": "Tot nu toe over {days} dagen geteld.",
        "advice_only": "Alleen advies: er wordt niets automatisch veranderd.",
    },
}


def _round(value, digits):
    value = round(value, digits)
    return int(value) if value == int(value) else value


def _days(records, end, count, offset=0):
    keys = {date.fromordinal(end.toordinal() - offset - i).isoformat() for i in range(count)}
    return [day for key, day in records.items() if key in keys]


def _sum(days, key):
    return sum(day.get(key, 0) for day in days)


def same_way(days):
    """1.4.14: whether every estimated day was counted the same way (energy_use: ``burner_least``, 0 for a day with two
    ways, no key for modulation x power). A metered day is measured: it always compares."""
    ways = [day.get("burner_least") for day in days if day.get("estimate")]
    known = [way for way in ways if way]
    if not known:
        return 0 not in ways
    return len(known) == len(ways) and max(known) - min(known) < CHANGED_PCT


def update_week(week, before):
    """1.4.14: whether the Hub began to send the lowest setting in this week: days counted the way before next to days counted
    with it, or that very day (0) is the oldest one. A new lowest setting (0 between days that have one) is no update."""
    ways, earlier = ([day.get("burner_least") for day in days if day.get("estimate")] for days in (week, before))
    if None in ways:
        return any(way is not None for way in ways)
    return 0 in ways and None in earlier and not any(way is not None for way in earlier)


def figures(records, today, *, unit="m³", rough=False, price=None, currency="EUR", comfort=None, least=None,
            night_opentherm=False):
    """The week's figures (no texts) from the energy day records ending today.

    least: the lowest flame of an OpenTherm boiler (heating_link.burner_least): the estimate says it, a rough one in whole
    kWh; night_opentherm: the Hub gives no night saving there (also not from days its older software counted).

    comfort: {date: room-minutes} the E32 counted as missed comfort (daily_summary.comfort_of; days of older
    firmware are absent): ``missed_comfort_hours`` of the week, None without any such day."""
    week, before = _days(records, today, WEEK_DAYS), _days(records, today, WEEK_DAYS, WEEK_DAYS)
    observed = _sum(week, "observed_s")
    result = {"period_start": date.fromordinal(today.toordinal() - WEEK_DAYS + 1).isoformat(),
              "period_end": today.isoformat(), "days_observed": _round(observed / 86400, 1), "unit": unit}
    meter, estimate = any(day.get("meter") for day in week), any(day.get("estimate") for day in week)
    result["method"] = ("mixed" if meter and estimate else "gas_meter" if meter else "estimate" if estimate
                        else "none")
    result["rough"] = bool(rough and estimate)
    for kind in ("heating", "hot_water"):
        result[f"{kind}_m3"] = _round(_sum(week, f"{kind}_m3"), 2)
        result[f"{kind}_kwh"] = _round(_sum(week, f"{kind}_kwh"), 1)
        result[f"{kind}_hours"] = _round(_sum(week, f"{kind}_s") / 3600, 1)
    boiler = _sum(week, "heating_m3") + _sum(week, "hot_water_m3")
    result["heating_share_pct"] = _round(100 * _sum(week, "heating_m3") / boiler, 0) if boiler > 0 else None
    previous = _sum(before, "heating_m3") + _sum(before, "hot_water_m3")
    full = observed >= FULL_WEEK_SECONDS and _sum(before, "observed_s") >= FULL_WEEK_SECONDS
    result["change_pct"] = _round(100 * (boiler - previous) / previous, 0) if (
        full and previous > 0 and same_way(week + before)) else None  # never "more gas" from another way of counting
    taps = [day["taps"] for day in week if type(day.get("taps")) is int]
    result["hot_water_taps"] = sum(taps) if taps else None
    rounds = [day["keep_warm_rounds"] for day in week if type(day.get("keep_warm_rounds")) is int]
    result["keep_warm_m3"] = _round(_sum(week, "keep_warm_m3"), 2) if rounds or _sum(week, "keep_warm_m3") else None
    result["keep_warm_rounds"] = sum(rounds) if rounds else None
    if least is not None:
        result.update(opentherm=True, burner_least_source=least.source, burner_least_rough=bool(estimate and is_rough(least)),
                      keep_warm_kwh=_round(_sum(week, "keep_warm_kwh"), 1))
        if update_week(week, before):
            result["update_week"] = True
    # WP15: the gas meter's rise beyond the boiler's gas (a hob, a gas fire); only on days measured with a meter.
    other = _sum([day for day in week if day.get("meter")], "other_m3")
    result["other_m3"] = _round(other, 2) if other >= 0.05 else None
    # A storage tank (1.4.2): its charges; its gas is hot water only, so there is no keeping-warm part.
    charges = [day["charges"] for day in week if type(day.get("charges")) is int]
    result["tank_charges"] = sum(charges) if charges else None
    nights = [] if night_opentherm else [value for day in week for value in (day.get("nights") or {}).values()]
    if night_opentherm:
        result["night_opentherm"] = True
    result["night_saving_m3"] = _round(sum(m3 for m3, _ in nights), 2) if nights else None
    money = [money for m3, money in nights if m3 and money is not None]
    if nights and money:
        result["night_saving_money"] = _round(sum(money), 2)
    elif nights and price is not None and result["night_saving_m3"]:
        result["night_saving_money"] = _round(result["night_saving_m3"] * price, 2)
    else:
        result["night_saving_money"] = None
    result["currency"] = currency
    keys = {date.fromordinal(today.toordinal() - i).isoformat() for i in range(WEEK_DAYS)}
    minutes = [value for key, value in (comfort or {}).items() if key in keys]
    result["missed_comfort_hours"] = _round(sum(minutes) / 60, 1) if minutes else None
    return result


def message(result, advice_titles, lang):
    """The notification text of figures() and the current advice titles, in English or Dutch."""
    t = TEXT[lang]

    def n(value):
        return fmt(value, lang)
    lines = [t["period"].format(start=result["period_start"], end=result["period_end"])]
    if result["method"] == "none":
        lines.append(t["no_gas"])
    else:
        kwh = result["unit"] == "kWh"
        about = result.get("burner_least_rough") is True  # 1.4.14: whole kWh, "rough estimate" in the line itself
        for kind in ("heating", "hot_water"):
            line = t[f"{kind}_{'rough' if about else 'kwh' if kwh else 'm3'}"].format(
                m3=n(result[f"{kind}_m3"]), kwh=n(round(result[f"{kind}_kwh"]) if about else result[f"{kind}_kwh"]),
                hours=n(result[f"{kind}_hours"]))
            if kind == "hot_water" and result["hot_water_taps"] is not None:
                line += t["taps"].format(taps=n(result["hot_water_taps"]))
            if kind == "hot_water" and result.get("keep_warm_m3") and about:
                line += t["keep_warm_rough"].format(kwh=n(round(result["keep_warm_kwh"])), rounds=n(result["keep_warm_rounds"] or 0))
            elif kind == "hot_water" and result.get("keep_warm_m3") and not kwh:
                line += t["keep_warm"].format(m3=n(result["keep_warm_m3"]), rounds=n(result["keep_warm_rounds"] or 0))
            if kind == "hot_water" and result.get("tank_charges") is not None:
                charges = t["charges"].format(charges=n(result["tank_charges"]))
                # Both only in a week in which the boiler got its tank: a fourth sentence, so a paragraph of its own.
                line += "\n\n" + charges.strip() if result.get("keep_warm_m3") else charges
            lines.append(line)
        if result.get("other_m3") and not kwh:
            lines.append(t["other"].format(m3=n(result["other_m3"])))
        if result["heating_share_pct"] is not None:
            share = t["share"].format(share=n(result["heating_share_pct"]))
            change = result["change_pct"]
            if change is not None:
                share += " " + (t["same"] if abs(change) < 3 else
                                t["less" if change < 0 else "more"].format(change=n(abs(change))))
            lines.append(share)
    if result["night_saving_m3"] is not None:
        if result["night_saving_m3"] > 0:
            line = t["night_saving"].format(m3=n(result["night_saving_m3"]))
            if result["night_saving_money"] is not None:
                line += t["night_money"].format(money=n(result["night_saving_money"]), currency=result["currency"])
            lines.append(line)
        else:
            lines.append(t["night_best"])
    elif result.get("night_opentherm"):
        lines.append(t["night_opentherm"])
    if result.get("missed_comfort_hours") is not None:
        hours = result["missed_comfort_hours"]
        lines.append(t["comfort"].format(hours=n(hours)) if hours > 0 else t["comfort_none"])
    if advice_titles:
        lines.append(t["advice"] + "\n" + "\n".join(f"- {title}" for title in advice_titles[:TOP_ADVICE]))
    else:
        lines.append(t["no_advice"])
    if result["method"] != "none":
        basis = t["estimate_opentherm" if result.get("opentherm") and result["method"] == "estimate" else result["method"]]
        if result["rough"]:
            basis += t["rough"]
        if result["days_observed"] < WEEK_DAYS - 0.5:
            basis += (" " if result["rough"] else "\n\n") + t["partial"].format(days=n(result["days_observed"]))
        lines.append(basis)
        if result.get("update_week"):
            lines.append(t["update_week"])
    lines.append(t["advice_only"])
    return "\n\n".join(lines)


def weekly_summary(records, today, advice_titles, lang, **context):
    """figures() with the advice titles, a title and the message."""
    result = figures(records, today, **context)
    result["advice"] = list(advice_titles[:TOP_ADVICE])
    result["title"] = TEXT[lang]["title"]
    result["message"] = message(result, advice_titles, lang)
    return result
