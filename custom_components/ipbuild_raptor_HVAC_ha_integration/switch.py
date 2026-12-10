"""Switch del firmware (POWER, CONNESSIONE BLE): comando generico /api/command."""
from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import MadokaEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MadokaSwitch(coordinator, desc)
        for desc in coordinator.entities
        if desc.get("platform") == "switch"
    )


class MadokaSwitch(MadokaEntity, SwitchEntity):
    @property
    def is_on(self) -> bool | None:
        raw = self._raw
        if raw is None:
            return None
        return raw == "ON"

    async def _async_set(self, state: str) -> None:
        optimistic = {self._ent_id: state}
        if self._ent_id == "POWER" and state == "OFF":
            optimistic["CLIMATE"] = "off"      # spento = la scheda climate mostra "off"
        await self.coordinator.async_send_command(
            {"entity": self._ent_id, "value": state}, optimistic
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._async_set("ON")

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_set("OFF")
