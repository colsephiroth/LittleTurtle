-- LittleTurtle: the keybinding scheme that the Keybindings feature applies (Keybinds.lua).
--
-- Every bar uses the same keys; what differs is the modifier held with them. The player picks the
-- modifier for each section on the options panel or with /lt keybinds; the defaults below are the
-- owner's own setup. The rest of the file is the handful of other keys the feature sets, what it
-- clears first, and the keys it asks about when it saves the player's own keybindings.
local _, ns = ...

-- The key for each button of an action bar, button 1 first.
-- The bundled Edit Mode layout draws each action bar four buttons wide and three rows tall, and
-- the game fills those bars from the bottom row up (button 1 is bottom left). So the order is the
-- keyboard's rows reversed, and on screen a bar reads like the keyboard: 1 2 3 4 on the top row,
-- Q E R F in the middle, Z X C V on the bottom. It only reads right with that layout: on a bar
-- that is one row, or fills from the top, the same keys are simply in this order.
local actionBarKeys = { "Z", "X", "C", "V", "Q", "E", "R", "F", "1", "2", "3", "4" }

-- The key for each button of the extra bar (pet, stance or totem), button 1 first. Those bars
-- are a single row, so the order is plain left to right. The bar gets as many buttons as there
-- are keys here.
local extraBarKeys = { "1", "2", "3", "4", "Q", "E", "R", "F" }

ns.keybindData = {
    -- The choices, in the order the dropdowns list them. Each one is used by exactly one section.
    modifiers = { "NONE", "CTRL", "SHIFT", "ALT" },
    modifierNames = { NONE = "None", CTRL = "Ctrl", SHIFT = "Shift", ALT = "Alt" },

    -- The sections, in the order the options show them (their dropdowns read as `help.sections`
    -- names them, not as `label` here: a label is inside the signature and stays as it is). `command` is the binding command
    -- with %d for the button number, and `keys` the key for each button (see the two lists above).
    -- The `extra` section has no command of its own: it follows the character's class (see
    -- extraBars below). Its keys are the bar's buttons; the rest of its layer carries the
    -- bindings in `extraTail` below.
    sections = {
        { key = "bar1", label = "Action bar 1", command = "ACTIONBUTTON%d", default = "NONE", keys = actionBarKeys },
        { key = "bar2", label = "Action bar 2 (bottom left)", command = "MULTIACTIONBAR1BUTTON%d", default = "CTRL", keys = actionBarKeys },
        { key = "bar3", label = "Action bar 3 (bottom right)", command = "MULTIACTIONBAR2BUTTON%d", default = "SHIFT", keys = actionBarKeys },
        { key = "extra", label = "Pet, stance or totem bar", extra = true, default = "ALT", keys = extraBarKeys },
    },

    -- A key can hold one binding, so the extra section's keys go to the one bar the character's
    -- class uses. `count` is how many buttons that bar has. A bar whose first command does not
    -- exist on this client falls back to `fallback`.
    extraBars = {
        pet = { label = "pet bar", command = "BONUSACTIONBUTTON%d", count = 10 },
        stance = { label = "stance bar", command = "SHAPESHIFTBUTTON%d", count = 10 },
        totem = { label = "totem bar", command = "MULTICASTACTIONBUTTON%d", count = 12, fallback = "stance" },
    },
    classExtraBar = {
        HUNTER = "pet",
        WARLOCK = "pet",
        SHAMAN = "totem",
    },
    defaultExtraBar = "stance", -- every class not listed above

    -- Other keys the feature sets: { key, command }. A command of false means "unbind this key".
    fixed = {
        { "G", "INTERACTTARGET" }, -- F, the default interact key, is an action button here
        -- The ping key (the owner's list, 2026-12-02: "ping hotkey -> mouse button 5"). Its
        -- default key is taken off further down (unbindCommands), so it is on this one only.
        { "BUTTON5", "TOGGLEPINGLISTENER" },
        { "A", "STRAFELEFT" },     -- Q and E no longer strafe, so A and D do instead of turning
        { "D", "STRAFERIGHT" },
        -- The number row past 4 is freed up.
        { "5", false },
        { "6", false },
        { "7", false },
        { "8", false },
        { "9", false },
        { "0", false },
        { "-", false },
        { "=", false },
    },

    -- The defaults that the keys above and the bar keys displace: { key, command, what it is }.
    -- They are bound with the extra section's modifier (Alt by default), on the keys of its layer
    -- that the extra bar doesn't use, so they move with that modifier and can't collide with an
    -- action bar. Sheathe weapon (was Z) is left unbound.
    -- Two cases are skipped when applying: a key the extra bar itself uses (if it is given more
    -- keys), and a key that `fixed` already sets (bare G, when the modifier is None).
    -- Every key bound to one of these commands is unbound first, so nothing lingers: not the
    -- default key, which is put back just before the scheme goes on, and not a key the player
    -- gave the command.
    extraTail = {
        { "Z", "TOGGLEUI", "hide the interface; Alt-Z is also the game's default" },
        { "X", "SITORSTAND", "sit or move down; was X" },
        { "C", "TOGGLECHARACTER0", "character window; was C" },
        { "V", "NAMEPLATES", "show enemy nameplates; was V" },
        { "G", "TARGETLASTHOSTILE", "target last hostile; was G, which now interacts" },
        { "T", "REPLY", "reply to a whisper; was R, and R in this layer is the bar's button 7" },
    },

    -- Every key bound to one of these commands is unbound before anything is written:
    -- action bar paging (easy to hit by accident once Shift is a layer) and the default pet bar keys.
    unbindCommands = {
        "ACTIONPAGE1", "ACTIONPAGE2", "ACTIONPAGE3", "ACTIONPAGE4", "ACTIONPAGE5", "ACTIONPAGE6",
        "PREVIOUSACTIONPAGE", "NEXTACTIONPAGE",
        "TOGGLEPINGLISTENER",
        "BONUSACTIONBUTTON1", "BONUSACTIONBUTTON2", "BONUSACTIONBUTTON3", "BONUSACTIONBUTTON4",
        "BONUSACTIONBUTTON5", "BONUSACTIONBUTTON6", "BONUSACTIONBUTTON7", "BONUSACTIONBUTTON8",
        "BONUSACTIONBUTTON9", "BONUSACTIONBUTTON10",
    },

    -- The movement keys. A bar's modifier is held while moving, so each of these with each
    -- modifier a section uses (Ctrl, Shift and Alt by default) is unbound where the game binds
    -- it by default. The game then falls back to the bare key: Ctrl-S moves backward like S.
    -- The one known case is Ctrl-S, the game's sound toggle (TOGGLESOUND), which switches the
    -- sound effects and the ambience off: the owner hit it by accident on 2026-12-02. A key
    -- the player or another addon bound there is not a default and stays. Ctrl-M (music) is
    -- not a movement key and stays the game's.
    moveKeys = { "W", "A", "S", "D", "SPACE" },
}

