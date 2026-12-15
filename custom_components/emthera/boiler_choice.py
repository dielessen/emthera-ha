"""The boiler choice the Hub keeps (1.4.12): Home Assistant shows it and never changes it.

You choose your boiler on the Hub (the screen "Kies je ketel"). The Hub says the choice in the retained ``fw/config/boiler_choice``
(at most 512 bytes) and names this in its hello as ``boiler.choice.v1``. Every key is always there, ``null`` where there is nothing:
``schema`` (1), ``link`` (ems, opentherm or none), ``kind`` (classic, plus or opentherm), ``model`` and ``name`` (the row on EMS, the
family on OpenTherm), ``brand`` and ``number`` (OpenTherm), ``type`` (EMS: the type of the boiler, an id of the list in
ems_products.json; the Hub has no names of types, this list has).

What Home Assistant does with it:

- the line "Your boiler" in the settings panel (``BoilerChoice.shown``): the type, else the name of the row, else "Other EMS boiler",
  "Other EMS+ boiler" or "Other OpenTherm boiler", else "No boiler selected yet";
- the name of the boiler device (``naming``): the brand and type on EMS, the brand and family on OpenTherm, else the name it has
  without a choice;
- the explanation of display codes (``BoilerFieldCache.display_model``): the table of the type.

Where the choice comes from: a Hub that names ``boiler.choice.v1`` gives it in this message alone (an old boiler profile of an
earlier connection counts for nothing). A Hub without the feature (1.4.10, 1.4.11) gives the type as ``display_model`` in
``fw/config/boiler_profile``, which is read as before, but not on an OpenTherm Hub. Nothing of the choice is kept here: the Hub
holds it.
"""
import json
import re

from .unknown_parts import note

CAPABILITY = "boiler.choice.v1"
TOPIC = "fw/config/boiler_choice"
MAX_BYTES = 512
LINKS = ("ems", "opentherm", "none")
KINDS = ("classic", "plus", "opentherm")
KEYS = ("schema", "link", "kind", "model", "name", "brand", "number", "type")
TYPE_ID = re.compile(r"[a-z0-9-]{1,63}")   # an id of the list of types (public/boilers/catalog-v1.json)
NAME_LENGTH = 128
# Which kinds belong to which connection: one that does not is no kind.
KINDS_OF = {"ems": ("classic", "plus"), "opentherm": ("opentherm",), "none": ()}


def models():
    """{id: {"brand", "name", "selectable"}} of the list of types Home Assistant ships (ems_products.json)."""
    from .ems_devices import products
    found = products().get("boiler_models")
    return found if type(found) is dict else {}


def models_if_loaded():
    """The same without reading the file: {} until it was read (a text that may not wait for the disk)."""
    from .ems_devices import products_if_loaded
    found = (products_if_loaded() or {}).get("boiler_models")
    return found if type(found) is dict else {}


def _name(value):
    return value if type(value) is str and 0 < len(value) <= NAME_LENGTH else None


def validate(raw):
    """The message with every key, or ValueError when it cannot be this message: not JSON, not an object, over 512 bytes, a schema
    other than 1 or a ``link`` that is not ems, opentherm or none. Every other part is read on its own: a word or a value this
    version does not know is "no value" (told once, unknown_parts), a key it does not know is left out."""
    if not isinstance(raw, str) or not raw or len(raw.encode("utf-8")) > MAX_BYTES:
        raise ValueError("boiler choice bytes")
    try:
        value = json.loads(raw)
    except RecursionError:
        raise ValueError("boiler choice depth") from None
    schema = value.get("schema") if type(value) is dict else None
    if type(schema) is not int or schema != 1 or value.get("link") not in LINKS:
        raise ValueError("boiler choice schema")
    for key in value:
        if key not in KEYS:
            note(TOPIC, "key " + str(key))
    link = value["link"]
    result = {"schema": 1, "link": link, "kind": None, "model": None, "name": None, "brand": None, "number": None, "type": None}
    kind = value.get("kind")
    if kind is not None and kind not in KINDS_OF[link]:
        note(TOPIC, "kind")
    elif kind is not None:
        result["kind"] = kind
    for key in ("model", "name", "brand"):
        result[key] = _name(value.get(key))
        if value.get(key) is not None and result[key] is None:
            note(TOPIC, key)
    number = value.get("number")
    if type(number) is int and 1 <= number <= 254:
        result["number"] = number
    elif number is not None:
        note(TOPIC, "number")
    type_id = value.get("type")
    if type_id == "none":
        type_id = None   # the Hub's old call says "no type" this way
    if type(type_id) is str and TYPE_ID.fullmatch(type_id):
        if link == "ems":
            result["type"] = type_id   # a type is a name for an EMS boiler only
    elif type_id is not None:
        note(TOPIC, "type")
    if link == "none":
        result.update(kind=None, model=None, name=None, brand=None, number=None)
    return result


