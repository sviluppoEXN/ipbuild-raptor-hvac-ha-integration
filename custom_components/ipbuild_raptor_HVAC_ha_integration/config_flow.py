"""Config flow: il gateway viene aggiunto da solo appena compare in rete (zeroconf _madoka._tcp).

Nessuna conferma e nessun IP da inserire: quando l'integrazione e' installata e il gateway si
accende, la voce viene creata automaticamente. Se cambia IP (DHCP) la voce si aggiorna da sola.
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .api import MadokaApiError, async_get_info
from .const import CONF_CFG_REV, CONF_ENT_SCHEMA, CONF_SERIAL, DOMAIN, ENT_SCHEMA

_LOGGER = logging.getLogger(__name__)

# Il gateway annuncia l'mDNS prima che il server HTTP sia pronto: si riprova qualche volta
INFO_RETRIES = 6
INFO_RETRY_DELAY = 3  # secondi


class MadokaConfigFlow(ConfigFlow, domain=DOMAIN):
    """Gestisce la configurazione automatica del gateway Madoka Raptor."""

    VERSION = 1

    async def _async_fetch_info(self, host: str) -> dict[str, Any]:
        session = async_get_clientsession(self.hass)
        last: MadokaApiError | None = None
        for attempt in range(INFO_RETRIES):
            try:
                return await async_get_info(session, host)
            except MadokaApiError as err:
                last = err
                if attempt < INFO_RETRIES - 1:
                    await asyncio.sleep(INFO_RETRY_DELAY)
        assert last is not None
        raise last

    # ------------------------------------------------------------------
    # Scoperta automatica: crea la voce senza chiedere nulla
    # ------------------------------------------------------------------
    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        host = discovery_info.host
        mdns_name = discovery_info.name.split("._madoka.")[0]

        try:
            info = await self._async_fetch_info(host)
        except MadokaApiError as err:
            _LOGGER.warning("Trovato %s (%s) ma /api/info non risponde: %s", mdns_name, host, err)
            return self.async_abort(reason="cannot_connect")

        unique_id = (
            info.get("serial")
            or discovery_info.properties.get("serial")
            or mdns_name
        )
        await self.async_set_unique_id(unique_id)
        # gia' presente: aggiorna solo l'IP e basta
        self._abort_if_unique_id_configured(updates={CONF_HOST: host})

        return self.async_create_entry(
            title=info.get("name") or mdns_name,
            data={
                CONF_HOST: host,
                CONF_SERIAL: unique_id,
                CONF_CFG_REV: info.get("cfg_rev"),
                CONF_ENT_SCHEMA: ENT_SCHEMA,
            },
        )

    # ------------------------------------------------------------------
    # "Aggiungi integrazione" a mano: nessun IP, la scoperta e' automatica
    # ------------------------------------------------------------------
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        return self.async_abort(reason="auto_discovery")
