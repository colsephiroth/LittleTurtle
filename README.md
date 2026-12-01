# LittleTurtle Forever

A better out-of-the-box experience for World of Warcraft: Forever: the setup the game arguably
should have shipped with.

The first time you log in on a character, LittleTurtle sets up a sensible interface layout,
keybindings, game settings and OneForAll profile, and makes each kind of mark on the map come from
one addon. Everything is on by default and always reversible: what was there before is saved first,
and each step has a switch that puts it back. A help window then explains what was set up.
Updates need no action: when a new version of LittleTurtle sets something else, or one of the
addons it works with is installed or removed, it brings its setup up to date by itself at your next
login, and leaves what you have changed by hand as you have it.
LittleTurtle also pulls in a small set of recommended addons as dependencies, and builds on them
rather than repeating what they do.

## Requirements

- WoW: Forever (interface 16001)
- OneForAll (required)
- Spoken: English (`SpokenAll`, required)
- Auctionator, Questie, QuestieDB, Baganator, Shortest Path Forever, OpenMap and Forever Fishing (installed alongside; LittleTurtle still loads without them). They stay on their own settings, except for the few that the Map marks step sets in Shortest Path Forever, Questie and OpenMap

## Install

Install LittleTurtle with the CurseForge app: it installs OneForAll, Spoken: English,
Auctionator, Questie, QuestieDB, Baganator, Shortest Path Forever, OpenMap and Forever Fishing automatically. A manual zip download does not; in that case install those yourself
(LittleTurtle needs the first two to load) and copy this folder to `World of Warcraft\_forever_\Interface\AddOns\LittleTurtle`.

OpenMap is the large one: about 230 MB to download and 600 MB on disk, nearly all of it map art.

When you update a copy by hand, restart the game completely. This version added and renamed files
(`Core\Setup.lua`, `Core\IntroWindow.lua` in place of `Core\SetupWindow.lua`, `Modules\MapMarks.lua`,
`Modules\MapMarksData.lua`), and the game only picks up new files when it starts; `/reload` is not
enough.

## What happens on first login

A few seconds after a character's first login, once the world has loaded and you are out of combat
(otherwise when combat ends), LittleTurtle applies these five steps in order:

| Step | What it does | What is saved first |
| --- | --- | --- |
| Interface layout | Adds a "LittleTurtle" layout to Edit Mode and switches to it | Which layout was active |
| Keybindings | Puts the keys the game binds by default back to their defaults, then applies the key scheme described under Keybindings below. Keys you or other addons have bound elsewhere are left alone | Every keybinding you have, including keys bound in other addons, and the self-cast modifier |
| Game settings | Shows action bars 2 and 3 and sets the bundled game options | The old value of every option it changes, and whether the bars were shown |
| OneForAll settings | Switches OneForAll to the "LittleTurtle" profile | The profile the character was on |
| Map marks | Switches Shortest Path Forever's town marks on and the same marks off in the game's minimap tracking, Questie and OneForAll. In OpenMap: its duplicate icons off, its dungeon and raid entrances on, unexplored areas hidden (see Map marks below) | The old value of every setting it changes |

Then the help window opens, once per character, and says what was applied. If a step could not be
applied it says why. That step is not tried again at every login: it is tried again when
LittleTurtle is updated or when what it was missing has arrived, and with `/lt <step>`.

Each step is applied once and then kept up to date (see Updates below). A key or an option you
change by hand afterwards stays as you set it.

What the game keeps for the whole account (the account's key bindings, account-wide options, the
installed layout, the stored OneForAll profile, and the settings of Shortest Path Forever, Questie
and OpenMap) is set up and backed up once, not again for each character. What it keeps per character
(the minimap tracking among them) is done on each character's first login.

## Updates

Updating LittleTurtle needs no action, and neither does installing or removing one of the addons
it works with. A few seconds after every login, out of combat, each step that is switched on and
applied checks two things: whether LittleTurtle's own setup for it has changed (a new version sets
something else), and whether what it works with has (Questie or OpenMap installed or removed, a
game option that did not exist before). If so, the step brings itself up to date, thing by thing:

| What LittleTurtle finds | What it does |
| --- | --- |
| Still as LittleTurtle set it | It gets the new value |
| Changed by you since | Left as you have it, and listed on the step's page in the help window |
| New to LittleTurtle's setup | What it was is saved first, then it is set |
| No longer set by LittleTurtle | It gets its saved value back, unless you have changed it since |

