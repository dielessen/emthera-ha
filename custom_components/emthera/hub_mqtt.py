"""Home Assistant's own MQTT broker, as a Hub needs it (WP2, 1.4.10: EISEN-EERSTE-HUIS point 2).

The Hub connection form asks for an MQTT user name and password, and shows the broker address the Hub will get, filled
in and open to change. Home Assistant checks the login at exactly that address and port first, and then puts address,
port and login on the Hub in the same save as the link (e32_link.room_plan_link).
The address filled in is the one in Home Assistant's MQTT entry when the Hub can use it (hub_can_use). A name without a
dot (the Mosquitto add-on as core-mosquitto, localhost, a container's service name) or a loopback address only works on
Home Assistant's own machine: the form then shows Home Assistant's own address in the house network. When Home
Assistant cannot tell (MQTT over websockets or with certificates, which the Hub does not speak; no house address; an
address the Hub cannot use), the field is empty and must be filled in. Nothing here is stored; the password is never
logged or shown.
"""
from __future__ import annotations

import contextlib
import ipaddress
import re
import time
from dataclasses import dataclass, field

MISSING, NOT_RUNNING, READY = "missing", "not_running", "ready"
LOGIN_OK, LOGIN_REFUSED, LOGIN_UNREACHABLE = "ok", "refused", "unreachable"
DEFAULT_PORT = 1883
# Seconds for the broker's answer to the login (the connection itself: paho-mqtt's own 5 s).
LOGIN_WAIT = 5
HOST_MAX = 253  # the Hub's limit for the broker address (firmware ConfigBackup)
_HOST = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?")
# The broker's answers that mean "this user name or password is refused" (MQTT 3.1.1 codes 4 and 5; paho-mqtt 2 gives
# them as the MQTT 5 reason codes 134 and 135).
_REFUSED = frozenset((4, 5, 134, 135))


@dataclass(frozen=True)
class HomeAssistantBroker:
    """Home Assistant's broker: its state, the address in its MQTT entry, and the address the form fills in."""

    state: str
    host: str | None = None       # the broker as Home Assistant's MQTT entry names it
    port: int = DEFAULT_PORT
    hub_host: str | None = None   # filled in for the Hub, one it can use (hub_can_use); None: the user fills it in

    @property
    def hub_text(self):
        """The broker address as the form fills it in ("name" or "name:port"), or None."""
        return broker_text(self.hub_host, self.port) if self.hub_host else None


@dataclass(frozen=True)
class HubBroker:
    """The MQTT broker and login Home Assistant puts on the Hub; kept in the form only, never stored."""

    host: str
    port: int
    username: str
    password: str = field(repr=False)


def broker_text(host, port):
    """The broker address as the form shows it: the name or number, with ":port" when it is not 1883."""
    return host if port == DEFAULT_PORT else f"{host}:{port}"


def _localhost(labels):
    return labels[0] == "localhost" or labels[-1] == "localhost"


def hub_can_use(host):
    """True for a broker address the Hub can reach: an IPv4 number in a network (not loopback, link-local, multicast,
    unspecified or reserved), or a name with a dot that a DNS server can answer.

    The Hub takes an IPv4 number or looks the name up (firmware ModernTransport); it has no IPv6. A name without a dot
    (core-mosquitto, localhost, a container's service name) only resolves on Home Assistant's own machine (R3)."""
    if type(host) is not str or not host or len(host) > HOST_MAX or _HOST.fullmatch(host) is None:
        return False
    name = host.lower()
    try:
        address = ipaddress.IPv4Address(name)
    except ValueError:
        labels = name.split(".")
        # No dot, an empty label, or a last label of digits only (a number that is no IPv4 address: 1.2.3, 300.1.1.1).
        return len(labels) > 1 and "" not in labels and not labels[-1].isdigit() and not _localhost(labels)
    return not (address.is_loopback or address.is_unspecified or address.is_link_local or address.is_multicast
                or address.is_reserved)


def _beside_home_assistant(host):
    """A broker name only Home Assistant's own machine knows (no dot, localhost) or a loopback address: the broker
    runs beside Home Assistant, so the Hub reaches it at Home Assistant's own address."""
    name = host.lower()
    try:
        address = ipaddress.ip_address(name)
    except ValueError:
        return "." not in name or _localhost(name.split("."))
    return address.is_loopback or address.is_unspecified


