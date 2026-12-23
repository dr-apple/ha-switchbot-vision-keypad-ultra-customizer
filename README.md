# SwitchBot Vision Keypad Ultra Customizer

**English** · [Deutsch](README.de.md)

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)

![SwitchBot Vision Keypad Ultra Customizer](docs/images/banner.svg)

[![YouTube](https://img.shields.io/badge/YouTube-Video-FF0000?logo=youtube&logoColor=white)](https://youtu.be/1LIOSzhjLFM) Video: Einrichtung und Überblick (Deutsch, 7:39 min)
[![YouTube](https://img.shields.io/badge/YouTube-Video-FF0000?logo=youtube&logoColor=white)](https://youtu.be/uthgJpB7Axs) Explainer video (German, 3:23 min)

A small Home Assistant integration that sits between a keypad bridge (e.g.
[switchbot-keypad-bridge](https://github.com/dr-apple/switchbot-keypad-bridge))
and your locks/scripts, and answers one question cleanly: **who used the
keypad, and what should happen because of it?**

Despite the name, it isn't SwitchBot-specific — any integration that fires an
event with a `method` and a credential `index` on unlock works.

## How it works

![Keypad → ESP32 bridge → keypad router → locks and scripts](docs/images/how-it-works.svg)

## Why

Bridges like switchbot-keypad-bridge fire an event per unlock with a
`method` (`pin` / `nfc` / `fingerprint` / `face` / `palm`) and a credential `index`.
That index is **per method** — face slot `0` and fingerprint slot `0` are two
different physical credentials that happen to share a number. Mapping that
directly to "who unlocked" with a flat list of helpers gets confusing fast.

This integration fixes that with a few small, fixed tables — all fully live
on the device page, nothing hidden behind a settings dialog:

- **6 persons.** Each with a name and a dashboard-visible on/off switch. Person identity is shared across every
  keypad — the same person table and the same access log apply no matter
  which physical keypad recognized them.
- **Up to 2 keypads.** Each with a **Quelle-ID** (source id) that must match
  the `source_id` field the bridge puts in its event data — that's how two
  keypads sharing the same event type get told apart. For every keypad ×
  person pair, up to 3 target locks and one action (open / unlock / lock)
  applied to all of them: what a given person's credential does is a
  property of *which keypad* recognized them, not of the person alone (e.g.
  the gate keypad can open gate+front door together, while the front-door
  keypad only opens the front door).
- **A credential grid.** For every (method, slot) pair — 5 methods × 6 slots
  — a dropdown picks which of the 6 persons it belongs to. Shared across
  keypads too, so enrolling the same person in the same slot number on a
  second keypad needs no extra configuration here.

On every unlock/lock/doorbell event the integration resolves the person,
logs the access to the Logbook, sends a push notification (if configured),
and — if that person's switch is on — runs the lock action configured for
*that person on the keypad the event came from*, or, if the action is set to
"run script", the script configured for that keypad × person pair. Everything is logged regardless of the switch, so turning someone
off (a cleaner between visits, a kid grounded from the garden gate) never
loses access history. An event whose `source_id` matches no configured
keypad is still logged and notified, just with no lock action taken.

**Deliberately not dynamic.** Six persons, two keypads, five methods, six
slots, three locks each — fixed. No "add another person/keypad" flow to
maintain. If you need more, raise the constants in `const.py` and it scales
the same way.

**Naming is static** ("Person 1 Name", "Keypad 1 Person 1 Schloss 1", ...)
rather than following the person's/keypad's current name — the one field
that lets you *set* the name would otherwise be the only one that never
updates its own label, which makes it hard to find. The name you enter
shows up as that entity's *value*, not baked into every other entity's
label.

## Installation

### HACS (custom repository)

1. HACS → Integrations → ⋮ → Custom repositories.
2. Add `https://github.com/dr-apple/ha-switchbot-vision-keypad-ultra-customizer`, category
   "Integration".
3. Install "SwitchBot Vision Keypad Ultra Customizer", restart Home
   Assistant.

### Manual

Copy `custom_components/keypad_router` into your `config/custom_components/`
folder and restart Home Assistant.

## Setup

1. **Settings → Devices & Services → Add Integration → "SwitchBot Vision
   Keypad Ultra Customizer"**.
2. Enter the three event types your bridge fires (defaults match
   switchbot-keypad-bridge: `esphome.switchbot_keypad_unlock`,
   `esphome.switchbot_keypad_lock`, `esphome.switchbot_keypad_doorbell`),
   and optionally a notify target for push notifications.
3. Open the device page. Everything else is configured right there, as
   regular entities:
   - **Person N Name** (text) — who this is. Shared across every keypad.
   - **Person N aktiv** (switch) — suspend this person's actions everywhere
     without touching their configuration; access is still logged either
     way. Shared.
   - **\<Methode> Slot \<N>** (select, one set for the whole device) —
     picks which person a given method+slot credential belongs to. Shared.
   - **Keypad N Quelle-ID** (text) — set this to a short id (e.g. `tor`,
     `haustuer`) and put the same string in that bridge's YAML as the
     `source_id` field on its `on_unlock`/`on_lock`/`on_doorbell` events
     (see the example below). This is how the router tells two keypads
     apart when both fire the same event type.
   - **Keypad N Person M Schloss 1/2/3** (select) — up to three locks that
     *this keypad* triggers when it recognizes person M.
   - **Keypad N Person M Aktion** (select) — Öffnen / Entriegeln /
     Verriegeln, applied to every lock configured above for that
     keypad+person pair. Also "Skript ausführen": then the keypad+person
     script runs instead of the lock actions.
   - **Keypad N Person M Skript** (select) — the script used by the
     "Skript ausführen" action. Per keypad × person, not per person.
   - **Door sensor 1–4 Lock / Sensor** (selects, optional) — maps a lock to
     its door contact. Before an unlock or lock action runs, the door must
     read closed; if it is open, the action is skipped and logged. Without a
     mapping, a `door` binary sensor on the lock's own device is detected
     automatically. "— Deaktiviert —" turns the check off for that lock. If neither
     a mapping nor such a sensor exists, no door condition applies.
     The sensor list only offers door, gate and window contacts (device class
     door, garage door, opening or window, or a matching name) and sensors
     whose state reads open/closed. Is yours missing? Set its *Show as* to
     "Door" in the entity settings, then reload the integration.
   - **Rearm button** (select, optional) — a button entity (e.g. "Scharf
     schalten") pressed 3 seconds after each access event. Detected by name
     (`scharf_schalten`, `rearm`) when not set.
   - **Keypad N Klingel** (button) — fires the same doorbell path as a real
     press, so you can test notifications and automations from the dashboard.

<img src="docs/images/device-page.svg" alt="Device page excerpt: person, keypad and credential-grid entities" width="460">

*Illustration – excerpt of the device page with example values.*

![Device page with the credential grid](docs/images/ha-device-page.png)

*Real screenshot from a Home Assistant installation (German UI, personal data replaced).*

No YAML-based configuration, no options flow — just fill in the entities.
The only YAML involved is the bridge's own ESPHome config, which needs a
`source_id` in its event data to distinguish keypads:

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

All bridges use the **same** event names (so they share one person table
and one access log) but each bridge's own fixed `source_id` string.

## Door buzzer and locks without "open"

Any `lock.*` entity can be a target. A common case is a door buzzer: a switch
wrapped as a lock via Home Assistant's *switch as X* helper. Such a lock
supports only lock/unlock, so the integration falls back from "Öffnen"
(open) to "Entriegeln" (unlock) for that lock. The rest of the keypad + person
pair (other targets, the door sensor check, logbook) works the same.

## Example dashboard

To build this view yourself, copy the YAML below without any extra cards – only built-in Home Assistant cards and the integration's entities:

1. Settings → Dashboards → Add dashboard (or open an existing one).
2. Top right ⋮ → Edit in YAML (raw configuration editor), paste the whole block, save.
3. Check the entity IDs: they depend on how you named persons and keypads. Search under Settings → Entities for `person_1`, `slot_0` or `aktion` and adjust the entries.
4. Replace `lock.DEIN_SCHLOSS` in the access log with your lock.
5. With one keypad, remove the Keypad 2 lines. With fewer persons, remove the extra person blocks.

The device page already shows everything, but this view groups it for daily use: keypads, door sensors, one block per person, and the credential grid with one block per method.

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

## Example automation

Every resolved access is in the Logbook already. If you want your own reaction on top – e.g. turn on the hallway light when anybody unlocks at night – trigger on the bridge event directly:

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
      entity_id: light.hallway
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Access logged, but no lock action | Is the person's *aktiv* switch on? Does the event's `source_id` match *Keypad N Quelle-ID* exactly? |
| Logged as unknown person | Assign the method + slot in the credential grid (*<Methode> Slot <N>*). |
| No events at all | Check the bridge in *Developer tools → Events* by listening to `esphome.switchbot_keypad_unlock`. |
| No push | Enter a notify target in the integration's setup (e.g. `notify.mobile_app_my_phone`). |

## Notes

- All entities persist across restarts (`RestoreEntity`); a person switch
  never touched defaults to on.
- Lock and script selects list every `lock.*` / `script.*` entity in your
  system live, so newly added ones show up without a reload.
- Editing any entity (name, lock, action, script, credential slot) updates
  the config entry's options and reloads it, so other display names refresh
  immediately.
- Entity IDs are generated once from the initial (often empty) name and
  don't rename themselves later — only the friendly name/value does. That's
  normal Home Assistant behavior, not a bug.
- Logging uses the `logbook.log` service against the first configured lock
  entity, so entries group under a real device instead of collapsing under
  the integration itself.

## License

MIT — see [LICENSE](LICENSE).
