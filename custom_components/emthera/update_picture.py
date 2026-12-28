"""The Emthera mark of the update entities, on a light ground of its own (1.4.14).

Home Assistant gives every update entity the picture ``brand/icon.png``: the dark mark on a transparent ground, also on a dark
page (it has a ``dark_icon.png`` for its integration list, but an entity has one picture for every page). There only the orange
dot was seen. This picture is the same mark on a white disc: on a light page it looks as before, on a dark page it is readable.
"""
from __future__ import annotations

import logging

_LOGGER = logging.getLogger(__name__)
NAME = "emthera-mark.svg"
URL = f"/emthera/{NAME}"


async def async_serve(hass):
    """Serve the picture, once per run of Home Assistant. Never raises: without it Home Assistant's own picture stays."""
    from .week_planner import _async_serve
    if getattr(hass, "http", None) is None:
        return
    try:
        await _async_serve(hass, URL, NAME)
    except Exception:  # noqa: BLE001 - a picture never stops an update entity
        _LOGGER.debug("Emthera: the picture of the update entities could not be served", exc_info=True)


class Mark:
    """An UpdateEntity's picture: ours while it is served."""

    @property
    def entity_picture(self):
        from .week_planner import _SERVED_KEY
        return URL if URL in self.hass.data.get(_SERVED_KEY, ()) else super().entity_picture
