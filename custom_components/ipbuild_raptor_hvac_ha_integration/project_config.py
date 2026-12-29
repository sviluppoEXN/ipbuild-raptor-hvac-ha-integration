"""CONFIGURAZIONE CENTRALE dell'integrazione Raptor-HVAC: nomi, versione, testi, tempi.

E' l'UNICO file da modificare per cambiare titoli, versione e messaggi.
Non importare nulla da Home Assistant qui dentro: lo legge anche lo script
tools/sync_config.py (fuori da HA) per rigenerare i file JSON.

Dopo aver cambiato qualcosa che finisce nei JSON (versione, nome, testi, repository...):

    python tools/sync_config.py

riscrive manifest.json, hacs.json, strings.json e translations/*.json.
Il codice Python invece legge questo file direttamente, senza passaggi.
"""

# ----------------------------------------------------------------------------
# IDENTITA'
# ----------------------------------------------------------------------------
# DOMAIN deve coincidere con il nome della cartella custom_components/<DOMAIN>.
# Non cambiarlo se non rinomini anche la cartella (e le entita' gia' create si perderebbero).
DOMAIN = "ipbuild_raptor_hvac_ha_integration"

VERSION = "1.0.11"                   # versione che vede HACS / Home Assistant
NAME = "Raptor HVAC Tools"                # nome dell'integrazione (manifest, hacs.json)
FLOW_NAME = "Raptor HVAC Tools"         # nome mostrato nella finestra "Aggiungi integrazione" e nei messaggi

# ----------------------------------------------------------------------------
# DISPOSITIVO mostrato in Home Assistant (scheda dispositivo)
# ----------------------------------------------------------------------------
DEVICE_NAME = "ipbuild\u00ae Raptor HVAC"
DEVICE_MANUFACTURER = "EXN"
DEVICE_MODEL = "Interfaccia BLE | comando remoto Daikin Madoka"
DEVICE_HW_VERSION = "v001"
SERIAL_PREFIX = "MADOKA_"           # tolto dal seriale mostrato (es. MADOKA_10BDA3CBE2AC -> 10BDA3CBE2AC)

# ----------------------------------------------------------------------------
# REPOSITORY / AUTORE
# ----------------------------------------------------------------------------
GITHUB_OWNER = "sviluppoEXN"
GITHUB_REPO = "ipbuild-raptor-hvac-ha-integration"
CODEOWNERS = ["@sviluppoEXN"]

# ----------------------------------------------------------------------------
# HOME ASSISTANT / RETE
# ----------------------------------------------------------------------------
HA_MIN_VERSION = "2025.2.0"
IOT_CLASS = "local_polling"
INTEGRATION_TYPE = "device"
CATEGORIES = ["climate.thermostats_heating", "climate.heat_pumps_air_conditioning"]
MDNS_SERVICE = "_madoka._tcp.local."
ZEROCONF_TYPES = [MDNS_SERVICE]

# ----------------------------------------------------------------------------
# TEMPI (secondi)
# ----------------------------------------------------------------------------
DEFAULT_SCAN_INTERVAL = 10      # ogni quanto si legge lo stato (/api/status non apre sessioni BLE)
REQUEST_TIMEOUT = 5             # timeout di ogni richiesta HTTP
INFO_RETRIES = 6                # tentativi su /api/info alla scoperta (mDNS prima del server HTTP)
INFO_RETRY_DELAY = 3            # attesa tra un tentativo e l'altro

# Dopo un comando il gateway apre una sessione BLE col Madoka, scrive e rilegge lo stato: ci puo'
# mettere diversi secondi. Il valore richiesto resta visibile (ottimistico) finche' il firmware non
# lo conferma o scade PENDING_TTL; una lettura di controllo parte dopo COMMAND_REFRESH_DELAY.
PENDING_TTL = 25
COMMAND_REFRESH_DELAY = 6

# Versione dello schema delle entita' create dall'integrazione: se cambia, le vecchie entita'
# vengono rimosse dal registro e ricreate da /api/entities.
ENT_SCHEMA = 1

# ----------------------------------------------------------------------------
# MESSAGGI mostrati all'utente da codice Python ({err} = dettaglio tecnico dell'errore)
# ----------------------------------------------------------------------------
MSG_COMMAND_FAILED = "Comando non inviato al Madoka: {err}"

# ----------------------------------------------------------------------------
# TESTI della finestra di configurazione (finiscono in strings.json e translations/<lingua>.json)
# La lingua "en" e' anche quella di strings.json. Per aggiungere una lingua copia un blocco.
# ----------------------------------------------------------------------------
TRANSLATIONS = {
    "en": {
        "flow_title": "{name}",
        "user_title": FLOW_NAME,
        "user_description": "The gateway is discovered automatically on the network, nothing to enter.",
        "abort_already_configured": "Device already configured (address updated)",
        "abort_cannot_connect": "Gateway found but it does not respond",
        "abort_auto_discovery": (
            f"No need to add it manually: power on the gateway and {FLOW_NAME} is added automatically."
        ),
    },
    "it": {
        "flow_title": "{name}",
        "user_title": FLOW_NAME,
        "user_description": "Il gateway viene rilevato automaticamente in rete, non serve inserire nulla.",
        "abort_already_configured": "Dispositivo gi\u00e0 configurato (indirizzo aggiornato)",
        "abort_cannot_connect": "Gateway trovato ma non risponde",
        "abort_auto_discovery": (
            f"Non serve aggiungerlo a mano: accendi il gateway e {FLOW_NAME} viene aggiunto da solo."
        ),
    },
}
