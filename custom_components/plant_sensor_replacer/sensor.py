"""Sensor platform for Plant Sensor Replacer."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_UNIT_OF_MEASUREMENT,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, State, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from . import get_config
from .const import (
    ATTR_SOURCE_ENTITY,
    CONF_LINK_DEVICE,
    CONF_SENSOR_TYPE,
    CONF_SOURCE_ENTITY,
    SENSOR_TYPES,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the replaced sensor for this entry."""
    async_add_entities([ReplacedPlantSensor(hass, entry)])


def _source_device_info(hass: HomeAssistant, source: str) -> DeviceInfo | None:
    """Return DeviceInfo pointing at the source entity's device, if any."""
    reg_entry = er.async_get(hass).async_get(source)
    if reg_entry is None or reg_entry.device_id is None:
        return None
    device = dr.async_get(hass).async_get(reg_entry.device_id)
    if device is None or not (device.identifiers or device.connections):
        return None
    return DeviceInfo(identifiers=device.identifiers, connections=device.connections)


class ReplacedPlantSensor(SensorEntity):
    """Mirror of a source sensor, re-labelled as a soil sensor."""

    _attr_should_poll = False
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        config = get_config(entry)
        self._source: str = config[CONF_SOURCE_ENTITY]
        description = SENSOR_TYPES[config[CONF_SENSOR_TYPE]]
        self._fixed_unit = description.unit

        self._attr_name = entry.title
        self._attr_unique_id = entry.entry_id
        self._attr_device_class = description.device_class
        # Temperature takes its unit from the source; assume °C until we see it.
        self._attr_native_unit_of_measurement = (
            description.unit or UnitOfTemperature.CELSIUS
        )
        if description.icon:
            self._attr_icon = description.icon
        self._attr_extra_state_attributes = {ATTR_SOURCE_ENTITY: self._source}
        self._attr_available = False

        if config.get(CONF_LINK_DEVICE, True):
            self._attr_device_info = _source_device_info(hass, self._source)

    async def async_added_to_hass(self) -> None:
        """Start following the source entity."""
        self.async_on_remove(
            async_track_state_change_event(
                self.hass, [self._source], self._async_source_changed
            )
        )
        self._update_from_state(self.hass.states.get(self._source))

    @callback
    def _async_source_changed(self, event: Event[EventStateChangedData]) -> None:
        self._update_from_state(event.data["new_state"])
        self.async_write_ha_state()

    @callback
    def _update_from_state(self, state: State | None) -> None:
        if state is None or state.state == STATE_UNAVAILABLE:
            self._attr_available = False
            self._attr_native_value = None
            return

        self._attr_available = True

        if self._fixed_unit is None:
            # Temperature: keep the source's unit so HA converts correctly.
            unit: Any = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
            self._attr_native_unit_of_measurement = unit or UnitOfTemperature.CELSIUS

        if state.state == STATE_UNKNOWN:
            self._attr_native_value = None
            return

        try:
            self._attr_native_value = float(state.state)
        except (TypeError, ValueError):
            self._attr_native_value = None
