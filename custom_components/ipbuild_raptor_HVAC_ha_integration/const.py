"""Costanti dell'integrazione Madoka Raptor."""

DOMAIN = "ipbuild_raptor_madoka_ha_integration"

CONF_SERIAL = "serial"
CONF_CFG_REV = "cfg_rev"      # revisione entita' (ENT_CFG_REV del firmware)
CONF_ENT_SCHEMA = "ent_schema"

# Versione dello schema delle entita' create dall'integrazione: se cambia, le vecchie entita'
# vengono rimosse dal registro e ricreate da /api/entities.
ENT_SCHEMA = 1

MANUFACTURER = "EXN"
MODEL = "Daikin EXN Madoka Raptor"

DEFAULT_SCAN_INTERVAL = 10    # secondi (/api/status non apre sessioni BLE: legge solo lo stato in cache)
REQUEST_TIMEOUT = 5           # secondi

# Dopo un comando il gateway apre una sessione BLE col Madoka, scrive e rilegge lo stato: ci puo'
# mettere diversi secondi. Il valore richiesto resta visibile (ottimistico) finche' il firmware non
# lo conferma o scade PENDING_TTL; una lettura di controllo parte dopo COMMAND_REFRESH_DELAY.
PENDING_TTL = 25              # secondi
COMMAND_REFRESH_DELAY = 6     # secondi

# Chiave "virtuale" per la modalita' ventola: arriva da /api/status ("fan_mode_text"), non dalla
# tabella entita' del firmware.
FAN_MODE_KEY = "FAN_MODE"
