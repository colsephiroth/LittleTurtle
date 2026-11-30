-- LittleTurtle: bundled keybindings, captured from WTF\Account\...\bindings-cache.wtf.
-- Only differences from the game's defaults are listed. Applied in order by /lt keybinds.
-- { key, command }; a command of false means "unbind this key".
local _, ns = ...

ns.keybinds = {
    -- Main action bar: buttons 1-4 keep the default 1-4 keys
    { "Q", "ACTIONBUTTON5" },
    { "E", "ACTIONBUTTON6" },
    { "R", "ACTIONBUTTON7" },
    { "F", "ACTIONBUTTON8" },
    { "Z", "ACTIONBUTTON9" },
    { "X", "ACTIONBUTTON10" },
    { "C", "ACTIONBUTTON11" },
    { "V", "ACTIONBUTTON12" },

    -- Number row past 4 is freed up
    { "5", false },
    { "6", false },
    { "7", false },
    { "8", false },
    { "9", false },
    { "0", false },
    { "-", false },
    { "=", false },

    -- Bottom left bar: Ctrl + the same keys
    { "CTRL-1", "MULTIACTIONBAR1BUTTON1" },
    { "CTRL-2", "MULTIACTIONBAR1BUTTON2" },
    { "CTRL-3", "MULTIACTIONBAR1BUTTON3" },
    { "CTRL-4", "MULTIACTIONBAR1BUTTON4" },
    { "CTRL-Q", "MULTIACTIONBAR1BUTTON5" },
    { "CTRL-E", "MULTIACTIONBAR1BUTTON6" },
    { "CTRL-R", "MULTIACTIONBAR1BUTTON7" },
    { "CTRL-F", "MULTIACTIONBAR1BUTTON8" },
    { "CTRL-Z", "MULTIACTIONBAR1BUTTON9" },
    { "CTRL-X", "MULTIACTIONBAR1BUTTON10" },
    { "CTRL-C", "MULTIACTIONBAR1BUTTON11" },
    { "CTRL-V", "MULTIACTIONBAR1BUTTON12" },

    -- Bottom right bar: Shift + the same keys
    { "SHIFT-1", "MULTIACTIONBAR2BUTTON1" },
    { "SHIFT-2", "MULTIACTIONBAR2BUTTON2" },
    { "SHIFT-3", "MULTIACTIONBAR2BUTTON3" },
    { "SHIFT-4", "MULTIACTIONBAR2BUTTON4" },
    { "SHIFT-Q", "MULTIACTIONBAR2BUTTON5" },
    { "SHIFT-E", "MULTIACTIONBAR2BUTTON6" },
    { "SHIFT-R", "MULTIACTIONBAR2BUTTON7" },
    { "SHIFT-F", "MULTIACTIONBAR2BUTTON8" },
    { "SHIFT-Z", "MULTIACTIONBAR2BUTTON9" },
    { "SHIFT-X", "MULTIACTIONBAR2BUTTON10" },
    { "SHIFT-C", "MULTIACTIONBAR2BUTTON11" },
    { "SHIFT-V", "MULTIACTIONBAR2BUTTON12" },
}

-- Modifier-click settings: { action, modifier }. "NONE" turns the modifier off.
ns.modifiedClicks = {
    { "SELFCAST", "NONE" },
}
