# Raptor HVAC Tools

Integrazione Home Assistant per il gateway **Raptor HVAC Tools** (interfaccia BLE per il comando remoto
Daikin Madoka, modalità nDNS / zeroconf).
Espone tutte le entità della discovery MQTT del firmware: **scheda climate** (modalità, temperatura
target, ventola, accensione), power, connessione BLE, luminosità dell'occhio, reset filtro, temperature
interna/esterna, setpoint, filtro sporco, RSSI WiFi/BLE e informazioni del dispositivo.

[![Apri Home Assistant e aggiungi il repository a HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sviluppoEXN&repository=ipbuild-raptor-HVAC-HA-integration&category=integration)
## Requisiti
- Home Assistant 2025.2.0 o successivo.


## Installazione
1. In HACS aggiungi questo repository come *Repository personalizzato*, categoria *Integrazione*, e installa.
2. Riavvia Home Assistant.
3. Accendi il gateway: in *Impostazioni → Dispositivi e servizi* **Raptor-HVAC** compare da solo
   (zeroconf), senza inserire IP o hostname. Se l'IP cambia (DHCP) la voce si aggiorna da sola.

L'aggiunta manuale da *Aggiungi integrazione* non serve: mostra solo un messaggio che rimanda alla scoperta automatica.

## Comandi
I comandi vanno al gateway (`POST /api/command`), che apre una sessione BLE col Raptor HVAC Tools, scrive e rilegge lo stato.
Il valore richiesto compare subito in Home Assistant e viene confermato alla lettura successiva (qualche secondo).
Home Assistant non forza mai la lettura dal Raptor-HVAC: il gateway lo aggiorna da solo ogni 5 minuti e dopo ogni comando.

## Modalità ventola
Lo stato della ventola compare nella scheda climate solo se il firmware include `fan_mode_text` in `/api/status`.
Il comando funziona comunque.
