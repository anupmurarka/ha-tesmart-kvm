"""TESmart HDMI KVM Switch integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, Platform
from homeassistant.core import HomeAssistant

from .client import TesmartClient
from .const import DEFAULT_INPUT_COUNT
from .coordinator import TesmartCoordinator

PLATFORMS: list[Platform] = [Platform.SELECT, Platform.SWITCH]


@dataclass
class TesmartRuntimeData:
    """Runtime objects stored on the ConfigEntry."""

    client: TesmartClient
    coordinator: TesmartCoordinator


type TesmartConfigEntry = ConfigEntry[TesmartRuntimeData]


async def async_setup_entry(hass: HomeAssistant, entry: TesmartConfigEntry) -> bool:
    """Set up TESmart HDMI KVM Switch from a config entry."""
    client = TesmartClient(
        host=entry.data[CONF_HOST],
        port=entry.data[CONF_PORT],
        input_count=DEFAULT_INPUT_COUNT,
    )
    coordinator = TesmartCoordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = TesmartRuntimeData(client=client, coordinator=coordinator)
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: TesmartConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_options_updated(
    hass: HomeAssistant, entry: TesmartConfigEntry
) -> None:
    """Reload entry when input names are updated in options."""
    await hass.config_entries.async_reload(entry.entry_id)