class BoilerChoice:
    """What a Hub says of the choice: its message, whether it has the feature, and the type of an older boiler profile."""

    def __init__(self):
        self.doc = None           # the last valid message
        self.feature = None       # the hello names boiler.choice.v1 (True), does not (False) or none was seen (None)
        self.profile_type = None  # display_model of fw/config/boiler_profile (a Hub without the feature)

    def __eq__(self, other):
        return isinstance(other, BoilerChoice) and (self.doc, self.feature, self.profile_type) == (other.doc, other.feature, other.profile_type)

    __hash__ = None

    @property
    def active(self):
        """The choice is read from the message: the hello names the feature, or none was seen and the message is here."""
        return self.feature is True or (self.feature is None and self.doc is not None)

    def accept(self, raw):
        """The retained message; empty clears it, an invalid one is ignored. True when what is known changed."""
        if raw in ("", b"", None):
            changed, self.doc = self.doc is not None, None
            return changed
        try:
            value = validate(raw)
        except (ValueError, TypeError):
            return False
        changed, self.doc = value != self.doc, value
        return changed

    def accept_profile_type(self, model):
        self.profile_type = model if type(model) is str and TYPE_ID.fullmatch(model) else None

    def type(self, link=None):
        """The id of the type, for the explanation of display codes: the message with the feature, else the boiler profile
        (not on an OpenTherm Hub, whose profile of an earlier connection counts for nothing)."""
        if self.active:
            return self.doc["type"] if self.doc else None
        return None if link == "opentherm" else self.profile_type

    def _entry(self, link):
        type_id = self.type(link)
        entry = models().get(type_id) if type_id else None   # an id the list does not (any more) know is no type
        return (type_id, entry) if type(entry) is dict and type(entry.get("name")) is str else (None, None)

    def shown(self, link=None, heard=True):
        """The line "Your boiler", language-neutral: {name, other, type, update}. ``name``: the type, else the name of the row or
        family; ``other``: ems, ems_plus or opentherm when a boiler was chosen that is not in a list; both None: nothing chosen.
        ``update``: this Hub cannot say the choice (it has no feature) and the integration has heard of it."""
        type_id, entry = self._entry(link)
        result = {"name": None, "other": None, "type": type_id, "update": heard and not self.active}
        doc = self.doc if self.active else None
        if entry is not None:
            result["name"] = entry["name"]
        elif doc is not None and doc["kind"] in KINDS_OF[doc["link"]] and doc["kind"] is not None:
            if doc["model"] and doc["name"]:
                brand = doc["brand"] if doc["kind"] == "opentherm" else None
                result["name"] = f"{brand} {doc['name']}" if brand else doc["name"]
            else:
                result["other"] = {"classic": "ems", "plus": "ems_plus", "opentherm": "opentherm"}[doc["kind"]]
        return result

    def naming(self, link=None):
        """The name of the boiler device {name, manufacturer, model}: the brand and type on EMS, the brand and family on OpenTherm;
        None in every other case (the device keeps the name it has without a choice, never the long name of a row)."""
        _type_id, entry = self._entry(link)
        if entry is not None:
            brand = entry.get("brand") if type(entry.get("brand")) is str else ""
            return {"name": entry["name"], "manufacturer": brand, "model": entry["name"].removeprefix(brand + " ") if brand else entry["name"]}
        doc = self.doc if self.active else None
        if doc is not None and doc["link"] == "opentherm" and doc["kind"] == "opentherm" and doc["model"] and doc["name"]:
            brand = doc["brand"]
            return {"name": f"{brand} {doc['name']}" if brand else doc["name"], "manufacturer": brand or "OpenTherm", "model": doc["name"]}
        return None
