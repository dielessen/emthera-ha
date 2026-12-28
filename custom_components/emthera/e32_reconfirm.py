"""Repairs: "Confirm the takeover again" (beta.23, review S3; reasons since E32 1.4.6).

The Hub controlled the boiler, but its stored confirmation no longer holds, so it does not take over again until the owner confirms
once more that it may control the boiler (``active.reconfirm_required`` in the heating status). Normally the Hub remembers the
confirmation also after an update (since 1.4.6, FW-TAKEOVER-KEEP); this is the case where it could not. Until the owner confirms, the
Hub asks the boiler nothing, or holds it low against frost. This is a fault that needs the owner, so it is a Repair; it clears by
itself once confirmed. The Repair offers that one confirmation (``POST /config/heating/handover`` with ``thermostat_disconnected``
true); the Hub checks it again (its firmware gate, the plan active) and answers with its active-control status. The Hub's page
Boiler test and takeover confirms too.

R13 P13: every place that says the Hub waits for the confirmation tells one story (``STORY``, ``story_text``): the Hub waits for your
confirmation and why (``active.reconfirm_reason``: ``firmware`` or no reason, ``boiler_changed``, ``route_changed``,
``boiler_not_identified`` and ``record_unreadable``), what it means for the house (nothing asked, or low against frost, from
``request.sent_flow_c`` and ``frost_wanted``), and what you do. The line on the card and the sensor say "open the Hub page"; the dialog
has its own button and says what the button passes on: no other thermostat is connected (the old one is disconnected, when the Hub
ever heard one: ``active.thermostat_seen``). The issue keys ``reconfirm_takeover*`` only name the title; their dialog text is ``{story}``.
"""
from __future__ import annotations

from homeassistant.components.repairs import RepairsFlow
from homeassistant.core import callback
from homeassistant.helpers import issue_registry as ir

from .const import DOMAIN

RECONFIRM_ISSUE = "reconfirm_takeover"
# The same issue in the words of a home whose E32 once heard another thermostat on the boiler bus.
RECONFIRM_THERMOSTAT_KEY = "reconfirm_takeover_thermostat"
# E32 1.4.6: why it asks again -> the issue's words (any other reason: the update words).
REASON_KEYS = {"boiler_changed": "reconfirm_takeover_boiler", "route_changed": "reconfirm_takeover_route",
               "boiler_not_identified": "reconfirm_takeover_unchecked", "record_unreadable": "reconfirm_takeover_unchecked"}
# The E32's refusals -> this flow's errors (plan_not_active ends it); anything else: not reachable.
REFUSALS = {"active_mode_not_released": "reconfirm_not_released"}


def issue_id(entry):
    return f"{RECONFIRM_ISSUE}_{entry.entry_id}"


def _active(hub):
    active = getattr(hub, "active", None)
    if type(active) is not dict:
        status = getattr(hub, "status", None) or {}
        active = status.get("active") if type(status) is dict else None
    return active if type(active) is dict else None


def reconfirm_required(hub):
    """Whether the E32 waits for the owner to confirm the takeover again after an update."""
    active = _active(hub)
    return active is not None and active.get("reconfirm_required") is True


def thermostat_seen(hub):
    """Whether the E32 ever heard another controller ask the boiler for heat (E32 rc.3; older firmware: no)."""
    active = _active(hub)
    return active is not None and active.get("thermostat_seen") is True


def reconfirm_reason(hub):
    """Why the E32 asks again (E32 1.4.6); None from older firmware or while it does not ask."""
    active = _active(hub)
    reason = active.get("reconfirm_reason") if active is not None else None
    return reason if type(reason) is str else None


def translation_key(hub):
    """The issue's words: the E32's reason, else the update words, with the old thermostat only when it heard one."""
    reason_key = REASON_KEYS.get(reconfirm_reason(hub))
    if reason_key:
        return reason_key
    return RECONFIRM_THERMOSTAT_KEY if thermostat_seen(hub) else RECONFIRM_ISSUE