-- What the help window calls the commands above (its Keybindings page lists the keys that are
-- not on a bar), and the four sections. The extra bar goes by one name on every character (the
-- owner, 2026-12-01: "stance bar should be Pet/Stance/Totem"). Not part of the scheme: a change
-- here binds nothing.
ns.keybindData.help = {
    sections = { bar1 = "Action bar 1", bar2 = "Action bar 2", bar3 = "Action bar 3", extra = "Pet/Stance/Totem" },
    commands = {
        INTERACTTARGET = "interact", STRAFELEFT = "strafe", STRAFERIGHT = "strafe",
        TOGGLEUI = "hide interface", SITORSTAND = "sit", TOGGLECHARACTER0 = "character",
        NAMEPLATES = "nameplates", TARGETLASTHOSTILE = "last target", REPLY = "reply", TOGGLEPINGLISTENER = "ping",
    },
    -- A key the page names in words instead of by the game's name for it.
    keys = { BUTTON5 = "Mouse button 5" },
}

-- Modifier-click settings: { action, modifier }. "NONE" turns the modifier off, which keeps Alt
-- free to be used as a layer.
ns.modifiedClicks = {
    { "SELFCAST", "NONE" },
}

-- The keys asked about when the player's own keybindings are saved, before any of them is
-- changed. The game lists every binding command with its keys, so those are found whatever the
-- key. A key bound to something that is not a command (a spell, a macro, an item, a click on
-- another addon's button) is in no list: it is only found by asking for that key. So each key
-- below is asked for, bare and with every combination in `snapshotModifiers`, and so is every
-- key the game binds by default (Keybinds.lua). A key that is in neither (a gamepad button the
-- game leaves unbound, a key with the Mac's Command key) and holds such a binding is not in the
-- snapshot. That does it no harm: only the keys the game binds by default and LittleTurtle's own
-- keys are ever changed, and those are all asked for.
local snapshotKeys = {
    "-", "=", "[", "]", "\\", ";", "'", ",", ".", "/", "`",
    "SPACE", "TAB", "ENTER", "ESCAPE", "BACKSPACE", "CAPSLOCK", "PRINTSCREEN", "SCROLLLOCK", "PAUSE",
    "UP", "DOWN", "LEFT", "RIGHT", "HOME", "END", "PAGEUP", "PAGEDOWN", "INSERT", "DELETE",
    "NUMLOCK", "NUMPADDECIMAL", "NUMPADPLUS", "NUMPADMINUS", "NUMPADMULTIPLY", "NUMPADDIVIDE", "NUMPADEQUALS",
    "MOUSEWHEELUP", "MOUSEWHEELDOWN",
    "LSHIFT", "RSHIFT", "LCTRL", "RCTRL", "LALT", "RALT",
}
for byte = ("A"):byte(), ("Z"):byte() do
    snapshotKeys[#snapshotKeys + 1] = string.char(byte)
end
for digit = 0, 9 do
    snapshotKeys[#snapshotKeys + 1] = tostring(digit)
    snapshotKeys[#snapshotKeys + 1] = "NUMPAD" .. digit
end
for number = 1, 24 do
    snapshotKeys[#snapshotKeys + 1] = "F" .. number
end
for number = 1, 31 do
    snapshotKeys[#snapshotKeys + 1] = "BUTTON" .. number -- mouse buttons
end
ns.keybindData.snapshotKeys = snapshotKeys

-- The modifiers in the order the game writes them in a key's name: ALT, then CTRL, then SHIFT.
ns.keybindData.snapshotModifiers = { "", "ALT-", "CTRL-", "SHIFT-", "ALT-CTRL-", "ALT-SHIFT-", "CTRL-SHIFT-", "ALT-CTRL-SHIFT-" }
