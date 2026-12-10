"""Config flow for Plant Sensor Replacer."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er, selector

from . import set_source_hidden
from .const import (
    CONF_HIDE_SOURCE,
    CONF_LINK_DEVICE,
    CONF_SENSOR_TYPE,
    CONF_SOURCE_ENTITY,
    DOMAIN,
    SENSOR_TYPES,
    TYPE_MOISTURE,
)

SOURCE_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain="sensor")
)


class PlantSensorReplacerConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            source = user_input[CONF_SOURCE_ENTITY]
            sensor_type = user_input[CONF_SENSOR_TYPE]
            self._async_abort_entries_match(
                {CONF_SOURCE_ENTITY: source, CONF_SENSOR_TYPE: sensor_type}
            )

            if (
                self.hass.states.get(source) is None
                and er.async_get(self.hass).async_get(source) is None
            ):
                errors[CONF_SOURCE_ENTITY] = "entity_not_found"
            else:
                title = (user_input.get(CONF_NAME) or "").strip()
                if not title:
                    state = self.hass.states.get(source)
                    base = state.name if state else source
                    title = f"{base} {SENSOR_TYPES[sensor_type].default_suffix}"

                return self.async_create_entry(
                    title=title,
                    data={
                        CONF_SOURCE_ENTITY: source,
                        CONF_SENSOR_TYPE: sensor_type,
                    },
                    options={
                        CONF_LINK_DEVICE: user_input[CONF_LINK_DEVICE],
                        CONF_HIDE_SOURCE: user_input[CONF_HIDE_SOURCE],
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_ENTITY): SOURCE_SELECTOR,
                vol.Required(CONF_SENSOR_TYPE, default=TYPE_MOISTURE): (
                    selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=list(SENSOR_TYPES),
                            translation_key=CONF_SENSOR_TYPE,
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    )
                ),
                vol.Optional(CONF_NAME): selector.TextSelector(),
                vol.Required(CONF_LINK_DEVICE, default=True): selector.BooleanSelector(),
                vol.Required(CONF_HIDE_SOURCE, default=False): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return PlantSensorReplacerOptionsFlow()


class PlantSensorReplacerOptionsFlow(OptionsFlow):
    """Change source entity / linking / hiding after setup."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        current = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            old_source = current[CONF_SOURCE_ENTITY]
            if user_input[CONF_SOURCE_ENTITY] != old_source:
                # Don't leave the previous source hidden behind.
                set_source_hidden(self.hass, old_source, False)
            return self.async_create_entry(data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_SOURCE_ENTITY): SOURCE_SELECTOR,
                vol.Required(CONF_LINK_DEVICE): selector.BooleanSelector(),
                vol.Required(CONF_HIDE_SOURCE): selector.BooleanSelector(),
            }
        )
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                schema,
                {
                    CONF_SOURCE_ENTITY: current[CONF_SOURCE_ENTITY],
                    CONF_LINK_DEVICE: current.get(CONF_LINK_DEVICE, True),
                    CONF_HIDE_SOURCE: current.get(CONF_HIDE_SOURCE, False),
                },
            ),
        )