# R13 P13: one story for every place that says the Hub waits for the new confirmation (the line on the card and the sensor, the Repairs
# dialog): what is going on and why, what it means for the house, and what you do. Same words, EN and NL, as the Hub's card.
STORY = {
    "nl": {
        "head": "De Hub wacht op je bevestiging.",
        "update": "De Hub onthoudt normaal ook na een update dat hij je ketel mag regelen. Deze keer lukte dat niet. Daarom moet je het één keer opnieuw bevestigen.",
        "boiler_changed": "De Hub hoort een andere ketel dan de ketel die je bevestigde. Daarom moet je opnieuw bevestigen dat hij je ketel mag regelen.",
        "route_changed": "De Hub praat nu anders met je ketel dan toen je bevestigde. Daarom moet je opnieuw bevestigen dat hij je ketel mag regelen.",
        "unchecked": "De Hub kon niet nagaan of het nog dezelfde ketel is. Daarom moet je opnieuw bevestigen dat hij je ketel mag regelen.",
        "none": "Tot die tijd vraagt hij de ketel geen warmte, en kan je huis afkoelen.",
        "frost": "Tot die tijd houdt hij je huis niet op temperatuur. In een ruimte is het kouder dan 8 °C. Daarom laat hij de ketel wel op een lage stand stoken.",
        "unknown": "Tot die tijd houdt hij je ruimtes niet op temperatuur.",
        "page": "Bevestig het bij Reparaties in Home Assistant of op de pagina van de Hub.",
        "page_thermostat": "Haal eerst de stekker van de ketel eruit. Kijk of je oude thermostaat nog los is van de ketel.\n\n"
                           "Steek de stekker van de ketel er weer in.\n\nBevestig het daarna bij Reparaties in Home Assistant of op de pagina van de Hub.",
        "below": "Met je bevestiging zeg je dat er geen andere thermostaat op de ketel is aangesloten.\n\n"
                 "Haal eerst de stekker van de ketel eruit. Kijk of je oude thermostaat nog los is.\n\n"
                 "Steek de stekker van de ketel er weer in.\n\nBevestig het daarna hieronder of op de pagina van de Hub.",
        "below_thermostat": "Met je bevestiging zeg je dat je oude thermostaat los is van de ketel.\n\n"
                            "Haal eerst de stekker van de ketel eruit. Kijk of je oude thermostaat nog los is van de ketel.\n\n"
                            "Steek de stekker van de ketel er weer in.\n\nBevestig het daarna hieronder of op de pagina van de Hub.",
    },
    "en": {
        "head": "The Hub is waiting for your confirmation.",
        "update": "Normally the Hub remembers that it may control your boiler, also after an update. This time it could not. So you have to confirm it once more.",
        "boiler_changed": "The Hub hears another boiler than the one you confirmed. So you have to confirm again that it may control your boiler.",
        "route_changed": "The Hub now talks to your boiler differently than when you confirmed. So you have to confirm again that it may control your boiler.",
        "unchecked": "The Hub could not check whether it is still the same boiler. So you have to confirm again that it may control your boiler.",
        "none": "Until then it does not ask the boiler for heat, and your house can cool down.",
        "frost": "Until then it does not keep your house at the wanted temperature. A room is colder than 8 °C. So it does run the boiler on a low setting.",
        "unknown": "Until then it does not keep your rooms at temperature.",
        "page": "Confirm it under Repairs in Home Assistant or on the Hub page.",
        "page_thermostat": "First unplug the boiler. Check that your old thermostat is still disconnected from the boiler.\n\n"
                           "Plug the boiler in again.\n\nThen confirm it under Repairs in Home Assistant or on the Hub page.",
        "below": "By confirming you say that no other thermostat is connected to the boiler.\n\n"
                 "First unplug the boiler. Check that your old thermostat is still disconnected.\n\n"
                 "Plug the boiler in again.\n\nThen confirm it below or on the Hub page.",
        "below_thermostat": "By confirming you say that your old thermostat is disconnected from the boiler.\n\n"
                            "First unplug the boiler. Check that your old thermostat is still disconnected from the boiler.\n\n"
                            "Plug the boiler in again.\n\nThen confirm it below or on the Hub page.",
    },
}
STORY_WHY = {"boiler_changed": "boiler_changed", "route_changed": "route_changed", "boiler_not_identified": "unchecked",
             "record_unreadable": "unchecked"}


def story_facts(hub):
    """{"why": update|boiler_changed|route_changed|unchecked, "effect": none|frost|unknown, "thermostat": bool} of the Hub now.

    The effect for the house: ``request.sent_flow_c`` above 0 is the low setting against frost, 0 or empty on a Hub that says
    ``frost_wanted`` is nothing asked, and a Hub of 1.4.12 (no ``frost_wanted``) cannot say it: the sentence true in both cases."""
    status = getattr(hub, "status", None)
    request = status.get("request") if type(status) is dict else None
    request = request if type(request) is dict else {}
    sent = request.get("sent_flow_c")
    if type(request.get("frost_wanted")) is not bool:
        effect = "unknown"
    elif type(sent) in (int, float) and sent > 0:
        effect = "frost"
    else:
        effect = "none"
    return {"why": STORY_WHY.get(reconfirm_reason(hub), "update"), "effect": effect, "thermostat": thermostat_seen(hub)}


