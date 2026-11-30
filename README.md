# LittleTurtle Forever

A better out-of-the-box experience for World of Warcraft: Forever: the setup the game arguably
should have shipped with.

On first login a short setup window offers a sensible interface layout, keybindings and game
settings, one page each with a checkbox (ticked by default, untick what you don't want), and nothing
changes until you click Apply selected on the last page. LittleTurtle also pulls in
a small set of recommended addons as dependencies, and builds on them rather than repeating what
they do.

## Requirements

- WoW: Forever (interface 16001)
- OneForAll (required)
- Spoken: English (`SpokenAll`, required)
- Auctionator (installed alongside; LittleTurtle still loads without it)

## Install

Install LittleTurtle with the CurseForge app (or WowUp): it installs OneForAll, Spoken: English and
Auctionator automatically. A manual zip download does not; in that case install those yourself
(LittleTurtle needs the first two to load) and copy this folder to `World of Warcraft\_forever_\Interface\AddOns\LittleTurtle`.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options panel |
| `/lt list` | Show modules and whether they are on |
| `/lt enable\|disable\|toggle <module>` | Switch a module |
| `/lt layout` | Install and activate the bundled Edit Mode layout as "LittleTurtle" |
| `/lt keybinds` | Apply the LittleTurtle keybindings, with the modifiers chosen in the setup window |
| `/lt settings` | Apply the bundled game settings and show the extra action bars |
| `/lt oneforall` | Switch OneForAll to the bundled LittleTurtle profile |
| `/lt setup` | Open the setup window (also opens once on first login) |
| `/lt share` | Offer every shareable quest in your log to the party |
| `/lt debug` | Toggle debug messages |

Layout, keybindings and settings are only applied when you run the command, never at login. The one
exception is described under Keybindings below.

## Options

`/lt` opens the options panel (Options > AddOns > LittleTurtle). It is split into sections, each
under a header:

| Section | What is in it |
| --- | --- |
| Setup | A checkbox each for Layout, Keybinds, Game settings and OneForAll setup. Unticking one removes its `/lt` command and its page in the setup window. |
| Party quest sharing | Enable (the whole feature), Share quests while in a party, Minimap button |
| Advanced | Debug messages |

## Keybindings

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

The setup window's keybinding page lets you choose the modifiers:

| Bar | Default modifier |
| --- | --- |
| Action bar 1 | none |
| Action bar 2 (bottom left) | Ctrl |
| Action bar 3 (bottom right) | Shift |
| Pet, stance or totem bar (first eight buttons) | Alt |

Each modifier is used by one bar, so choosing one that is taken swaps the two. `/lt keybinds` applies
the same choice again.

The last row follows your class. Those bars are a single row, so their first eight buttons take
`1 2 3 4 Q E R F` from left to right. A key can only
hold one binding, so on hunters and warlocks those keys drive the pet bar, on shamans the totem bar
(where the game has one), and on every other class the stance bar. Once you have applied the
keybindings, LittleTurtle points those keys at the right bar each time you log in, on every
character. These are temporary bindings that are never saved, and they stop when you switch the
Keybinds module off.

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

The step also binds `G` to interact with your target and `A` and `D` to strafe instead of turn, and
unbinds `5` to `=`, the keys that flip action bar pages, and the default pet bar keys. Sheathe weapon
ends up without a key.

## Leveling with friends

While party quest sharing is on and you are in a party, each quest you accept brings up a small
Share button; one click offers it to the party. The game only allows an addon to share a quest from
a mouse click, so it cannot be fully automatic. Turn it on or off under Party quest sharing in the
options. Left-clicking the minimap button offers your quests to the party; right-clicking opens the
options.

## Adding a feature

Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`. See the header of
`Core\Modules.lua` for the module template, including how a module chooses its section and place
on the options panel.
