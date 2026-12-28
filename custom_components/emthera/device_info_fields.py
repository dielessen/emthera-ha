"""Read a device info without the dictionary calls Home Assistant 2026.12 warns about.

DeviceInfo is a TypedDict (a plain dict) up to 2026.10 and a dataclass from 2026.12
(2026.11.0 and 2026.11.1 do not warn yet). A dataclass read with ``.get``, ``[...]``,
``.keys()``, ``.items()`` or ``**`` makes Home Assistant warn at start-up. These helpers read both forms without any of those
calls on the dataclass, and never name the old ``UNDEFINED`` import path.
"""

from collections.abc import Mapping
import dataclasses


KEYS = ("configuration_url", "connections", "default_manufacturer", "default_model", "default_name", "entry_type", "identifiers",
        "manufacturer", "model", "model_id", "name", "serial_number", "suggested_area", "sw_version", "hw_version",
        "translation_key", "translation_placeholders", "via_device", "via_device_id")


def info_fields(info):
    """The fields that are set on a device info, as a plain dict ({} for None).

    A dataclass field is "not set" when it still has its default (Home Assistant's own "not given" marker, whatever its
    class is called or where it is imported from). A TypedDict has no defaults: only its None values are left out.
    """
    if info is None:
        return {}
    if dataclasses.is_dataclass(info) and not isinstance(info, type):  # DeviceInfo from 2026.12: dictionary reads warn
        fields = {}
        for field in dataclasses.fields(info):
            value = getattr(info, field.name, None)
            if value is None or (field.default is not dataclasses.MISSING and value is field.default):
                continue
            fields[field.name] = value
        return fields
    if isinstance(info, Mapping):  # DeviceInfo up to 2026.10 is a dict (a TypedDict): no deprecation applies
        return {key: info[key] for key in info if info[key] is not None}
    getter = getattr(info, "get", None)  # another object that reads like a mapping but is not one
    if callable(getter):
        return {key: value for key in KEYS if (value := getter(key)) is not None}
    return {}


def info_field(info, key):
    """One field of a device info in any form, None when unset."""
    return info_fields(info).get(key)
