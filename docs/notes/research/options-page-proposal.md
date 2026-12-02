# Options page rearrangement (proposal, 2026-12-01; awaiting the owner's approval)

Owner: "our settings page ugly / not user friendly"; agreed to reorganise inside the game's
Settings panel instead of a custom window. API facts from the Forever UI source, not run in game.

Proposed (alternative A): main page with only switches + one sub-page for modifier keys. Child
rows indented and greyed while their parent is off (`SetParentInitializer`, modify predicates).
Sub-page via `Settings.RegisterVerticalLayoutSubcategory(parent, name)`; it is hidden behind an
arrow in the AddOns list until expanded, so the main page has a "Modifier keys [Change]" button
(`Settings.OpenToCategory(sub:GetID())`). Fallback when the client lacks the sub-page function:
dropdowns indented under Keybindings on the main page (alternative B).

```
LittleTurtle (main; /lt and the turtle's right-click land here)
  What LittleTurtle set up  [Show]
    "Opens the help window: what was set up on this character, one page per part. Also /lt help."
  -- Set up for you --  (header tooltip: "Each part is set up once per character. Switch one off to get back what you had.")
  [x] Interface layout   "Arranges the action bars and frames on your screen. Off: back to the layout you had before."
  [x] Keybindings        "The same keys on every action bar: 1 2 3 4, Q E R F, Z X C V. Off: the keys LittleTurtle changed go back to what you had before."
      > Modifier keys [Change]  (greyed while Keybindings is off) "Pick the key you hold for each action bar: none, Ctrl, Shift or Alt."
  [x] Game settings      "Shows action bars 2 and 3 and turns on handy options such as auto-loot. Off: the values you had before come back."
  [x] OneForAll settings "Sets up the OneForAll addon: it accepts and turns in quests, sells junk and repairs. Off: back to the profile you had before."
  [x] Map marks          (tooltip unchanged)
  [x] Other addons       (tooltip unchanged; the OpenMap sharing sentence must stay)
  -- Minimap buttons --
  [x] Turtle button      "Shows the turtle button on the minimap. Right-click it to open this page."
      > [x] Keep other buttons behind it (greyed while the turtle is hidden) "Tidies the other addons' minimap buttons away behind the turtle. Left-click the turtle to see them. Off: every button goes back to where it was."
  -- Party quest sharing --
  [x] Share quests with my party  (tooltip unchanged)
      > [x] Share button on new quests (greyed while sharing is off; tooltip unchanged)
  [x] Question mark button  "Shows the yellow question mark button on the minimap. It stays, dimmed, while sharing is off."

LittleTurtle > Keybindings (sub-page)
  -- Key held for each bar --  (header tooltip: "Every bar uses the same keys. Hold this bar's key to use it.")
  Action bar 1 [None] / Action bar 2 [Ctrl] / Action bar 3 [Shift] / Pet/Stance/Totem bar [Alt]
    (greyed while Keybindings is off) "The key you hold with this bar's keys. Picking one that another bar uses swaps the two."
```

- Debug messages row removed from the page (`/lt debug` stays); "Advanced" header goes.
- No saved-setting key changes; no migration. Dropdown labels must come from help data, not by
  editing `sections[].label` (inside the keybindings' signature).
- Build: mostly `Core/Settings.lua` (explicit ordered page description; keep initializers),
  module descs/labels, harness OPTIONS block and Settings stub, README, notes.
- Open choices: rename "OneForAll settings" / "Other addons" (candidates "Quest and vendor
  helpers", "Other addons' pop-ups"; recommended: keep); keep or drop the "Share button" row.
- Unverified: sub-pages and parent/child rows for an addon on Forever; a child button row;
  greying when the parent is flipped from outside; the Defaults button on the sub-page.
