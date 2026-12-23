"""Constants for the Keypad Person Router integration."""

DOMAIN = "keypad_router"
INTEGRATION_TITLE = "SwitchBot Vision Keypad Ultra Customizer"

METHODS = ["pin", "nfc", "fingerprint", "face", "palm"]
METHOD_LABELS = {
    "pin": "PIN",
    "nfc": "NFC",
    "fingerprint": "Fingerabdruck",
    "face": "Gesicht",
    "palm": "Handvene",
}

NUM_PERSONS = 6
SLOTS_PER_METHOD = 6
PERSON_KEYS = [str(i) for i in range(1, NUM_PERSONS + 1)]
SLOT_KEYS = [str(i) for i in range(SLOTS_PER_METHOD)]

LOCK_ACTIONS = ["open", "unlock", "lock", "script"]
LOCK_ACTION_LABELS = {
    "open": "Öffnen",
    "unlock": "Entriegeln",
    "lock": "Verriegeln",
    "script": "Skript ausführen",
}

CONF_UNLOCK_EVENT = "unlock_event"
CONF_LOCK_EVENT = "lock_event"
CONF_DOORBELL_EVENT = "doorbell_event"
CONF_NOTIFY_TARGET = "notify_target"
CONF_LOGBOOK_ENTITY = "logbook_entity"
CONF_LOGBOOK_NAME = "logbook_name"

DEFAULT_UNLOCK_EVENT = "esphome.switchbot_keypad_unlock"
DEFAULT_LOCK_EVENT = "esphome.switchbot_keypad_lock"
DEFAULT_DOORBELL_EVENT = "esphome.switchbot_keypad_doorbell"
DEFAULT_LOGBOOK_NAME = "Schließsystem"

CONF_PERSONS = "persons"
CONF_CREDENTIALS = "credentials"
CONF_REARM_BUTTON = "rearm_button"
REARM_DELAY_SECONDS = 3
# Auto-detect a re-arm button by entity_id substring so this works out of
# the box for switchbot-keypad-bridge-style setups without manual setup.
REARM_BUTTON_HINTS = ["scharf_schalten", "rearm"]

# Per-person option keys (nested under CONF_PERSONS[<person_key>])
CONF_PERSON_NAME = "name"
CONF_PERSON_LOCK_ACTION = "lock_action"
CONF_PERSON_SCRIPT = "script_entity"

LOCK_SLOTS_PER_PERSON = 3
LOCK_SLOT_KEYS = [str(i) for i in range(1, LOCK_SLOTS_PER_PERSON + 1)]
CONF_PERSON_LOCK_PREFIX = "lock_"  # + LOCK_SLOT_KEYS -> "lock_1", "lock_2", "lock_3"

# Fixed keypad (bridge) slots. Which locks/action apply to a given person is
# configured per keypad -- not per person -- since the same person can be
# recognized at more than one physical keypad and each keypad may need to
# trigger something different (e.g. the Tor keypad opens Tor+Haustuer, the
# Haustuer keypad only opens Haustuer). Person identity, the credential
# grid, the enabled switch and the access log all stay shared/global.
NUM_KEYPADS = 2
KEYPAD_KEYS = [str(i) for i in range(1, NUM_KEYPADS + 1)]

CONF_KEYPADS = "keypads"
# Per-keypad option keys (nested under CONF_KEYPADS[<keypad_key>])
CONF_KEYPAD_SOURCE_ID = "source_id"  # must match the incoming event's "source_id" field
CONF_KEYPAD_NAME = "name"  # display name used in push/logbook text, e.g. "Tor"
CONF_KEYPAD_PERSONS = "persons"  # nested: [person_key] -> {lock_1/2/3, lock_action}
# (re-uses LOCK_SLOT_KEYS / CONF_PERSON_LOCK_PREFIX / CONF_PERSON_LOCK_ACTION
# for the keys *inside* that nested per-person dict)

# A door-contact binary_sensor must report "closed" continuously for at
# least this long before a lock action is allowed to proceed -- filters
# brief open/closed flaps from noisy BLE contact sensors without adding a
# noticeable delay to a genuinely closed door.
DOOR_STABLE_SECONDS = 5

# Explicit per-lock door-sensor overrides -- a fixed small table of
# (lock, sensor) mappings, editable from the Router device page. Without an
# entry here, a lock falls back to auto-discovering a `binary_sensor` sibling
# (device_class door) on its own HA device. That auto-detected sensor isn't
# always trustworthy (e.g. a lock's built-in door contact that flaps
# constantly), so a mapping here can point at a better sensor instead, or
# disable the check entirely for that lock via DOOR_SENSOR_DISABLED.
NUM_DOOR_SENSOR_SLOTS = 4
DOOR_SENSOR_SLOT_KEYS = [str(i) for i in range(1, NUM_DOOR_SENSOR_SLOTS + 1)]
CONF_DOOR_SENSORS = "door_sensors"
CONF_DOOR_SENSOR_LOCK = "lock"
CONF_DOOR_SENSOR_SENSOR = "sensor"
DOOR_SENSOR_DISABLED = "__disabled__"
DISABLED_OPTION = "— Deaktiviert (keine Prüfung) —"
# A mapped sensor can be a `binary_sensor` (on/off) or a plain `sensor`
# whose state is a word meaning open/closed -- e.g. a template sensor built
# from a lock's own attributes, in German or English. Anything else is an
# unrecognized reading, which fails open (treated as "can't tell, allow the
# unlock") rather than blocking on a sensor whose vocabulary isn't known.
DOOR_OPEN_VALUES = {"on", "open", "offen", "auf"}
DOOR_CLOSED_VALUES = {"off", "closed", "geschlossen", "zu"}

# What the "Türsensor N Sensor" selects offer. Listing every sensor of the
# system would make each of them carry thousands of options (hundreds of KB
# in the state and in the entity registry). A contact that is missing from
# the list shows up once its device class is set to e.g. "Door".
DOOR_SENSOR_DEVICE_CLASSES = {"door", "garage_door", "opening", "window"}
# Name parts that let a binary_sensor without a device class through.
DOOR_SENSOR_NAME_PARTS = {"tur", "tuer", "tor", "door", "gate", "garage", "reed"}
DOOR_SENSOR_NAME_HINTS = ("haustur", "haustuer", "kontakt", "contact")
# Plain sensors: only the unmistakable words, "on"/"off" would let far too
# many unrelated sensors in.
DOOR_SENSOR_STATE_WORDS = (DOOR_OPEN_VALUES | DOOR_CLOSED_VALUES) - {"on", "off"}

UNKNOWN_PERSON_LABEL = "Unbekannt"

NONE_OPTION = "— keine —"
UNASSIGNED_OPTION = "— frei —"
