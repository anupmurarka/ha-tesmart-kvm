"""Config flow for TESmart HDMI KVM Switch."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.core import callback

from .client import TesmartClient, TesmartConnectionError, TesmartProtocolError
from .const import (
    CONF_INPUT_NAMES,
    DEFAULT_INPUT_COUNT,
    DEFAULT_NAME,
    DEFAULT_PORT,
    DOMAIN,
    default_input_names,
)


def _user_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=defaults.get(CONF_HOST, "")): str,
            vol.Required(CONF_PORT, default=defaults.get(CONF_PORT, DEFAULT_PORT)): int,
            vol.Required(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME)): str,
        }
    )


async def _validate_connection(host: str, port: int) -> None:
    client = TesmartClient(host=host, port=port, input_count=DEFAULT_INPUT_COUNT)
    await client.async_get_active_input()


class TesmartConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for TESmart HDMI KVM Switch."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> TesmartOptionsFlow:
        """Return the options flow."""
        return TesmartOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial setup step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            name = user_input[CONF_NAME].strip() or DEFAULT_NAME
            try:
                await _validate_connection(host, port)
            except TesmartConnectionError:
                errors["base"] = "cannot_connect"
            except TesmartProtocolError:
                errors["base"] = "invalid_response"
            except Exception:
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(f"{host}:{port}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=name,
                    data={CONF_HOST: host, CONF_PORT: port, CONF_NAME: name},
                    options={CONF_INPUT_NAMES: default_input_names()},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_user_schema(user_input),
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Allow updating host/port/name if the switch moves."""
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input[CONF_PORT]
            name = user_input[CONF_NAME].strip() or entry.title
            try:
                await _validate_connection(host, port)
            except TesmartConnectionError:
                errors["base"] = "cannot_connect"
            except TesmartProtocolError:
                errors["base"] = "invalid_response"
            except Exception:
                errors["base"] = "unknown"
            else:
                return self.async_update_reload_and_abort(
                    entry,
                    title=name,
                    data_updates={CONF_HOST: host, CONF_PORT: port, CONF_NAME: name},
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=_user_schema(user_input or dict(entry.data)),
            errors=errors,
        )


class TesmartOptionsFlow(OptionsFlow):
    """Customize input port labels (1..8)."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage input label options."""
        current = list(
            self.config_entry.options.get(CONF_INPUT_NAMES, default_input_names())
        )
        while len(current) < DEFAULT_INPUT_COUNT:
            current.append(f"Input {len(current) + 1}")

        if user_input is not None:
            names = [
                (user_input.get(f"input_{idx}") or f"Input {idx}").strip()
                for idx in range(1, DEFAULT_INPUT_COUNT + 1)
            ]
            return self.async_create_entry(title="", data={CONF_INPUT_NAMES: names})

        schema = vol.Schema(
            {
                vol.Required(
                    f"input_{idx}", default=current[idx - 1]
                ): str
                for idx in range(1, DEFAULT_INPUT_COUNT + 1)
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)
