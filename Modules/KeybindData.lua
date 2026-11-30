-- LittleTurtle: the keybinding scheme applied by /lt keybinds and the setup window.
--
-- Every bar uses the same twelve keys in the same order; what differs is the modifier held with
-- them. The player picks the modifier for each section on the setup window's keybinding page; the
-- defaults below are the owner's own setup. The rest of the file is the handful of other keys the
-- step sets, and what it clears first.
local _, ns = ...

ns.keybindData = {
    -- Button 1 gets the first key, button 12 the last.
    keys = { "1", "2", "3", "4", "Q", "E", "R", "F", "Z", "X", "C", "V" },

    -- The choices, in the order the setup page shows them. Each one is used by exactly one section.
    modifiers = { "NONE", "CTRL", "SHIFT", "ALT" },
    modifierNames = { NONE = "None", CTRL = "Ctrl", SHIFT = "Shift", ALT = "Alt" },

    -- The sections, in the order the setup page shows them. `command` is the binding command
    -- with %d for the button number. The `extra` section has no command of its own: it follows
    -- the character's class (see extraBars below).
    sections = {
        { key = "bar1", label = "Action bar 1", command = "ACTIONBUTTON%d", default = "NONE" },
        { key = "bar2", label = "Action bar 2 (bottom left)", command = "MULTIACTIONBAR1BUTTON%d", default = "CTRL" },
        { key = "bar3", label = "Action bar 3 (bottom right)", command = "MULTIACTIONBAR2BUTTON%d", default = "SHIFT" },
        { key = "extra", label = "Pet, stance or totem bar", extra = true, default = "ALT" },
    },

    -- The extra section only takes the first few keys of the order (1 2 3 4 Q E R F) for its
    -- bar's buttons; the rest of its layer carries the bindings in `extraTail` below.
    extraButtons = 8,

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

    -- Other keys set by the step: { key, command }. A command of false means "unbind this key".
    fixed = {
        { "G", "INTERACTTARGET" }, -- F, the default interact key, is an action button here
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
    -- Two cases are skipped when applying: a key the extra bar itself uses (if extraButtons is
    -- raised past 8), and a key that `fixed` already sets (bare G, when the modifier is None).
    -- Every key already bound to one of these commands is unbound first, so nothing lingers from
    -- the defaults or from an earlier apply with a different modifier.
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
        "BONUSACTIONBUTTON1", "BONUSACTIONBUTTON2", "BONUSACTIONBUTTON3", "BONUSACTIONBUTTON4",
        "BONUSACTIONBUTTON5", "BONUSACTIONBUTTON6", "BONUSACTIONBUTTON7", "BONUSACTIONBUTTON8",
        "BONUSACTIONBUTTON9", "BONUSACTIONBUTTON10",
    },
}

-- Modifier-click settings: { action, modifier }. "NONE" turns the modifier off, which keeps Alt
-- free to be used as a layer.
ns.modifiedClicks = {
    { "SELFCAST", "NONE" },
}
