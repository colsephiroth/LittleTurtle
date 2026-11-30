# LittleTurtle

World of Warcraft: Forever addon. CurseForge listing name: "LittleTurtle Forever" (project ID 1841425). Folder and in-game name stay `LittleTurtle`. Owner: colsephiroth. Licence: MIT.

This file is the handoff from the chat session that built the first version (2026-11-29). Read it before changing anything.

## Purpose

A better out-of-the-box experience for WoW: Forever, shared with friends through CurseForge: they install this one addon, the CurseForge app pulls in the dependencies, and a setup window configures everything.

Tests for any new feature or dependency:

1. Would a new player be better off with this on from the first login?
2. Does it look and feel Blizzard-native?

## Rules the owner has set

- **Blizzard-native look.** No reskins (no ElvUI, EllesmereUI, Bartender, Plater-style replacements). Use the game's standard frame templates, fonts and buttons.
- **Nothing silent.** Layout, keybindings, settings and addon configuration apply only when the player clicks Apply selected in the setup window or runs a command. Never at login. The setup window's checkboxes only record choices; paging through it changes nothing.
  - One exception, approved by the owner on 2026-11-30: once the player has applied the keybinding step, the Keybinds module re-points the "extra bar" keys at the bar the character's class uses (pet, stance or totem) at each login, with override bindings that are never saved. A key can hold only one binding, and this is what lets one set of keys work on every character. Switching the module off clears them.
- **No duplication.** Do not reimplement what a dependency already does. The first example module (auto-sell and repair) was removed for this reason.
- **No release without the owner's say-so.** Pushing a `v*` tag publishes to CurseForge. Do not tag unprompted.
- Minimap button does not toggle anything; toggles live in the options panel.

## Status: NOT yet verified in the live client

Everything passes the stubbed harness in `tests/`. As of this handoff almost nothing has been confirmed in game. The owner's AddOns copy had stale files until the very end of the session, so earlier in-game observations do not count. First job in the new session: have the owner `/reload` (or restart the client), run `/lt setup`, and fix what breaks.

Least certain parts, most likely to need fixes:

