# LittleTurtle

A better out-of-the-box experience for World of Warcraft: Forever: the setup the game arguably
should have shipped with.

On first login a short setup window offers a sensible interface layout, keybindings and game
settings, one step at a time, and nothing changes unless you click Apply. LittleTurtle also pulls in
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
| `/lt debug` | Toggle debug messages |

Layout, keybindings and settings are only applied when you run the command, never at login.

## Adding a feature

Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`. See the header of
`Core\Modules.lua` for the module template.
