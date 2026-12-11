"""Entita' base: DeviceInfo e unique_id con revisione, come la discovery MQTT del firmware."""
from __future__ import annotations

from typing import Any

from homeassistant.const import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_CFG_REV, CONF_SERIAL
from .coordinator import MadokaCoordinator


class MadokaEntity(CoordinatorEntity[MadokaCoordinator]):
    """Una entita' descritta dal firmware in /api/entities."""

    _attr_has_entity_name = False

    def __init__(self, coordinator: MadokaCoordinator, desc: dict[str, Any]) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        serial = entry.data[CONF_SERIAL]
        rev = entry.data.get(CONF_CFG_REV, 0)

        self._ent_id: str = desc["id"]
        self._attr_name = desc["name"]
        # stesso schema dell'unique_id MQTT: <device_id>_<ID>_r<N> (nuovo a ogni ENT_CFG_REV)
        self._attr_unique_id = f"{serial}_{self._ent_id}_r{rev}"
        if desc.get("icon"):
            self._attr_icon = desc["icon"]
        if desc.get("diagnostic"):
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_entity_registry_enabled_default = bool(desc.get("enabled", True))
        self._attr_device_info = coordinator.device_info()

    @property
    def _raw(self) -> str | None:
        return self.coordinator.value(self._ent_id)
