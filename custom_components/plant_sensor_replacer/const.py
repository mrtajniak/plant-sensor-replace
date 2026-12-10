"""Constants for Plant Sensor Replacer."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.const import LIGHT_LUX, PERCENTAGE, UnitOfConductivity

DOMAIN = "plant_sensor_replacer"

CONF_SOURCE_ENTITY = "source_entity_id"
CONF_SENSOR_TYPE = "sensor_type"
CONF_LINK_DEVICE = "link_device"
CONF_HIDE_SOURCE = "hide_source"

ATTR_SOURCE_ENTITY = "source_entity_id"

TYPE_MOISTURE = "moisture"
TYPE_TEMPERATURE = "temperature"
TYPE_ILLUMINANCE = "illuminance"
TYPE_CONDUCTIVITY = "conductivity"


@dataclass(frozen=True, slots=True)
class SensorTypeDescription:
    """How a replaced sensor should present itself."""

    device_class: SensorDeviceClass
    # None = take the unit from the source entity (e.g. °C / °F for temperature).
    unit: str | None
    default_suffix: str
    icon: str | None = None


SENSOR_TYPES: dict[str, SensorTypeDescription] = {
    TYPE_MOISTURE: SensorTypeDescription(
        device_class=SensorDeviceClass.MOISTURE,
        unit=PERCENTAGE,
        default_suffix="Soil moisture",
        icon="mdi:water-percent",
    ),
    TYPE_TEMPERATURE: SensorTypeDescription(
        device_class=SensorDeviceClass.TEMPERATURE,
        unit=None,
        default_suffix="Soil temperature",
    ),
    TYPE_ILLUMINANCE: SensorTypeDescription(
        device_class=SensorDeviceClass.ILLUMINANCE,
        unit=LIGHT_LUX,
        default_suffix="Illuminance",
    ),
    TYPE_CONDUCTIVITY: SensorTypeDescription(
        device_class=SensorDeviceClass.CONDUCTIVITY,
        unit=UnitOfConductivity.MICROSIEMENS_PER_CM,
        default_suffix="Soil conductivity",
    ),
}
