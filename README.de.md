# SwitchBot Vision Keypad Ultra Customizer

[English](README.md) · **Deutsch**

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)

![SwitchBot Vision Keypad Ultra Customizer](docs/images/banner.svg)

[![YouTube](https://img.shields.io/badge/YouTube-Video-FF0000?logo=youtube&logoColor=white)](https://youtu.be/1LIOSzhjLFM) Video: Einrichtung und Überblick (Deutsch, 7:39 min)
[![YouTube](https://img.shields.io/badge/YouTube-Video-FF0000?logo=youtube&logoColor=white)](https://youtu.be/uthgJpB7Axs) Erklärvideo (Deutsch, 3:23 min)

Eine kleine Home-Assistant-Integration zwischen einer Keypad-Bridge (z. B. [switchbot-keypad-bridge](https://github.com/dr-apple/switchbot-keypad-bridge)) und deinen Schlössern/Skripten. Sie beantwortet eine Frage sauber: **Wer hat das Keypad benutzt – und was soll deshalb passieren?**

Trotz des Namens ist sie nicht SwitchBot-spezifisch – jede Integration, die beim Entriegeln ein Event mit `method` und Credential-`index` feuert, funktioniert.

## So funktioniert's

![Keypad → ESP32-Bridge → Keypad-Router → Schlösser und Skripte](docs/images/how-it-works.svg)

## Warum

Bridges wie switchbot-keypad-bridge feuern pro Entriegelung ein Event mit `method` (`pin` / `nfc` / `fingerprint` / `face` / `palm`) und einem Credential-`index`. Dieser Index gilt **pro Methode** – Gesichts-Slot `0` und Fingerabdruck-Slot `0` sind zwei verschiedene Credentials, die zufällig dieselbe Nummer haben. Das direkt per Helfer-Liste auf „wer hat aufgeschlossen“ abzubilden, wird schnell unübersichtlich.

Diese Integration löst das mit ein paar kleinen, festen Tabellen – alle live auf der Geräteseite, nichts versteckt in einem Einstellungsdialog:

- **6 Personen.** Jeweils mit Name und einem Ein/Aus-Schalter fürs Dashboard. Die Personen gelten für alle Keypads – dieselbe Personentabelle und dasselbe Zugriffsprotokoll, egal welches Keypad jemanden erkannt hat.
- **Bis zu 2 Keypads.** Jedes mit einer **Quelle-ID**, die zum Feld `source_id` im Event der Bridge passen muss – so lassen sich zwei Keypads mit demselben Event-Typ unterscheiden. Für jedes Paar Keypad × Person bis zu 3 Zielschlösser und eine Aktion (Öffnen / Entriegeln / Verriegeln) für alle. Was das Credential einer Person auslöst, hängt also davon ab, *welches Keypad* sie erkannt hat (z. B. öffnet das Tor-Keypad Tor + Haustür zusammen, das Haustür-Keypad nur die Haustür).
- **Ein Credential-Raster.** Für jedes Paar (Methode, Slot) – 5 Methoden × 6 Slots (`palm` = Handvene) – wählt ein Dropdown, zu welcher der 6 Personen es gehört. Ebenfalls für alle Keypads gemeinsam: Wer auf einem zweiten Keypad im selben Slot angelernt wird, braucht hier keine weitere Einstellung.

Bei jedem Entriegeln-/Verriegeln-/Klingel-Event ermittelt die Integration die Person, schreibt den Zugriff ins Logbuch, sendet eine Push-Meldung (falls eingerichtet) und führt – wenn der Schalter der Person an ist – die Schlossaktion aus, die *für diese Person an genau diesem Keypad* eingestellt ist, Ist als Aktion „Skript ausführen“ gewählt, startet stattdessen das Skript dieses Keypad-Person-Paars. Protokolliert wird immer, unabhängig vom Schalter: Wer jemanden abschaltet (die Putzhilfe zwischen den Terminen, ein Kind mit Gartentor-Verbot), verliert also keine Zugriffshistorie. Ein Event, dessen `source_id` zu keinem Keypad passt, wird trotzdem protokolliert und gemeldet – nur ohne Schlossaktion.

**Bewusst nicht dynamisch.** Sechs Personen, zwei Keypads, fünf Methoden, sechs Slots, je drei Schlösser – fest. Kein „weitere Person/weiteres Keypad hinzufügen“-Dialog, der gepflegt werden muss. Wer mehr braucht, erhöht die Konstanten in `const.py`; es skaliert genauso.

**Namen sind statisch** („Person 1 Name“, „Keypad 1 Person 1 Schloss 1“ …) statt dem aktuellen Namen der Person zu folgen – sonst wäre ausgerechnet das Feld, in dem man den Namen *setzt*, das einzige, dessen Beschriftung sich nie anpasst, und damit schwer zu finden. Der eingegebene Name erscheint als *Wert* dieser Entität, nicht in der Beschriftung aller anderen.

## Installation

### HACS (benutzerdefiniertes Repository)

1. HACS → Integrationen → ⋮ → Benutzerdefinierte Repositories.
2. `https://github.com/dr-apple/ha-switchbot-vision-keypad-ultra-customizer` hinzufügen, Kategorie „Integration“.
3. „SwitchBot Vision Keypad Ultra Customizer“ installieren, Home Assistant neu starten.

### Manuell

Den Ordner `custom_components/keypad_router` nach `config/custom_components/` kopieren und Home Assistant neu starten.

## Einrichtung

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen → „SwitchBot Vision Keypad Ultra Customizer“**.
2. Die drei Event-Typen der Bridge eintragen (Standardwerte passen zu switchbot-keypad-bridge: `esphome.switchbot_keypad_unlock`, `esphome.switchbot_keypad_lock`, `esphome.switchbot_keypad_doorbell`) und optional ein Notify-Ziel für Push-Meldungen.
3. Die Geräteseite öffnen. Alles Weitere wird dort als normale Entitäten eingestellt:
   - **Person N Name** (Text) – wer das ist. Für alle Keypads.
    - **Person N aktiv** (Schalter) – Aktionen dieser Person überall aussetzen, ohne ihre Einstellungen anzufassen; protokolliert wird trotzdem. Für alle Keypads.
   - **\<Methode> Slot \<N>** (Auswahl, ein Satz fürs ganze Gerät) – zu welcher Person ein Credential aus Methode + Slot gehört. Für alle Keypads.
   - **Keypad N Quelle-ID** (Text) – eine kurze ID (z. B. `tor`, `haustuer`). Denselben Text in der YAML dieser Bridge als `source_id` in den Events `on_unlock`/`on_lock`/`on_doorbell` eintragen (siehe Beispiel unten). So unterscheidet der Router zwei Keypads, die denselben Event-Typ feuern.
   - **Keypad N Person M Schloss 1/2/3** (Auswahl) – bis zu drei Schlösser, die *dieses Keypad* auslöst, wenn es Person M erkennt.
   - **Keypad N Person M Aktion** (Auswahl) – Öffnen / Entriegeln / Verriegeln, gilt für alle oben gewählten Schlösser dieses Paars. Zusätzlich „Skript ausführen“: dann läuft das Skript dieses Paars statt der Schlossaktionen.
   - **Keypad N Person M Skript** (Auswahl) – das Skript, das bei der Aktion „Skript ausführen“ startet. Pro Keypad × Person, nicht pro Person.
   - **Tür-Sensor 1–4 Schloss / Sensor** (Auswahl, optional) – ordnet einem Schloss seinen Türkontakt zu. Vor jeder Ent- oder Verriegelung muss die Tür geschlossen sein; ist sie offen, wird die Aktion übersprungen und protokolliert. Ohne Zuordnung wird ein Tür-`binary_sensor` am Gerät des Schlosses automatisch erkannt. „— Deaktiviert —“ schaltet die Prüfung für dieses Schloss ab. Die Sensorliste enthält nur Tür-, Tor- und Fensterkontakte (Geräteklasse Tür, Garagentor, Öffnung oder Fenster bzw. passender Name) sowie Sensoren, die „Offen“/„Geschlossen“ melden. Fehlt deiner? In den Einstellungen der Entität *Anzeigen als* auf „Tür“ stellen und die Integration neu laden.
   - **Scharf-schalten-Knopf** (Auswahl, optional) – ein Knopf (z. B. „Scharf schalten“), der 3 Sekunden nach jedem Zugriff gedrückt wird. Ohne Auswahl wird er über den Namen erkannt (`scharf_schalten`, `rearm`).
   - **Keypad N Klingel** (Knopf) – löst denselben Weg aus wie ein echter Klingeldruck, zum Testen von Meldungen und Automationen direkt vom Dashboard.

<img src="docs/images/device-page.svg" alt="Ausschnitt der Geräteseite: Personen-, Keypad- und Credential-Entitäten" width="460">

*Illustration – Ausschnitt der Geräteseite mit Beispielwerten.*

![Geräteseite mit dem Credential-Raster](docs/images/ha-device-page.png)

*Echter Screenshot aus einer Home-Assistant-Installation (persönliche Daten ersetzt).*

Keine YAML-Konfiguration, kein Optionsdialog – einfach die Entitäten ausfüllen. Die einzige YAML ist die ESPHome-Konfiguration der Bridge selbst; sie braucht eine `source_id` in den Event-Daten, um Keypads zu unterscheiden:

```yaml
switchbot_keypad_bridge:
  on_unlock:
    - homeassistant.event:
        event: esphome.switchbot_keypad_unlock  # same event name on every bridge
        data:
          method: !lambda 'return method;'
          index: !lambda 'return to_string(index);'
          source_id: "haustuer"  # matches this bridge's "Keypad N Quelle-ID"
  on_lock:
    - homeassistant.event:
        event: esphome.switchbot_keypad_lock
        data:
          source_id: "haustuer"
  on_doorbell:
    - homeassistant.event:
        event: esphome.switchbot_keypad_doorbell
        data:
          source_id: "haustuer"
```

Alle Bridges verwenden **dieselben** Event-Namen (also eine gemeinsame Personentabelle und ein gemeinsames Zugriffsprotokoll), aber jede ihre eigene feste `source_id`.

## Türsummer und Schlösser ohne Öffnen-Funktion

Jede `lock.*`-Entität kann ein Ziel sein. Typisch ist ein Türsummer: ein
Schalter, der über den Helfer *Schalter als X* als Schloss eingebunden ist.
Ein solches Schloss kennt nur Verriegeln und Entriegeln. Deshalb wird
„Öffnen“ für dieses Schloss automatisch zu „Entriegeln“. Die übrigen Ziele
des Paars, die Türsensor-Prüfung und das Logbuch funktionieren gleich.

## Beispiel-Dashboard

So baust du die Ansicht nach – ohne zusätzliche Karten, nur mit Bordmitteln von Home Assistant:

1. Einstellungen → Dashboards → Dashboard hinzufügen (oder ein bestehendes öffnen).
2. Oben rechts ⋮ → Rohkonfiguration bearbeiten, den Inhalt unten komplett einfügen und speichern.
3. Entity-IDs prüfen: Die Namen hängen davon ab, wie du Personen und Keypads benannt hast. Suche unter Einstellungen → Entitäten nach `person_1`, `slot_0` oder `aktion`, und passe die Einträge an.
4. `lock.DEIN_SCHLOSS` im Zugriffsprotokoll durch dein Schloss ersetzen.
5. Hast du nur ein Keypad, entfernst du die Zeilen für Keypad 2. Hast du weniger Personen, entfernst du die überzähligen Person-Blöcke.

Die Geräteseite zeigt zwar schon alles, aber diese Ansicht gruppiert es für den Alltag: Keypads, Türsensoren, ein Block pro Person und das Credential-Raster mit einem Block pro Methode.

```yaml
type: sections
title: Schließsystem
path: schliesssystem
icon: mdi:door-closed-lock
max_columns: 3
dense_section_placement: true
sections:
- type: grid
  cards:
  - type: heading
    heading: Keypads
    icon: mdi:dialpad
  - type: entities
    title: Keypads
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_keypad_1_quelle_id
      name: Keypad 1 – Quelle-ID
    - entity: text.switchbot_vision_keypad_ultra_customizer_keypad_2_quelle_id
      name: Keypad 2 – Quelle-ID
    - entity: select.switchbot_vision_keypad_ultra_customizer_re_arm_button
      name: Scharf-schalten-Knopf
    - entity: select.switchbot_vision_keypad_ultra_customizer_notify_ziel
      name: Benachrichtigungsziel
- type: grid
  cards:
  - type: heading
    heading: Tür-Sensoren
    icon: mdi:door
  - type: entities
    title: Tür-Sensoren
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_tursensor_1_sensor
      name: Türsensor 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_tursensor_2_sensor
      name: Türsensor 2
- type: grid
  cards:
  - type: heading
    heading: Person 1
    icon: mdi:account-key
  - type: entities
    title: Person 1
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_1_name
      name: Name
    - entity: switch.keypad_person_router_person_1_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_1_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_1_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_1_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_1_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: Person 2
    icon: mdi:account-key
  - type: entities
    title: Person 2
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_2_name
      name: Name
    - entity: switch.keypad_person_router_person_2_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_2_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_2_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_2_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_2_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: Person 3
    icon: mdi:account-key
  - type: entities
    title: Person 3
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_3_name
      name: Name
    - entity: switch.keypad_person_router_person_3_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_3_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_3_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_3_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_3_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: Person 4
    icon: mdi:account-key
  - type: entities
    title: Person 4
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_4_name
      name: Name
    - entity: switch.keypad_person_router_person_4_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_4_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_4_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_4_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_4_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: Person 5
    icon: mdi:account-key
  - type: entities
    title: Person 5
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_5_name
      name: Name
    - entity: switch.keypad_person_router_person_5_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_5_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_5_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_5_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_5_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: Person 6
    icon: mdi:account-key
  - type: entities
    title: Person 6
    show_header_toggle: false
    entities:
    - entity: text.switchbot_vision_keypad_ultra_customizer_person_6_name
      name: Name
    - entity: switch.keypad_person_router_person_6_aktiv
      name: Aktiv
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_6_schloss_1
      name: Keypad 1 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_1_person_6_aktion
      name: Keypad 1 → Aktion
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_6_schloss_1
      name: Keypad 2 → Schloss
    - entity: select.switchbot_vision_keypad_ultra_customizer_keypad_2_person_6_aktion
      name: Keypad 2 → Aktion
- type: grid
  cards:
  - type: heading
    heading: PIN
    icon: mdi:form-textbox-password
  - type: entities
    title: PIN
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_0
      name: Slot 0
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_1
      name: Slot 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_2
      name: Slot 2
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_3
      name: Slot 3
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_4
      name: Slot 4
    - entity: select.switchbot_vision_keypad_ultra_customizer_pin_slot_5
      name: Slot 5
- type: grid
  cards:
  - type: heading
    heading: NFC-Karte
    icon: mdi:card-account-details
  - type: entities
    title: NFC-Karte
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_0
      name: Slot 0
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_1
      name: Slot 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_2
      name: Slot 2
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_3
      name: Slot 3
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_4
      name: Slot 4
    - entity: select.switchbot_vision_keypad_ultra_customizer_nfc_slot_5
      name: Slot 5
- type: grid
  cards:
  - type: heading
    heading: Fingerabdruck
    icon: mdi:fingerprint
  - type: entities
    title: Fingerabdruck
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_0
      name: Slot 0
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_1
      name: Slot 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_2
      name: Slot 2
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_3
      name: Slot 3
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_4
      name: Slot 4
    - entity: select.switchbot_vision_keypad_ultra_customizer_fingerabdruck_slot_5
      name: Slot 5
- type: grid
  cards:
  - type: heading
    heading: Gesicht
    icon: mdi:face-recognition
  - type: entities
    title: Gesicht
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_0
      name: Slot 0
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_1
      name: Slot 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_2
      name: Slot 2
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_3
      name: Slot 3
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_4
      name: Slot 4
    - entity: select.switchbot_vision_keypad_ultra_customizer_gesicht_slot_5
      name: Slot 5
- type: grid
  cards:
  - type: heading
    heading: Handvene
    icon: mdi:hand-back-right
  - type: entities
    title: Handvene
    show_header_toggle: false
    entities:
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_0
      name: Slot 0
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_1
      name: Slot 1
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_2
      name: Slot 2
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_3
      name: Slot 3
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_4
      name: Slot 4
    - entity: select.switchbot_vision_keypad_ultra_customizer_handvene_slot_5
      name: Slot 5
- type: grid
  column_span: 3
  cards:
  - type: heading
    heading: Zugriffsprotokoll
    icon: mdi:history
  - type: logbook
    title: Wer hat aufgeschlossen
    entities:
    - lock.DEIN_SCHLOSS
    hours_to_show: 168
```

## Beispiel-Automation

Jeder erkannte Zugriff steht bereits im Logbuch. Wer zusätzlich eigene Reaktionen will – z. B. nachts beim Aufschließen das Flurlicht einschalten –, triggert direkt auf das Bridge-Event:

```yaml
triggers:
  - trigger: event
    event_type: esphome.switchbot_keypad_unlock
    event_data:
      source_id: haustuer
conditions:
  - condition: sun
    after: sunset
actions:
  - action: light.turn_on
    target:
      entity_id: light.flur
```

## Fehlersuche

| Problem | Lösung |
|---|---|
| Zugriff protokolliert, aber keine Schlossaktion | Ist der Schalter *Person N aktiv* an? Passt die `source_id` im Event exakt zur *Keypad N Quelle-ID*? |
| Als unbekannte Person protokolliert | Methode + Slot im Credential-Raster (*<Methode> Slot <N>*) der Person zuordnen. |
| Gar keine Events | Unter *Entwicklerwerkzeuge → Ereignisse* auf `esphome.switchbot_keypad_unlock` lauschen und das Keypad benutzen. |
| Keine Push-Meldung | Bei der Einrichtung ein Notify-Ziel eintragen (z. B. `notify.mobile_app_mein_handy`). |

## Hinweise

- Alle Entitäten bleiben über Neustarts erhalten (`RestoreEntity`); ein nie angefasster Personen-Schalter ist standardmäßig an.
- Die Schloss- und Skript-Auswahlen listen live alle `lock.*`- bzw. `script.*`-Entitäten – neue erscheinen ohne Neuladen.
- Jede Änderung (Name, Schloss, Aktion, Skript, Credential-Slot) aktualisiert die Optionen des Eintrags und lädt ihn neu, damit andere Anzeigenamen sofort stimmen.
- Entity-IDs entstehen einmalig aus dem (oft leeren) Anfangsnamen und benennen sich später nicht um – nur Anzeigename/Wert ändern sich. Das ist normales Home-Assistant-Verhalten, kein Fehler.
- Das Logbuch wird per `logbook.log` an der ersten eingestellten Schloss-Entität geschrieben, damit Einträge bei einem echten Gerät erscheinen statt unter der Integration.

## Lizenz

MIT – siehe [LICENSE](LICENSE).
