"""Logbook lines: the reason when a heating problem begins (heating_problem.py, L98), and for the boiler's message history (boiler_history.py): one when a message starts, one when it ends, and
one the first time an unknown code shows (never again for that code).

Written in the language Home Assistant runs in, from the stored key of the message, so a table that is corrected later
corrects the old lines too: "Ketel meldt storing 6A: geen vlam na het ontsteken" and, hours later, "Ketel storing 6A,
geen vlam na het ontsteken: voorbij na 2 uur 33 minuten"; "Ketel toont voor het eerst code 9Z; die staat niet in de
lijst van deze ketel, wat normaal bedrijf kan zijn".
"""
from homeassistant.core import callback

from .boiler_history import EVENT, EVENT_UNKNOWN, log_message
from .const import DOMAIN
from .heating_problem import EVENT_PROBLEM, problem_line


@callback
def async_describe_events(hass, async_describe_event):
    @callback
    def describe(event):
        data = event.data
        name, message = log_message(data, hass.config.language)
        line = {"name": name, "message": message}
        if data.get("entity_id"):
            line["entity_id"] = data["entity_id"]
        return line

    @callback
    def describe_problem(event):
        name, message = problem_line(event.data, hass.config.language)
        line = {"name": name, "message": message}
        if event.data.get("entity_id"):
            line["entity_id"] = event.data["entity_id"]
        return line

    async_describe_event(DOMAIN, EVENT_PROBLEM, describe_problem)
    async_describe_event(DOMAIN, EVENT, describe)
    async_describe_event(DOMAIN, EVENT_UNKNOWN, describe)