One line in chat says which steps were brought up to date. The help window does not open for it.
A step that is switched off is never touched. A step that could not be brought up to date says so
once and is tried again at the next change, or with `/lt <step>`, not at every login.

For each step that means:

- **Interface layout:** a newer bundled layout replaces the installed "LittleTurtle" layout only
  while that is still exactly what LittleTurtle installed. One you have changed in Edit Mode is
  kept, and the help window says that a newer one is to be had with `/lt layout`. A character you
  have put on another layout stays on it.
- **Keybindings:** each key on its own. A key that still holds what LittleTurtle bound gets the new
  action; a key you have bound to something else since stays. The game's default keys are not
  looked up again for this.
- **Game settings:** each option and each of the two action bars on its own.
- **OneForAll settings:** each value LittleTurtle wrote into its profile on its own. What OneForAll
  added to the profile and what you changed in it stay.
- **Map marks:** each setting on its own, and the parts follow the addons: when Questie or OpenMap
  arrives after the setup, its part is set; when OpenMap goes away, or you switch its dungeon
  entrances off, OneForAll draws the entrances again.

`/lt <step>` (see Commands) still means "all of it, now": it also sets what you had changed by hand
in that step.

If you were set up by an earlier version (v1 or v2), nothing is applied again at the first login
with this one. What has LittleTurtle's value counts as LittleTurtle's from then on, what differs
counts as your own change and is left, and only what was never set is added (OpenMap's part, for a
character that was set up before OpenMap was installed).

## Undoing it

Every step is a switch under Setup in the options (Options > AddOns > LittleTurtle, or `/lt`).
Switching one off puts back what was there before: the layout that was active, every key
LittleTurtle changed, the old value of each option, the OneForAll profile, who drew which mark. Switching it on
again saves what is there at that moment and applies the step again. `/lt restore <step>` and
`/lt restore all` do the same as switching off.

The switches are for the whole account. A character you are not logged in on puts its own things
back the next time it logs in. The LittleTurtle layout and OneForAll profile stay installed, so you
can still pick them by hand. A layout or OneForAll profile you have chosen yourself since is not
changed back. Nothing is changed in combat: it waits until combat ends and says so in chat.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options panel |
| `/lt help` | Open the help window: what has been set up on this character, and how to undo it |
| `/lt restore <layout\|keybinds\|settings\|oneforall\|mapmarks\|all>` | Switch a step off and put back what was there before |
| `/lt layout` | Switch the step on and apply it again now: the layout is put back to the bundled version and activated |
| `/lt keybinds` | The same for the keybindings: the keys the game binds by default back to their defaults, then LittleTurtle's keys. `/lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt` also sets the modifiers (any of the four) |
| `/lt settings` | The same for the game settings and the extra action bars |
| `/lt oneforall` | The same for OneForAll: its LittleTurtle profile is put back to the bundled version |
| `/lt mapmarks` | The same for the map marks: Shortest Path Forever's town marks on, the same marks off elsewhere, OpenMap set as under Map marks below |
| `/lt share` | Offer every shareable quest in your log to the party |
| `/lt list` | Show modules and whether they are on |
| `/lt enable\|disable\|toggle <module>` | Switch a module (for a setup step: apply it, or put back what was there) |
| `/lt commands` | List the commands in chat |
| `/lt debug` | Toggle debug messages |

## Options

`/lt` opens the options panel (Options > AddOns > LittleTurtle). At the top is a button that opens
the help window. Below it the panel is split into sections, each under a header:

| Section | What is in it |
| --- | --- |
| Setup | A switch each for Interface layout, Keybindings, Game settings, OneForAll settings and Map marks. On means applied and kept up to date; switching one off puts back what was there before. |
| Keybinding modifiers | A dropdown each for Action bar 1, Action bar 2, Action bar 3 and the pet, stance or totem bar: None, Ctrl, Shift or Alt |
| Party quest sharing | Enable (the whole feature), Share quests while in a party, Minimap button |
| Advanced | Debug messages |

## Keybindings

The step works the same way every time it is applied:

1. The first time only, it saves every keybinding you have: each key and what it does, also keys
   bound to a macro, a spell, an item or a button of another addon, and the self-cast modifier.
2. Every key the game itself binds by default is put back to its default action.
3. LittleTurtle's keys are bound on top, and the result is saved.

