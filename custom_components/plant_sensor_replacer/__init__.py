"""Plant Sensor Replacer.

Wraps cheap soil sensors that report themselves as *air* humidity / temperature
into proper soil sensors (device_class ``moisture`` etc.), so they can be used
by the Plant integration.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import CONF_HIDE_SOURCE, CONF_SOURCE_ENTITY

PLATFORMS: list[Platform] = [Platform.SENSOR]


def get_config(entry: ConfigEntry) -> dict:
    """Return entry data with options applied on top."""
    return {**entry.data, **entry.options}


def set_source_hidden(hass: HomeAssistant, entity_id: str, hide: bool) -> None:
    """Hide/unhide the source entity, never touching a user-made hide."""
    registry = er.async_get(hass)
    reg_entry = registry.async_get(entity_id)
    if reg_entry is None:
        return
    if hide and reg_entry.hidden_by is None:
        registry.async_update_entity(
            entity_id, hidden_by=er.RegistryEntryHider.INTEGRATION
        )
    elif not hide and reg_entry.hidden_by is er.RegistryEntryHider.INTEGRATION:
        registry.async_update_entity(entity_id, hidden_by=None)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a replaced sensor from a config entry."""
    config = get_config(entry)
    set_source_hidden(
        hass, config[CONF_SOURCE_ENTITY], config.get(CONF_HIDE_SOURCE, False)
    )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Restore the source entity's visibility when the entry is deleted."""
    set_source_hidden(hass, get_config(entry)[CONF_SOURCE_ENTITY], False)
