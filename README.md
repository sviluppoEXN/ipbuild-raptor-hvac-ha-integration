# Madoka Raptor

Integrazione Home Assistant per il gateway **Madoka Raptor** (interfaccia BLE per il comando remoto
Daikin Madoka, modalità nDNS / zeroconf).
Espone tutte le entità della discovery MQTT del firmware: **scheda climate** (modalità, temperatura
target, ventola, accensione), power, connessione BLE, luminosità dell'occhio, reset filtro, temperature
interna/esterna, setpoint, filtro sporco, RSSI WiFi/BLE e informazioni del dispositivo.

[![Apri Home Assistant e aggiungi il repository a HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=sviluppoEXN&repository=ipbuild-raptor-madoka-HA-integration&category=integration)

## Requisiti
- Home Assistant 2025.2.0 o successivo.
- Gateway con firmware che espone `/api/entities` e `/api/command` (ENT_CFG_REV 1 o successivo), in modalità nDNS.
- Gateway e Home Assistant sulla stessa rete locale (serve l'mDNS `_madoka._tcp`).

## Installazione
1. In HACS aggiungi questo repository come *Repository personalizzato*, categoria *Integrazione*, e installa.
2. Riavvia Home Assistant.
3. Accendi il gateway: in *Impostazioni → Dispositivi e servizi* **Madoka Raptor** compare da solo
   (zeroconf), senza inserire IP o hostname. Se l'IP cambia (DHCP) la voce si aggiorna da sola.

L'aggiunta manuale da *Aggiungi integrazione* non serve: mostra solo un messaggio che rimanda alla scoperta automatica.

## Comandi
I comandi vanno al gateway (`POST /api/command`), che apre una sessione BLE col Madoka, scrive e rilegge lo stato.
Il valore richiesto compare subito in Home Assistant e viene confermato alla lettura successiva (qualche secondo).
Home Assistant non forza mai la lettura dal Madoka: il gateway lo aggiorna da solo ogni 5 minuti e dopo ogni comando,
per non scaricare le batterie del comando remoto.

## Modalità ventola
Lo stato della ventola compare nella scheda climate solo se il firmware include `fan_mode_text` in `/api/status`.
Il comando funziona comunque.