Nothing else is changed. A key you have bound to a command, a spell, a macro or an item, and a
key another addon has bound, stays as it is, unless it is a key the game binds by default or
LittleTurtle uses that key. One thing counts as "LittleTurtle uses that key": the commands it
moves to other keys or leaves without one (the six in the table further down, the keys that flip
action bar pages and the pet bar's default keys) lose every key they had, also one you gave them
yourself.

The owner decided this on 2026-11-30, in place of resetting every keybinding to the game's
defaults first (a version that was never released): only the keys the game binds by default are
put back, so that LittleTurtle does not get in the way of other addons or of the rest of your
keybindings.

To know the game's defaults, LittleTurtle loads them once, reads them and loads your own
keybindings again straight away, without saving in between. It remembers them until the game is
patched. If your keybindings do not come back exactly as they were, it stops there with an
error: your saved keybindings are in force, and nothing is bound or saved.

Switching Keybindings off puts back the keys LittleTurtle changed: each one is bound to what it
had in part 1, or unbound if it had nothing, so a default key you had unbound is unbound again.
The self-cast modifier is as it was. Every other key stays as it is at that moment, also the keys
you or an addon have bound since the setup.

A key you bind by hand after the setup stays, unless you put it on a key the game binds by
default or on one of LittleTurtle's keys: those are overwritten the next time the keys are applied
(a modifier change, or `/lt keybinds`), and switching off gives them what they had in part 1. An
update of LittleTurtle is not such a time: it leaves every key you have bound by hand as it is.

Every action bar uses the same twelve keys, and each bar has its own modifier. With the LittleTurtle
layout an action bar is four buttons wide and three rows tall, and the keys sit on it the way they
sit on the keyboard:

| Row on screen | Keys | Buttons |
| --- | --- | --- |
| Top | `1 2 3 4` | 9 to 12 |
| Middle | `Q E R F` | 5 to 8 |
| Bottom | `Z X C V` | 1 to 4 |

The game fills those bars from the bottom row up, which is why button 1 is on `Z`. With another
layout the keys stay on the same buttons, so the rows may read differently.

You choose the modifiers under Keybinding modifiers in the options, or with `/lt keybinds`:

| Bar | Default modifier |
| --- | --- |
| Action bar 1 | none |
| Action bar 2 (bottom left) | Ctrl |
| Action bar 3 (bottom right) | Shift |
| Pet, stance or totem bar (first eight buttons) | Alt |

Each modifier is used by one bar, so choosing one that is taken swaps the two. While Keybindings is
switched on, a change binds the keys again straight away: the keys of the old modifiers go back to
what they were before LittleTurtle, then the keys are bound with the new ones. The keybindings
saved the first time are kept, so switching Keybindings off later still returns the keys you had
before LittleTurtle.

The last row follows your class. Those bars are a single row, so their first eight buttons take
`1 2 3 4 Q E R F` from left to right. A key can only hold one binding, so on hunters and warlocks
those keys drive the pet bar, on shamans the totem bar (where the game has one), and on every other
class the stance bar. LittleTurtle does this at every login: while Keybindings is switched on, it
points those keys at the right bar for the character. These are temporary bindings that are never
saved, and they stop when you switch Keybindings off.

The rest of that row's layer (`Z X C V`, and `G` and `T`) holds what the bar keys used to do. With
the default Alt:

| Key | What it does |
| --- | --- |
| `Alt-Z` | Hide the interface |
| `Alt-X` | Sit, or move down |
| `Alt-C` | Character window |
| `Alt-V` | Show enemy nameplates |
| `Alt-G` | Target last hostile |
| `Alt-T` | Reply to a whisper |

They move with the row's modifier. If you give that row no modifier, `G` stays Interact and target
last hostile is left without a key.

The step also binds `G` to interact with your target and `A` and `D` to strafe instead of turn,
unbinds `5` to `=`, the keys that flip action bar pages, and the default pet bar keys, and turns
self-cast on a modifier key off. Sheathe weapon ends up without a key.

## Map marks

Several of the addons installed with LittleTurtle draw the same marks on the world map and the
minimap. The Map marks step gives each kind of mark one source:

| Mark | Drawn by |
| --- | --- |
| Town marks: innkeepers, repair, banks, mailboxes, the auction house, class and profession trainers, weapon masters | Shortest Path Forever, on the map and the minimap |
| Flight masters | Shortest Path Forever on the map, the game's own tracking on the minimap |
| Quest givers, turn-ins and objectives | Questie |
| Dungeon and raid entrances | OpenMap when it is installed, otherwise OneForAll |
| Zone transitions, library books, guild members | OneForAll |
| The map itself: every zone joined into one map that zooms from the whole world down to street level | OpenMap, with unexplored areas hidden |

Shortest Path Forever draws the town marks because one of its settings covers both the map and the
minimap. For that, the step sets:

| Where | What |
| --- | --- |
| Shortest Path Forever | "Town service icons" to All towns, with repair on and stable masters, transmogrifiers, battlemasters and the vendor kinds off |
| The game's minimap tracking (per character) | Flight masters on; innkeepers, repair, bankers, mailboxes, auctioneers, class trainers and profession trainers off. Stable masters, battlemasters, low-level quests and tracking spells are not touched |
| Questie | Its flight master, innkeeper and mailbox pins off. Nothing else of Questie's is touched |
| OneForAll | Its flight master landmarks and its boat, zeppelin and tram landmarks off. Its dungeon and raid entrances too, but only while OpenMap draws them |
| OpenMap | Its icons for flight masters, boats, zeppelins and guild members off, its dungeon and raid entrances on, unexplored areas hidden |

OpenMap is there for the map, not for a second set of icons. Its flight masters, boats and
zeppelins have to go for another reason too: wherever OpenMap shows one of those, Shortest Path
Forever hides its own pin for it. With them off, Shortest Path's pins, routes and town marks show
on OpenMap's map as they did on the game's, and so do Questie's and OneForAll's. What stays
OpenMap's, because nothing else draws it: friends on the map, your party across the whole map, your
own arrow, the coordinates, the zone levels in its hover text and its map pins. Its own townsfolk
icons are off unless you switch them on in its menu.

Dungeon and raid entrances are the one mark OpenMap takes over: its entrances show a level range
and open its own map of the dungeon when clicked. So with OpenMap installed its entrances are
switched on and OneForAll's are switched off. Without OpenMap, OneForAll draws them as before and
its setting is not touched. If you disable OpenMap later, OneForAll gets the entrances back at
your next login.

OpenMap shows the whole map by default, explored or not. The step sets it to hide unexplored
areas, as the bundled OneForAll profile does on the game's own map. That is OpenMap's setting for
the whole account. A character that has its own choice there ("Only for this character" in
OpenMap's menu) keeps it, and the help window says so.

The first time you open the map, OpenMap asks you to choose between "Classic" and "OpenMap".
Choose "OpenMap": it changes nothing. "Classic" switches OpenMap's dungeon entrances off again, and
with OneForAll's off as well none are drawn for the rest of that session. At your next login
LittleTurtle takes OpenMap's switch as your choice and lets OneForAll draw the entrances again;
`/lt mapmarks` switches OpenMap's back on instead. "Classic" also hides the zone levels and the
level ranges under the entrances.

Nothing at all is changed unless Shortest Path Forever and QuestieDB (which Shortest Path reads its
town marks from) are both loaded: the help window then says "Needs Shortest Path Forever", and the
step is applied at the first login that has both. Without Questie or OpenMap the rest is still
applied. If Questie or OpenMap arrives after a character was set up, its part is set at that
character's next login.

What nobody draws under this split, because only Questie can and its pins for them are off unless
you switch them on in Questie's own menu: riding trainers, hunter pet and warlock demon trainers,
spirit healers and profession stations (anvil, forge, alchemy lab).

Which kinds are on is a list in `Modules\MapMarksData.lua`.

## Leveling with friends

While party quest sharing is on and you are in a party, each quest you accept brings up a small
Share button; one click offers it to the party. The game only allows an addon to share a quest from
a mouse click, so it cannot be fully automatic. Turn it on or off under Party quest sharing in the
options. Left-clicking the minimap button offers your quests to the party; right-clicking opens the
options.

## Adding a feature

Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`. See the header of
`Core\Modules.lua` for the module template, including how a module chooses its section and place
on the options panel, and the header of `Core\Setup.lua` for a feature that changes something the
game keeps and so has to save it first and be able to put it back.

## Testing

```
pip install lupa
python3 tests/harness.py .
```

This loads the addon against a mocked game and checks its behaviour; it should end with `PARTY OK`.
It cannot show that the real game behaves the same. To try a change in game, copy the folder into
`Interface\AddOns` and `/reload`; if you added or renamed a file, restart the game completely
instead, because new files are only picked up when it starts.