- `Modules/Layout.lua`: Edit Mode calls (`C_EditMode.ConvertStringToLayoutInfo`, `GetLayouts`, `SaveLayouts`, `SetActiveLayout`), written from the retail API. Active layout index is assumed to be preset count + position in the saved list.
- `Modules/GameSettings.lua`: showing action bars 2 and 3 through `Settings.SetValue("PROXY_SHOW_ACTIONBAR_n", true)`, with a CVar fallback. Some CVar names may not exist on Forever; the command reports those. `xpBarText` (the numbers on the experience bar, added 2026-11-30 at the owner's request) is the retail name and has not been checked on Forever.
- `Core/SetupWindow.lua`: appearance (template `BasicFrameTemplateWithInset`, spacing, text fit), the step checkbox (`UICheckButtonTemplate`, its `.Text` label, clickable label via hit-rect insets) and the secure reload button.
- `Core/Settings.lua`: `Settings.RegisterAddOnSetting` signature (category, variable, key, table, type, name, default). The section headers (added 2026-11-30, harness only): `CreateSettingsListSectionHeaderInitializer(name)` added with `layout:AddInitializer(...)`, where the layout is the second value `Settings.RegisterVerticalLayoutCategory` returns, and the assumption that `Settings.CreateCheckbox` adds its row to that same layout, so headers and checkboxes show in the order the code adds them. Without the function or the layout the panel is built as the old flat list; a function that exists but draws nothing or errors is not caught.
- `Modules/OneForAllSetup.lua`: writes OneForAll's saved data directly (see below).
- `Modules/PartyQuests.lua`: `QUEST_ACCEPTED` argument shape, minimap button placement and texture.
- `Modules/Keybinds.lua` (reworked 2026-11-30, harness only):
  - The binding command names on Forever: `INTERACTTARGET`, `STRAFELEFT`, `STRAFERIGHT`, `REPLY`, `TOGGLECHARACTER0`, `SITORSTAND`, `NAMEPLATES`, `TOGGLEUI`, `TARGETLASTHOSTILE`, `ACTIONPAGEn`, `PREVIOUSACTIONPAGE`, `NEXTACTIONPAGE`, `SHAPESHIFTBUTTONn`, `BONUSACTIONBUTTONn` (pet bar), `MULTICASTACTIONBUTTONn` (totem bar, probably absent). `SetBinding` may accept a name the client doesn't know, so check each key in the game's Key Bindings panel.
  - The override bindings: `SetOverrideBinding(owner, false, key, command)` with an ordinary binding command, set at `PLAYER_LOGIN` (deferred to `PLAYER_REGEN_ENABLED` in combat), and whether they win over the keys' defaults.
  - Totem detection walks `GetNumBindings()`/`GetBinding(i)` looking for `MULTICASTACTIONBUTTON1`.
  - The setup page's controls: `UIRadioButtonTemplate` (with a textured fallback), the 4x4 grid's spacing, and whether the page's text clears the grid at the window's new height (450).

## Platform facts (WoW: Forever)

- Client 1.60.1, `## Interface: 16001`, Lua 5.1. Game type "forever" (internal name Camelot). Install folder `_forever_`.
- Uses the modern Mainline (Midnight-era, 12.1.5) addon API, not the Classic API. Secret values apply: no logic on combat state, no combat log for addons, no addon comms in instances.
- `WOW_PROJECT_ID` is reported as both 1 and 18 by different sources. Check in game: `/dump WOW_PROJECT_ID`, `/dump select(4, GetBuildInfo())`.
- **`ReloadUI()` is protected.** Addons cannot call it. Use a `SecureActionButtonTemplate` button with `type=macro`, `macrotext=/reload`, anchored to the parent frame (a secure button cannot be anchored to an ordinary region). See `Core/SetupWindow.lua`.
- **`QuestLogPushQuest()` only works straight from a mouse click, and not in combat.** From an event or timer it raises ADDON_ACTION_BLOCKED. This is why quest sharing is one click per quest. Do not work around it by piggybacking on unrelated clicks; the owner was told this option exists and it was left out on purpose.
- Bindings and action bar toggles are blocked in combat. Every apply step checks `InCombatLockdown()`.
- New files in an addon load only after a full client restart. Edits to existing files need only `/reload`.
- Addon textures must be TGA or BLP (PNG is not usable in game).

## Layout of the repo

```
LittleTurtle.toc          manifest; load order matters (Core, then Modules, then Core\Boot.lua last)
Core/Init.lua             namespace `ns`, Print/Debug, ApplyDefaults, global `LittleTurtle`
Core/Events.lua           one frame, ns:RegisterEvent(owner, event, handler)
Core/Database.lua         LittleTurtleDB (account-wide), defaults, migrations hook
Core/OneForAll.lua        ns:OneForAllHandles(key): true when OneForAllDB.qol[key] is on
Core/Modules.lua          ns:NewModule(name, info), enable/disable, per-module db and options, `section`/`order` for the options panel
Core/Settings.lua         options panel generated from modules (Options > AddOns > LittleTurtle), in sections under the game's section headers
Core/Slash.lua            /lt and /littleturtle; ns:RegisterCommand(name, fn, help)
Core/SetupWindow.lua      setup wizard: a checkbox page per step, one "Apply selected" at the end; ns:RegisterSetupStep{key, order, title, text, label, apply} plus optional own controls {controlsHeight, build, refresh, open}
Core/Boot.lua             ADDON_LOADED: db, modules, settings. PLAYER_LOGIN: enable modules, first-run window
Modules/Layout*.lua       /lt layout, bundled Edit Mode layout string (LayoutData.lua)
Modules/Keybind*.lua      /lt keybinds, the modifier grid on the setup page, class-following extra bar keys; the scheme is in KeybindData.lua
Modules/GameSettings*.lua /lt settings, bundled CVars and action bars
Modules/OneForAll*.lua    /lt oneforall, bundled OneForAll profile (OneForAllData.lua)
Modules/PartyQuests.lua   quest share prompt, minimap button, /lt share
Media/                    Logo.tga (128), LogoRound.tga (64, minimap), Logo.png (not packaged)
docs/                     CurseForge description, logo sources
tests/harness.py          stubbed load and behaviour test
.pkgmeta, .github/        packaging and release workflow
```

No libraries (no Ace3). A feature is one file in `Modules\` plus a line in the `.toc`; the template is in the header of `Core/Modules.lua`. Modules register commands and setup steps in `OnEnable` and remove them in `OnDisable`.

The options panel is sectioned (2026-11-30): "Setup" (Layout, Keybinds, Game settings, OneForAll setup), "Party quest sharing" (Enable, Share quests while in a party, Minimap button), "Advanced" (Debug messages). A module names its section with `section` in its `NewModule` info and its place with `order`; with no `section` it gets one of its own, headed by its title, where its checkbox reads "Enable" and its options drop the "Title: " prefix. The `.toc` order only breaks ties: modules with the same number, or with no `order` (those come last).

## Commands

`/lt` options, `/lt setup` window (also opens once on first login; `LittleTurtleDB.setupShown`), `/lt layout`, `/lt keybinds`, `/lt settings`, `/lt oneforall`, `/lt share`, `/lt list`, `/lt enable|disable|toggle <module>`, `/lt debug`.

## Dependencies

- `.toc`: `## Dependencies: OneForAll, SpokenAll`. Open question: drop `SpokenAll` from the `.toc` (LittleTurtle uses no Spoken code); the owner has not decided.
- `.pkgmeta` `required-dependencies`: `oneforall-forever`, `spoken-english`, `auctionator`. This, not the `.toc`, is what makes the CurseForge app install them. A wrong slug makes the packager's CurseForge upload fail, and with it the whole release.
- **OneForAll** (GPL-3.0, by Smoergi). Do not copy its code into this MIT project. It has no documented API, but its namespace is reachable: 6.5.0 exposes the whole addon as the global table `OneForAll` (`_G[ADDON] = FLT` in its `Data.lua`), for example `OneForAll:ToggleUI()`, `OneForAll:OpenPanel(key)` and the global function `OneForAll_Binding("window")`. None of it is versioned, so anything that leans on it needs rechecking when OneForAll updates. `Modules/OneForAllSetup.lua` mirrors what its own profile switch does (`UI/Profiles.lua`, functions `apply` and `P.Switch`): store `OneForAllDB.profiles[name]`, set `OneForAllCharDB.profile`, and set the live tables (`qol`, the SCALARS list, `dungeonBrowse`, `window.alpha`, char `tabs`/`tabOrder`) so its logout save writes the same thing. Checked against 6.4.0 and 6.5.0. Recheck that file when OneForAll's major version changes.
- **Auctionator** (CurseForge project 6124, slug `auctionator`; it has release files tagged 1.60.x). Added 2026-11-30 at the owner's request, as a CurseForge dependency only: it is not in the `.toc`, because LittleTurtle uses none of its code and should still load if a player disables it. It was picked over TradeSkillMaster because it stays close to the stock auction house and needs no desktop app. OneForAll 6.5.0 reads auction prices from it (its "Auction prices from" option, Auto by default) and sends shopping lists to it.
- **Spoken** is not configured by the setup window. Its settings are per character (AceDB style) and it is unknown which differ from defaults. The owner was asked and has not answered.

## Where the bundled data came from

- Layout: the owner's "cole layout" from `WTF\Account\<acct>\edit-mode-cache-account.txt`, converted to an export string (`5 <type> 59 <systems>`).
- Keybindings: originally the owner's `WTF\Account\<acct>\bindings-cache.wtf` (only differences from defaults: Q E R F Z X C V on the main bar, Ctrl and Shift layers for the two bottom bars, 5 to = unbound), plus self-cast modifier NONE. Reworked on 2026-11-30 into a scheme, with the owner's decisions:
  - The same twelve keys on every action bar, and a modifier per section that the player picks on the setup page (defaults: bar 1 none, bar 2 Ctrl, bar 3 Shift, extra bars Alt). The choice is saved in `LittleTurtleDB.modules.Keybinds.modifiers`; `applied = true` there is what switches the login overrides on.
  - Key order, per section (`keys` in the data file; changed 2026-11-30 after the owner saw it in game). The three action bars: buttons 1-4 on `Z X C V`, 5-8 on `Q E R F`, 9-12 on `1 2 3 4`. The bundled layout draws each action bar 4 wide and 3 rows tall and the game fills them from the bottom row up (button 1 bottom left), so this is what makes a bar read like the keyboard, `1 2 3 4` on top and `Z X C V` at the bottom. It depends on that layout's 4x3 bars and the bottom-up fill, and is unverified beyond the owner's screenshot. With keys in plain button order the rows read upside down, which is what the owner reported.
  - The extra bars (pet, stance, totem) are single rows, so their buttons 1-8 stay on `1 2 3 4 Q E R F` (the extra section's `keys` list; the owner may raise it to 10 buttons). The rest of that layer carries the displaced defaults as real saved bindings on the extra section's modifier, so they move with it: Z hide UI, X sit, C character window, V nameplates, G target last hostile, T reply. With no modifier on that section, bare `G` stays Interact. Sheathe weapon is left unbound.
  - `G` interact, `A`/`D` strafe, `5` to `=` unbound.
  - Action bar paging, the default pet bar keys and any old keys of the six displaced commands are unbound by command before the new ones are written.
  - Ideas the owner tried and dropped the same day: the displaced defaults on `5`/`6`/`7`, and on Alt with letters outside the bar keys (`Alt-T/G/B/H/N/U/L`).
- Game settings: chosen from `config-cache.wtf` (account and character), plus `xpBarText = 1` (experience bar text always shown), which the owner asked for on 2026-11-30. Left out on purpose: graphics, sound, frame rate, profanity filter, Lua error display, and anything OneForAll manages (camera zoom, soft-target interact, loot outline).
- OneForAll profile: the owner's `OFAP1:` export string, converted to a Lua table. One deliberate change: `qol.bagSlots = false`, because the owner prefers the game's own free-slot count (`displayFreeBagSlots = 1`) and the two overlap.
- The layout and the OneForAll profile carry pixel positions from the owner's screen; they may sit differently on other resolutions.

## Testing

```
pip install lupa
python3 tests/harness.py .
```

It loads the addon under Lua 5.1 against mocked game functions, checks the options panel (the mock layout records headers and checkboxes in the order added: the sections, what sits under each, the flat fallback without the header function, the `order` field) and clicks through the keybinding page (modifier grid, what Apply binds, the class-following overrides), the setup window (checkbox defaults, paging, unticking, the combat guard, the final apply) and party quest sharing. Expect `OPTIONS OK`, `KEYS OK`, then `SETUP OK`, and `PARTY OK` on the last line. It is a mock: it proves logic and syntax, not that the real API behaves the same. Extend it when adding modules.

CI: `.github/workflows/tests.yml` runs the harness on every pull request and on pushes to `main`. At the owner's request (2026-11-30) a pull request into `main` from a branch of this repository is merged automatically (rebase, branch deleted) once the harness passes. Open it as a draft to hold it back; that includes pull requests that change the workflows themselves, which merge the same way. Merging is not releasing: a release is still a `v*` tag, on the owner's say-so.

## Owner's machine (Windows)

- Game: `C:\Program Files (x86)\World of Warcraft\_forever_\`
- Installed copy: `...\_forever_\Interface\AddOns\LittleTurtle` (a plain folder, not a git checkout; matched GitHub `main` at the end of the chat session). Suggested: develop in a git clone and make this folder the clone, a junction to it, or a copy step, so the two cannot drift.
- Saved variables: `...\_forever_\WTF\Account\<acct>\SavedVariables\LittleTurtle.lua`. It still has a harmless leftover `Vendor` entry from the removed module.
- Other addons installed: OneForAll, Forever Fishing, the Spoken family. BugSack was uninstalled; errors show in the game's own popup (`scriptErrors` is on).

## Release

- GitHub: https://github.com/colsephiroth/LittleTurtle (public, `main`).
- `.github/workflows/release.yml`: on a `v*` tag, BigWigsMods/packager builds the zip, replaces `@project-version@` in the `.toc`, and uploads to GitHub Releases and CurseForge. Repo secret `CF_API_KEY` is set. `## X-Curse-Project-ID: 1841425` is in the `.toc`.
- Released: `v0.1.0-beta1` (2026-11-30), the first beta, published at the owner's request before any in-game test so the CurseForge install path can be tried. The packager (v2.7.0) detects Forever from `## Interface: 16001` on its own and uploaded it as a 1.60.1 beta; a tag containing "beta" uploads as a beta, "alpha" as an alpha, anything else as a full release. The CurseForge app only offers beta files when the addon's release type is set to Beta.
- CurseForge page text: `docs/curseforge-description.md`. Logo: `docs/logo-400.png`.

## Open items

1. In-game test of every setup step and the party quest sharing; fix what breaks.
2. Decide whether `SpokenAll` stays in the `.toc`.
3. Spoken configuration (needs the owner's list of changed settings).
4. Later betas as in-game fixes land (`v0.1.0-beta2`, ...), then a full `v0.1.0`. Each tag still needs the owner's say-so.
5. Candidate dependencies, ranked by worth adding (Auctionator was added on 2026-11-30; the owner uninstalled Questie and Baganator on 2026-11-29): quest helper (Questie), boss alerts (DBM/BigWigs), bags (Baganator), mail helper (could be a small module here), waypoint arrow (TomTom), map (Leatrix Maps), rare alerts. Reskins and nameplate addons are ruled out by the native-look rule.
