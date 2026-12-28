"""The entities of a Zigbee thermometer of the Hub (zigbee_devices.py), made as those of a Bluetooth sensor."""
from __future__ import annotations

from datetime import timedelta

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import EntityCategory
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.util import dt as dt_util

from . import zigbee_devices as zigbee
from .heating_link import BleSensor

SAME_NAME = " (Zigbee)"


def device_name(hub, sensor):
    """The name of its device: the one every screen uses (zigbee_devices.shown_name). HA5: with "(Zigbee)" behind it when a Bluetooth
    sensor has the same one."""
    name, taken = sensor["name"], {str(other).casefold() for other in hub.devices("ble").values()}
    return name + SAME_NAME if name.casefold() in taken and not name.endswith(SAME_NAME) else name


class ZigbeeSensor(BleSensor):
    """One reading of a Zigbee thermometer paired with the Hub. The last reading stays while the thermometer is silent, with its age and
    what is wrong as attributes, as with a Bluetooth sensor; unavailable once the Hub gave no answer for STALE_SECONDS."""

    def __init__(self, hub, name, item, metric):
        self.device_key = name
        super().__init__(hub, item, metric)

    def _own_identity(self, hub, sensor):
        info = {"manufacturer": sensor.get("maker"), "model": sensor.get("model"), "sw_version": sensor.get("software")}
        return f"zigbee_{self.device_key}", DeviceInfo(
            identifiers={zigbee.device_identifier(hub.prefix, self.device_key)}, name=device_name(hub, sensor),
            **{key: value for key, value in info.items() if value})

    def _device_name(self, item, current):
        return device_name(self.hub, item)

    @property
    def sensor(self):
        device = zigbee.thermometers(self.hub).get(self.device_key)
        return zigbee.sensor_item(self.hub, self.device_key, device) if device is not None else None

    @property
    def available(self):
        return self.hub.fresh and self.sensor is not None and bool(zigbee.current(self.hub))

    def _write_token(self):
        return super()._write_token(), self.available

    @property
    def extra_state_attributes(self):
        sensor = self.sensor
        if sensor is None or not self.available:
            return None
        from .e32_valves import language
        lang = language(self.hass)
        said, note = zigbee.PROBLEMS[lang].get(sensor["problem"]), zigbee.short_problem(sensor, lang)
        # ``note``: the few words the dashboard shows behind the temperature (HA3)
        return {"age_s": sensor["age_s"], **({"problem": said} if said else {}), **({"note": note} if note else {})}

    @callback
    def _follow_name(self):
        """The name follows the Hub; the software follows the device (an update of the thermometer)."""
        super()._follow_name()
        sensor, device = self.sensor, getattr(self, "device_entry", None)
        if sensor is None or device is None or not sensor["software"]:
            return
        registry = dr.async_get(self.hass)
        now = registry.async_get(device.id)
        if now is not None and now.sw_version != sensor["software"]:
            registry.async_update_device(now.id, sw_version=sensor["software"])


class ZigbeeExtraSensor(ZigbeeSensor):
    """HA3: what the page of the device in Home Assistant says beside the readings (diagnostic)."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub, name, item, metric):
        self.device_key, self.sensor_id, self.metric = name, item["id"], metric
        suffix, device = self._own_identity(hub, item)
        self._attach(hub, f"e32_{suffix}_{metric}", device)
        self._attr_translation_key = f"zigbee_{metric}"

    extra_state_attributes = None


class ZigbeeLastHeard(ZigbeeExtraSensor):
    """The moment the Hub last heard the thermometer. It stays the same moment until the Hub hears it again; without a word of the Hub
    about it (the pairing is lost) the last known one stays."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_state_class = None
    _at = _moment = None

    @property
    def native_value(self):
        at = (self.sensor or {}).get("last_heard")
        if at is not None and (self._at is None or abs(at - self._at) > zigbee.SAME_MOMENT_SECONDS):
            self._at, self._moment = at, dt_util.utcnow().replace(microsecond=0) - timedelta(seconds=int(self.hub.clock() - at))
        return self._moment


class ZigbeeStatus(ZigbeeExtraSensor):
    """Whether the thermometer does its work, or the sentence that says why not (the words of its states in the translations)."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_state_class = None
    _attr_options = list(zigbee.STATUSES)

    @property
    def native_value(self):
        return (self.sensor or {}).get("status")


KINDS = {"last_heard": ZigbeeLastHeard, "status": ZigbeeStatus}
