"""Costanti dell'integrazione Raptor-HVAC.

I valori configurabili (nomi, versione, testi, tempi...) stanno in project_config.py.
"""
from .project_config import (  # noqa: F401
    COMMAND_REFRESH_DELAY,
    DEFAULT_SCAN_INTERVAL,
    DEVICE_HW_VERSION,
    DEVICE_MANUFACTURER,
    DEVICE_MODEL,
    DEVICE_NAME,
    DOMAIN,
    ENT_SCHEMA,
    INFO_RETRIES,
    INFO_RETRY_DELAY,
    MDNS_SERVICE,
    MSG_COMMAND_FAILED,
    PENDING_TTL,
    REQUEST_TIMEOUT,
    SERIAL_PREFIX,
)

CONF_SERIAL = "serial"
CONF_CFG_REV = "cfg_rev"      # revisione entita' (ENT_CFG_REV del firmware)
CONF_ENT_SCHEMA = "ent_schema"

# Chiave "virtuale" per la modalita' ventola: arriva da /api/status ("fan_mode_text"), non dalla
# tabella entita' del firmware.
FAN_MODE_KEY = "FAN_MODE"
