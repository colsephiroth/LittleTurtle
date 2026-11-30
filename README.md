# LittleTurtle

An all-in-one companion addon for World of Warcraft: Forever. It builds on top of
OneForAll rather than repeating it, and carries a personal
UI setup (Edit Mode layout and keybindings) that can be applied with one command each.

## Requirements

- WoW: Forever (interface 16001)
- OneForAll (required)
- Spoken: English (`SpokenAll`, required)

## Install

Copy this folder to `World of Warcraft\_forever_\Interface\AddOns\LittleTurtle`.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options panel |
| `/lt list` | Show modules and whether they are on |
| `/lt enable\|disable\|toggle <module>` | Switch a module |
| `/lt layout` | Install and activate the bundled Edit Mode layout as "LittleTurtle" |
| `/lt keybinds` | Apply the bundled keybindings |
| `/lt settings` | Apply the bundled game settings and show the extra action bars |
| `/lt setup` | Open the setup window (also opens once on first login) |
| `/lt debug` | Toggle debug messages |

Layout, keybindings and settings are only applied when you run the command, never at login.

## Adding a feature

Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`. See the header of
`Core\Modules.lua` for the module template.
