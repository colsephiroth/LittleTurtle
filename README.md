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

## Install

Install LittleTurtle with the CurseForge app (or WowUp): it installs OneForAll and Spoken: English
automatically. A manual zip download does not; in that case install those two yourself and copy this
folder to `World of Warcraft\_forever_\Interface\AddOns\LittleTurtle`.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options panel |
| `/lt list` | Show modules and whether they are on |
| `/lt enable\|disable\|toggle <module>` | Switch a module |
| `/lt layout` | Install and activate the bundled Edit Mode layout as "LittleTurtle" |
| `/lt keybinds` | Apply the bundled keybindings |
| `/lt settings` | Apply the bundled game settings and show the extra action bars |
| `/lt oneforall` | Switch OneForAll to the bundled LittleTurtle profile |
| `/lt setup` | Open the setup window (also opens once on first login) |
| `/lt share` | Offer every shareable quest in your log to the party |
| `/lt debug` | Toggle debug messages |

Layout, keybindings and settings are only applied when you run the command, never at login.

## Leveling with friends

While party quest sharing is on and you are in a party, each quest you accept brings up a small
Share button; one click offers it to the party. The game only allows an addon to share a quest from
a mouse click, so it cannot be fully automatic. Turn it on or off in the options. Left-clicking the
minimap button offers your quests to the party; right-clicking opens the options.

## Adding a feature

Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`. See the header of
`Core\Modules.lua` for the module template.