def broker_from_entry(entry, house_address):
    """The broker of Home Assistant's MQTT entry (its data and options, as the MQTT integration reads them).

    house_address: Home Assistant's own address in the house network, or None."""
    from homeassistant.config_entries import ConfigEntryState
    if entry is None:
        return HomeAssistantBroker(MISSING)
    if entry.disabled_by is not None or entry.state is not ConfigEntryState.LOADED:
        return HomeAssistantBroker(NOT_RUNNING)
    conf = {**(entry.data or {}), **(entry.options or {})}
    host, port = conf.get("broker"), conf.get("port", DEFAULT_PORT)
    if type(host) is not str or not host.strip() or type(port) is not int or not 1 <= port <= 65535:
        return HomeAssistantBroker(READY)
    host = host.strip()
    plain = conf.get("transport", "tcp") == "tcp" and not conf.get("certificate") and not conf.get("client_cert")
    if not plain:
        hub_host = None  # websockets or certificates: the Hub speaks plain MQTT only
    elif hub_can_use(host):
        hub_host = host
    elif _beside_home_assistant(host) and hub_can_use(house_address):
        hub_host = house_address
    else:
        hub_host = None  # an address the Hub cannot use (IPv6, link-local), or no house address: the user fills it in
    return HomeAssistantBroker(READY, host, port, hub_host)


async def async_house_address(hass):
    """Home Assistant's own IPv4 address in the house network (the network integration's), or None."""
    try:
        from homeassistant.components import network
        address = ipaddress.ip_address(await network.async_get_source_ip(hass))
    except Exception:  # noqa: BLE001 - no network information: the form asks for the broker's address
        return None
    if address.version != 4 or address.is_loopback or address.is_unspecified or address.is_link_local:
        return None
    return str(address)


async def async_find_broker(hass):
    """Home Assistant's broker, from its MQTT entry."""
    from homeassistant.config_entries import ConfigEntryState
    entries = hass.config_entries.async_entries("mqtt")
    entry = entries[0] if entries else None
    loaded = entry is not None and entry.disabled_by is None and entry.state is ConfigEntryState.LOADED
    return broker_from_entry(entry, await async_house_address(hass) if loaded else None)


async def async_home_assistant_broker(hass):
    """The broker the Hub connection form uses (the tests stand in for it here: tests_native/conftest.py)."""
    return await async_find_broker(hass)


def parse_broker(text):
    """(host, port) from what the user typed: a name or IPv4 number, ":port" when it is not 1883; else None."""
    if type(text) is not str:
        return None
    text = text.strip()
    if text.count(":") > 1:
        return None  # an IPv6 address: the Hub takes a name or an IPv4 number
    host, colon, port = text.partition(":")
    if not host or len(host) > HOST_MAX or _HOST.fullmatch(host) is None:
        return None
    if not colon:
        return host, DEFAULT_PORT
    if not port.isdigit() or not 1 <= int(port) <= 65535:
        return None
    return host, int(port)


def try_login(host, port, username, password):
    """LOGIN_OK, LOGIN_REFUSED (the broker refuses this user name or password) or LOGIN_UNREACHABLE (no answer).

    Blocking, with paho-mqtt as Home Assistant's MQTT integration uses it: run it in an executor. Nothing is
    published or subscribed; the session ends at once."""
    import paho.mqtt.client as paho
    answers = []
    client = paho.Client(paho.CallbackAPIVersion.VERSION2, protocol=paho.MQTTv311)
    client.username_pw_set(username, password)
    client.on_connect = lambda _client, _userdata, _flags, reason, _properties: answers.append(reason)
    try:
        client.connect(host, port, keepalive=10)
        deadline = time.monotonic() + LOGIN_WAIT
        while not answers and time.monotonic() < deadline:
            client.loop(timeout=0.2)
    except (OSError, ValueError):
        return LOGIN_UNREACHABLE
    finally:
        with contextlib.suppress(Exception):  # noqa: BLE001 - ending a session that may never have started
            client.disconnect()
    if not answers:
        return LOGIN_UNREACHABLE
    code = getattr(answers[0], "value", answers[0])
    if code == 0:
        return LOGIN_OK
    return LOGIN_REFUSED if code in _REFUSED else LOGIN_UNREACHABLE


async def async_check_login(hass, host, port, username, password):
    """try_login off the event loop."""
    return await hass.async_add_executor_job(try_login, host, port, username, password)
