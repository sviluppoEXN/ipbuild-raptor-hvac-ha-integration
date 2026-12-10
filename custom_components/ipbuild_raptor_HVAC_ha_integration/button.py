"""Pulsanti del firmware (RESET FILTRO)."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
        MadokaButton(coordinator, desc)
        for desc in coordinator.entities
        if desc.get("platform") == "button"
    )


class MadokaButton(MadokaEntity, ButtonEntity):
    async def async_press(self) -> None:
        await self.coordinator.async_send_command(
            {"entity": self._ent_id, "value": "PRESS"}
        )