def story_text(lang, why, effect, thermostat, do):
    """The story in words: ``do`` is "page" (the line on the card and sensor) or "below" (the Repairs dialog has its own button)."""
    words = STORY.get(lang, STORY["en"])
    parts = (words["head"], words[why], words[effect], words[do + ("_thermostat" if thermostat else "")])
    # An empty line between the parts: no paragraph has more than three sentences.
    return "\n\n".join(parts)


def story(hub, lang, do):
    return story_text(lang, do=do, **story_facts(hub))


def dialog_story(text, lang):
    """EISEN-KLEIN-8 chapter 14 (V8): the story of the Repairs dialog with at most six sentences in sight: the reason and what it
    means for the house behind "Explanation"; the head and what you do (the boiler plug, the thermostat) stay."""
    from .heating_problem import FOLD_TITLE
    head, why, effect, *do = text.split("\n\n")
    title = FOLD_TITLE[lang if lang in FOLD_TITLE else "en"]["more"]
    return "\n\n".join((head, f"<details><summary>{title}</summary>", why, effect, "</details>", *do))


@callback
def update_reconfirm_issue(hass, entry, hub):
    """Raise the issue while the E32 asks for it, remove it once answered (kept during an outage)."""
    if not hub.fresh:
        return
    registry, key = ir.async_get(hass), issue_id(entry)
    if not reconfirm_required(hub):
        if registry.async_get_issue(DOMAIN, key) is not None:
            ir.async_delete_issue(hass, DOMAIN, key)
        return
    words, existing = translation_key(hub), registry.async_get_issue(DOMAIN, key)
    if existing is None or existing.translation_key != words:  # new, another reason, or a thermostat heard since
        ir.async_create_issue(hass, DOMAIN, key, is_fixable=True, is_persistent=False,
                              severity=ir.IssueSeverity.WARNING, translation_key=words,
                              data={"entry_id": entry.entry_id})


async def async_handover(link, disconnected):
    """POST the handover over the room-plan link's stored connection; waits for a free E32 web session."""
    return await link.async_call(lambda client: client.async_handover(disconnected), write=True)


class ReconfirmTakeoverRepairFlow(RepairsFlow):
    """One confirmation: the E32 may control the boiler again (no other thermostat connected)."""

    def __init__(self, issue, data):
        self._issue, self._data = issue, data

    def _story(self, hub):
        from .heating_advice import language
        lang = language(self.hass)
        return {"story": dialog_story(story(hub, lang, "below"), lang)}

    async def async_step_init(self, user_input=None):
        # Home Assistant opens a repair with data={"issue_id": ...} as this step's input: never a submitted form.
        return await self.async_step_reconfirm_takeover()

    async def async_step_reconfirm_takeover(self, user_input=None):
        from .controller_link import ControllerLinkError, HeatingPlanRejected
        entry = self.hass.config_entries.async_get_entry(self._data.get("entry_id"))
        hub = self.hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get("heating_hub") if entry else None
        if hub is None or hub.plan is None:
            return self.async_abort(reason="e32_rooms_unavailable")
        if hub.fresh and not reconfirm_required(hub):
            ir.async_delete_issue(self.hass, DOMAIN, self._issue)
            return self.async_abort(reason="reconfirm_done")
        if user_input is None:
            return self.async_show_form(step_id="reconfirm_takeover", description_placeholders=self._story(hub))
        try:
            answer = await async_handover(hub.plan, True)
        except HeatingPlanRejected as err:
            if err.error == "plan_not_active":
                ir.async_delete_issue(self.hass, DOMAIN, self._issue)
                return self.async_abort(reason="reconfirm_plan_not_active")
            return self.async_show_form(step_id="reconfirm_takeover", description_placeholders=self._story(hub),
                                        errors={"base": REFUSALS.get(err.error, "e32_unreachable")})
        except ControllerLinkError as err:
            key = {"controller_password_change_required": "e32_password_change_required",  # Repairs: a new E32 password first
                   "controller_no_own_password": "e32_no_own_password"}.get(str(err), "e32_unreachable")
            return self.async_show_form(step_id="reconfirm_takeover", description_placeholders=self._story(hub),
                                        errors={"base": key})
        if type(answer) is not dict or type(answer.get("confirmation")) is not dict or answer.get("reconfirm_required"):
            return self.async_show_form(step_id="reconfirm_takeover", description_placeholders=self._story(hub),
                                        errors={"base": "reconfirm_unconfirmed"})
        ir.async_delete_issue(self.hass, DOMAIN, self._issue)
        return self.async_create_entry(data={})
