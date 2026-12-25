"""DataUpdateCoordinator for TESmart HDMI KVM Switch."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import TesmartClient, TesmartError
from .const import DEFAULT_SCAN_INTERVAL_SECONDS, DOMAIN

_LOGGER = logging.getLogger(__name__)


class TesmartCoordinator(DataUpdateCoordinator[int]):
    """Polls active input state from the TESmart KVM switch."""

    config_entry: ConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        client: TesmartClient,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=f"{DOMAIN}_{config_entry.entry_id}",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL_SECONDS),
        )
        self.client = client

    async def _async_update_data(self) -> int:
        """Fetch active 1-based input port from the switch."""
        try:
            return await self.client.async_get_active_input()
        except TesmartError as err:
            raise UpdateFailed(str(err)) from err
