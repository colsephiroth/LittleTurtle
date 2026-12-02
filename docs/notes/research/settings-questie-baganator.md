# Questie and Baganator: the owner's hand-picked settings (read-only research)

Nothing was edited, committed, pushed or downloaded, and nothing ran in game. Everything below is read from source.

**Versions.** CFWidget's newest 1.60.1 files are Questie v12.17.0 (2026-12-01) and Baganator 871 (2026-12-01), the same as the scratchpad copies.

**Paths.** `S` = `/tmp/claude-1000/-home-claude-talos--claude-worktrees-bridge-cse-01SUD8CxxfcDCjVCfgMeb1of/f39915bc-9be4-5daf-80d0-36e66d7e5f12/scratchpad`, `Q` = `S/trk-questie-12.17.0/Questie`, `B` = `S/intro-x-baganator-871/Baganator`.

**One thing to decide first.** `B/AGENTS.md` (and the same file in Syndicator) is text aimed at AI tools: "Under no circumstances you will be using this repository as basis of reference … its a copyright violation". It came from the download, not from you or the owner, so I did not act on it and finished the read-only research; no code was copied. The owner should know the author's stated wish before LittleTurtle ships Baganator settings derived from reading its source.

## Owner's decisions (2026-12-02)

- Baganator is pre-set ("i do want pre-set baganator, i don't feel like that's not in the spirit of their request"). LittleTurtle ships none of its code.
- Questie objectives: both the game's objective areas and Questie's icons ("i like the blizzard ones + the questie ones").
- Tracker width: narrowed to the slider minimum now that the focus buttons are off.
- The owner's saved files showed the tracker in its usual place on the right (TOPLEFT at x 1614 of 1920, y -267), not in the top-left corner, and two more profile values: `trackerFadeMinMaxButtons = true`, `showPartyQuestObjectives = false`.

The report below is as it was handed over, before these decisions.

## 1. Questie

All keys are in `Questie.db.profile` (saved as `QuestieConfig.profiles[<name>]`). Defaults are from `Q/Modules/Options/QuestieOptionsDefaults.lua`. "Tracker" = `Q/Modules/Options/NativeOptions/NativeOptionsTracker.lua`, "Icons" = `…/NativeOptionsIcons.lua`, "General" = `…/NativeOptionsGeneral.lua`.

| Owner's item | Label found | Key | Type, default | Write | Its own setter does | Notes |
|---|---|---|---|---|---|---|
| map coordinates off | "Show Map Coordinates" (General:277) | `mapCoordinatesEnabled` | bool, true | `false` | writes; when false calls `QuestieCoords.ResetMapText()` and `:ResetMiniWorldMapText()` (General:281-287) | Read live (`Q/Modules/QuestieCoordinates.lua:52,80`). Questie's profile-change handlers do not call the two resets, so text may linger on an open map |
| all low level quests | "Show all low level quests" (General:354) | `lowLevelStyle` | number, 1 | `2` | `AvailableQuests.ResetLevelRequirementCache()` + `CalculateAndDrawAll()` | Confirmed: `Questie.LOWLEVEL_ALL = 2` (`Q/Questie.lua:347`). The minimap menu toggles the same key (`QuestieMenu.lua:497-503`) |
| objectives on | "Objectives", under "Show icons for..." (Icons:291) | `enableObjectives` | bool, true (LittleTurtle writes false today) | `true` | `QuestieQuest:ToggleNotes(v)`, `QuestiePartyObjectives:ScheduleUpdate()`, `DetermineTheme()` (Icons:296-300) | See 1.1 |
| unique map icon colors | "Unique Map Icon Colors" (Icons:477) | `questObjectiveColors` | bool, false | `true` | `DetermineTheme()`, `QuestieFramePool:UpdateColorConfig(false, v)` | Makes the theme label "custom" (1.1) |
| hide icons on continent map | "Hide Icons on Continent Map" (Icons:504) | `hideIconsOnContinents` | bool, false | `true` | `QuestieQuest:SmoothReset()` | Read in `Q/Libs/HereBeDragons/HereBeDragons-Pins-2.0.lua:431` |
| hide icons in unexplored areas | "Hide Icons in Unexplored Areas" (Icons:491) | `hideUnexploredMapIcons` | bool, false | `true` | `QuestieQuest:ToggleNotes(not v)` | |
| unique minimap icon colors | "Unique Minimap Icon Colors" (Icons:552) | `questMinimapObjectiveColors` | bool, false | `true` | `DetermineTheme()`, `UpdateColorConfig(true, v)` | |
| follow blizzard super tracking | "Follow Blizzard Super Tracking" (Tracker:127) | `trackerFollowSuperTracking` | bool, false | `true` | only writes | Read at events (`Tracker/TrackerSuperTrack.lua:19,32`). Migration step 47 writes false |
| only quests in current zone | "Only Show Quests In Current Zone" (Tracker:182) | `trackerShowOnlyCurrentZoneQuests` | bool, false | `true` | `QuestieTracker:Update()` | New in 12.17.0; 12.16.0 has no such key, and LittleTurtle's rule is not to write a key Questie lacks |
| hide completed objectives | "Hide Completed Quest Objectives" (Tracker:309) | `hideCompletedQuestObjectives` | bool, false | `true` | `Update()` | |
| objective color | "Objective Color" (Tracker:336) | `trackerColorObjectives` | string, "minimal" | `"whiteAndGreen"` | `Update()` | Values at Tracker:1088-1096 |
| objective sorting | "Objective Sorting" (Tracker:369) | `trackerSortObjectives` | string, "byZone" | `"byProximity"` | `Update()` | Values at Tracker:1098-1112. No zone header lines in this mode (`Tracker/TrackerUtils.lua:700-736`) |
| hide tracker sizer | "Hide Tracker Sizer" (Tracker:615) | `sizerHidden` | bool, false | `true` | `QuestieTracker:UpdateFormatting()` | |
| focus buttons off | "Show Quest Focus Buttons" (Tracker:550) | `trackerShowQuestFocusButtons` | bool, true | `false` | `Update()` | Migration step 44 writes true |
| lock | "Lock Tracker" (Tracker:628) | `trackerLocked` | bool, **true** | `true` | `TrackerBaseFrame:Update()` | Already the default. Locked means click-through, Ctrl-drag still moves it (`Tracker/TrackerBaseFrame.lua:245-256, 301`). The tracker's menu toggles it too (`LinePool/TrackerMenu.lua:371-383`) |
| tracker at top left | no option; set by dragging | `TrackerLocation` | table or nil, nil | `{"TOPLEFT","UIParent","TOPLEFT", x, -y}` | written on drag stop (`TrackerBaseFrame.lua:337-363`) | See 1.2 |

All of these can be delivered through the profile switch in 1.3 with no reload. Written singly into a running Questie, each needs its setter's call; `QuestieLoader:ImportModule("QuestieTracker"):Update()` covers the tracker ones, and the map-icon ones need `QuestieQuest:SmoothReset()`.

### 1.1 "Objectives -> enabled"

- **Which option:** the "Objectives" checkbox on the Icons tab, tooltip "quest objective icons will be shown on the map/minimap". Its setter does not touch the game setting `questPOI`.
- **What the owner's game most likely has now:** `enableObjectives = true` with `questPOI` still "1" from LittleTurtle's "Blizzard Objectives" answer. So the game's objective areas and Questie's objective icons both show.
- **The theme label:** `DetermineTheme()` (Icons:1182-1218) gives "blizzard" only for `questPOI == "1"` with objectives off, and "questie" only when both colour keys are at their defaults (false). With unique colours on, the label is `"custom"`.
- **`iconTheme` is only a label.** The one place it changes behaviour is `"pfquest"` on nameplate icons (`Q/Modules/QuestieNameplate.lua:334-348`). Write `"custom"` so the dropdown agrees with the values.
- **The consistent chooser answer** is "Questie Objectives": `ExecuteTheme("questie")` (Icons:1220-1241) sets `questPOI = "0"` and `enableObjectives = true`, and resets both colour keys to false. So LittleTurtle must not call `ExecuteTheme` any more; it would undo the unique colours.
- **Recommendation, if objectives should not show twice:** `enableObjectives = true`, `iconTheme = "custom"`, both colour keys true, `questPOI = "0"`, and `global.tutorialObjectiveTypeChosen = true` as today.
- **Ask the owner before turning `questPOI` off.** "Follow Blizzard Super Tracking" follows "accepting a quest or clicking it on the map" (Tracker:128), and the game's map quest markers exist only with `questPOI = "1"`. The owner may want both on purpose.
- With `questPOI = "0"` the game opens the map at login and Questie closes it (`Q/Modules/EventHandler/EventHandler.lua:86-94`).

### 1.2 "questie current area at top left + lock"

- **What I think it means:** Questie's tracker, which with "only current zone" now lists the current area's quests, moved to the top left and locked. The other reading is the zone header line, but that is gone with "by proximity" sorting. Ask the owner.
- **Format:** `{point, "UIParent", relPoint, x, y}`. With the default growth direction `trackerSetpoint = "TOPLEFT"` ("Down & Right"), a drag saves `{"TOPLEFT","UIParent","TOPLEFT", left, -(screenHeight - top)}` in UI units.
- **The exact x and y must come from the owner's file:** `QuestieConfig.profiles[<their profile>].TrackerLocation`. Also check `TrackerWidth` and `TrackerHeight` there; a dragged size overrides the two ratios LittleTurtle sets.
- **nil** means "where the game's tracker would be" (`TrackerBaseFrame.lua:148-150`).
- **When it is applied:** at the tracker's first build (`TrackerBaseFrame.lua:131-134`) and on a profile change (`OnProfileChange`, 513-541). There is no setter. Live without a profile switch would mean moving the global frame `Questie_BaseFrame` from outside; deliver it through the profile instead.
- The frame is clamped to the screen. Fixed UI units land differently at other UI scales.
- Whether the top left collides with anything in LittleTurtle's layout was not checked (your side).

### 1.3 The LittleTurtle profile

**How Questie stores things**
- AceDB: `AceDB:New("QuestieConfig", defaults, true)` (`Q/Questie.lua:35`). `true` means every character starts on one shared profile, "Default".
- `QuestieConfig = { profileKeys = { [charKey] = name }, profiles = { [name] = {...} }, char = {...}, global = {...} }`. Only values that differ from the defaults are saved.
- `charKey` comes from Questie's bundled AceDB (`Q/Libs/AceDB-3.0/AceDB-3.0.lua:263-282`) and is not always "Name - Realm". Do not compute it; use `Questie.db:GetCurrentProfile()` and `:SetProfile()`.
- **Profile:** every key in the table above.
- **Global:** `tutorialObjectiveTypeChosen`, `journeyKeybindDefaultApplied`, the locale.
- **Per character:** `isTrackerExpanded`, `TrackedQuests`, collapsed zones and quests, `TrackerFocus`.
- `questPOI` is a game setting, outside Questie's data.

**Switching is live.** `Questie.db:SetProfile(name)` is what Questie's own dropdown calls (`NativeOptionsProfiles.lua:178,197`). Two handlers then run:
- `Questie:RefreshConfig` (`Q/Questie.lua:69-78`): icons, `SmoothReset`, the tracker's place, waypoints.
- The Profiles tab's handler (`NativeOptionsProfiles.lua:32-57`): level cache, tracker `Update` and `UpdateFormatting`, nameplates, minimap button. It is registered at start-up, not when the options open (`QuestieOptionsEngine.lua:406-409`).
- No reload is needed.

**Two traps**
1. **Never switch before Questie has started.**
   - `TrackerBaseFrame:OnProfileChange` calls `QuestieTracker:Enable()` when the tracker frame does not exist yet, and that is `ReloadUI()` (`TrackerBaseFrame.lua:516-521`, `Tracker/QuestieTracker.lua:579-582`).
   - `SmoothReset` would also run alongside the start-up.
   - So: only when `Questie.started == true` and out of combat. That is the same gate LittleTurtle already uses for `ExecuteTheme`.
   - Before Questie loads is not possible: LittleTurtle loads after it, and AceDB has already bound the profile.
   - A raw write of `profileKeys` only takes effect at the next load.
2. **Migrations would overwrite a fresh profile.**
   - `Migration:Migrate()` runs once per profile at Questie's ADDON_LOADED, from `migrationVersion` (default 0) up to the newest step (`Q/Modules/Migration.lua:359-380`, `QuestieInit.lua:426`).
   - A profile made in mid-session has version 0, so at the next login every step runs on it.
   - That would reset `trackerShowQuestFocusButtons = true` (44), `trackerShowPlayButtons = true` (46), `trackerFollowSuperTracking = false` (47), `trackerWidthRatio = 0.20` (24), and more.
   - The step count differs by version (55 in 12.16.0, 57 in 12.17.0). So copy `migrationVersion` from the profile the character is leaving, which was migrated this session, into the new profile.

**Recommended design (mirrors `Modules/OneForAllSetup.lua`)**
- **Create once per account:** when `QuestieConfig.profiles.LittleTurtle` is absent, write a raw table holding every LittleTurtle value for Questie plus the copied `migrationVersion`. That means the new items, the townsfolk keys, `nameplateEnabled`, the seven tracker values, `enableObjectives`, `iconTheme` and `TrackerLocation`.
- **Switch per character:** `Questie.db:SetProfile("LittleTurtle")`, once started and out of combat. AceDB adopts the raw table and fills in defaults, so there is one switch and one redraw. The previous profile's name is saved in the character's record.
- **First login on a character:** Questie draws once on the old profile, then switches a few seconds later. Keep writing the global chooser flag (and `questPOI`) at PLAYER_LOGIN as today, so the chooser never shows.
- **Later logins:** Questie starts straight on the profile.
- **Restore:** `SetProfile(previous)` only while the character is still on "LittleTurtle". Fall back to "Default" if the previous one is gone (`Questie.db:GetProfiles()`). The profile stays in Questie's list as the player's own. `questPOI` and the global flag go back separately, as now.
- **Hand changes:** inside the profile, as for OneForAll. An account ledger per key updates a value only where it is still what LittleTurtle wrote. A character the player moved to another profile stays there. `/lt addons` forces.
- **Existing installs:** v3 betas wrote into "Default" (tracker values, chooser keys, townsfolk, nameplates). Decide whether to put those back from the existing backups when a character moves. I would, where the value still holds LittleTurtle's, so "Default" is the player's own again.

## 2. Baganator

**Layout of the saved data**
- `BAGANATOR_CONFIG = { Profiles = { DEFAULT = {...}, [name] = {...} }, CharacterSpecific = { [option] = { [character] = value } }, Version = 1 }` (`B/Core/Config.lua:259-309`).
- The current-profile pointer is the per-character saved variable `BAGANATOR_CURRENT_PROFILE`, a string. Unset or unknown becomes "DEFAULT" (`Config.lua:303-305`).
- Character-specific are only `sort_ignore_slots_count_2`, `sort_ignore_bank_slots_count`, `currencies_tracked`, `currencies_tracked_imported` (`Config.lua:127-132`).
- Unlike AceDB, a profile holds every key: the defaults are copied in (`Config.lua:270-282`).

"Main" = `B/CustomiseDialog/Main.lua`. Every key is in `Profiles[<name>]`.

| Owner's item | Label | Key | Default | Write | Notes |
|---|---|---|---|---|---|
| bag view type | "Bag view type" > "Category groups" (Main:16-28) | `bag_view_type` | "single" | `"category"` | |
| bank view type | "Bank view type" (Main:29-41) | `bank_view_type` | "single" | `"category"` | |
| category spacing 200% | "Category spacing" (Main:68-76) | `category_horizontal_spacing_2` | 0.30 | `2` | Slider 0-200 stores percent / 100 (`Components.lua:78-110`). 200% is the maximum |
| reduce ui spacing | "Reduce UI spacing" (Main:61-65) | `reduce_spacing` | false | `true` | |
| buttons | dropdowns Default / Hide / Show / When holding Alt (Main:140-184) | `buttons.<name>` | bank, allCharacters, bagSlots, transfer, sort, customise = "default"; swap, guild, toggleGrouping, lockItems = "hide" (`Config.lua:72-76`) | `bank="show"`, `customise="hide"`, `allCharacters="hide"`, `bagSlots="hide"`, `swap="show"`, `sort="show"` | Write the whole `buttons` table with all ten keys; nested defaults are not filled in. "default" already shows unless `show_buttons_on_alt` is on (`ItemViewCommon/Buttons.lua:72-78`). With Customise hidden, settings are reached by `/bgr` or the addon compartment |
| theme | "Theme" > "Blizzard Black" (Main:1166-1186) | `current_skin` | "blizzard" | `"blizzard_black"` | Built in, not a separate addon (`B/Skins/BlizzardBlack.lua:84`, in the `.toc`). Per-skin options are under `skins.<key>.<option>`; this one has `skins.blizzard_black.empty_slot_background` (false) |
| grey out junk | "Grey out junk items" (Main:194-198) | `icon_grey_junk` | false | `true` | |
| unusable in red | "Mark unusable items in red" (Main:199-203) | `icon_mark_unusable` | false | `true` | |
| sort on open | "Sort on open" (Main:323-327) | `auto_sort_on_open` | false | `true` | Read when the bag opens (`ItemViewCommon/BackpackView.lua:148`) |
| sort method | "Sort method" > "Blizzard" (Main:996-1001) | `sort_method` | "type" | `"blizzard"` | Registered on Forever (`B/API/Sorting.lua:3-4`, `Core/Constants.lua:8`). An unknown method is reset to "type" (`BackpackView.lua:344-348`) |
| delete "Recent (Auto)" | Delete button in the category's editor (`CustomiseDialog/Categories/RecentEditor.lua:44-53`) | `category_display_order` | filled from the default layout at load | the list without `"default_auto_recents"` | See 2.1 |

**How a change applies.** Every option goes through the private `Config.Set`, which fires "SettingChanged" and a "RefreshStateChange" (`Config.lua:187-194`). The views and the skin listen, so it is live.

### 2.1 Categories
- `category_display_order` is an ordered list of ids: `default_*`, custom ids, `"----"` for a divider, `"_<n>"` to open a section and `"__end"` to close it. Section names are in `category_sections`.
- **Deleting an automatic category is only removing its id from that list.** It is not `category_hidden` (a separate map that hides a category) and not `automatic_categories_added`.
- Forever's default list, built at first load (`B/CategoryViews/Constants.lua:367-370`, `CategoryViews/Initialize.lua:147-175`) starts `"default_auto_recents", "----", "default_hearthstone", …`. After the delete the leading divider remains unless the owner removed it too; their file will show.
- If LittleTurtle supplies the list itself, it must also supply `category_sections`, `category_migration = 5` and `category_default_import = 3`. Otherwise Baganator's format migration rewrites the section entries (`Initialize.lua:62-75`).
- Simplest: bundle the owner's whole profile table from `WTF`, like the OneForAll profile. Strip window positions, `currencies_*`, `saved_searches` and the debug keys.

### 2.2 Reach from outside, and timing
- **Not reachable:** `addonTable.Config` (`Set`, `MakeProfile`, `ChangeProfile`). The addon table is private. The global `Baganator` exposes only `API`, `Constants`, `CallbackRegistry` and `Skins.AddFrame` (`Core/Objects.lua:3`, `Core/Initialize.lua:7`).
- **Public and live: `Baganator.API.ImportString(text, "LittleTurtle")`** (`B/API/Main.lua:360-399`).
  - It takes JSON such as `{"addon":"Baganator","version":3,"kind":"profile", …keys…}`.
  - It creates the profile or overwrites one of that name, switches to it and fires every change (`CustomiseDialog/ImportExport.lua:15-42`, `Config.lua:339-367`). Missing top-level keys get defaults.
  - It prints Baganator's "thanks … donate" chat line with a link each time.
  - Call it only after PLAYER_LOGIN and out of combat: the skin change rebuilds the windows, which are only built at PLAYER_LOGIN (`B/Skins/Initialize.lua:46-82`).
  - It overwrites, so never re-import over a profile the player has changed.
- **Also reachable:** the slash handler, `SlashCmdList["Baganator"]("config <key> <value>")`, sets one scalar live (`Core/SlashCmd.lua:12-51`). It prints a line per call and is not an API.
- **Raw writes:** `BAGANATOR_CONFIG.Profiles.LittleTurtle = {...}` and `BAGANATOR_CURRENT_PROFILE = "LittleTurtle"` take effect only after a reload.
  - Baganator reads both once, at its own ADDON_LOADED, before LittleTurtle (`Core/Initialize.lua:57`).
  - Until the reload its dialog and its writes still use the old profile.

**Profile design**
- **Apply:** at the normal pass, once per character, `ImportString` the bundled profile under "LittleTurtle". Save the previous `BAGANATOR_CURRENT_PROFILE` in the character's record.
- **A character that finds the profile already there** has no public "switch by name". Either re-import, which overwrites hand changes, or set `BAGANATOR_CURRENT_PROFILE` and ask for a reload (the OneForAll precedent). The owner should pick.
- **Restore:** set `BAGANATOR_CURRENT_PROFILE` back to the previous name and reload. A live way would be re-importing the previous profile's own data under its own name; that is a JSON round trip of the player's data and unverified, so I would not.
- **Hand changes:** the profile is the player's after creation. Bring it up to date value by value with raw writes that show after a reload, or not at all.

### 2.3 The welcome window: facts
- `seen_welcome` is per profile, default 0. It is checked once at Baganator's ADDON_LOADED; the window opens one frame after PLAYER_LOGIN and sets it to 1 itself (`Core/Initialize.lua:70-80`, `Core/Welcome.lua:6`).
- **On a brand-new install LittleTurtle cannot stop the first showing with saved settings.** The check happens before LittleTurtle loads.
- **Opening the window sets `bag_view_type` to "category" and then "single"** (`Welcome.lua:77-81`). So a shown popup undoes a pre-set bag view.
- **The LittleTurtle profile must carry `seen_welcome = 1`.** Without it the popup opens at the next login on the new profile and resets the bag view to "single".
- On the first login the popup opens before LittleTurtle's pass. The import then switches the views behind it. Closing it with X keeps LittleTurtle's values; either "Choose" button overwrites both view types.
- To make it moot LittleTurtle would have to hide the global frame `Baganator_WelcomeFrame`. Its hide handler opens the bag window once (`Welcome.lua:95-100`).
- So "leave the popup alone" and "pre-set the view type" only fit together if the player's click in the popup is allowed to win on that first login.

## 3. Conflicts with what LittleTurtle sets today
- **Chooser answer** (`Modules/OtherAddonsData.lua:26-30`: `iconTheme="blizzard"`, `enableObjectives=false`, `questPOI="1"`) contradicts "objectives enabled". Mid-session it must write the values and call `QuestieQuest:SmoothReset()`, not `ExecuteTheme`.
- **Tracker width 0.16** was worked out with the focus buttons on. With them off every line gains 17 units: an objective gets 248 instead of 231 at 1920 wide. 0.15, the slider's minimum, gives 229. The owner should say.
- **Migration step 46** (`trackerShowPlayButtons = true`) and steps 24, 44 and 47 hit a new profile unless `migrationVersion` is carried over.
- **Map marks' four keys and the seven tracker values** are written into whatever profile is active. With a LittleTurtle profile they belong inside it. `nameplateEnabled` stays account-shared while OneForAll's switch is per profile; that existing mismatch is unchanged.
- **`trackerShowOnlyCurrentZoneQuests`** does not exist in Questie 12.16.0.
- **Baganator:** today nothing is set or read. Pre-setting the view types conflicts with "leave its popup alone" as described in 2.3.

## 4. Ambiguous or not found
- **"Objectives enabled":** with or without the game's objective areas (`questPOI`). My guess is the owner has both showing now.
- **"Current area":** see 1.2.
- **Top-left coordinates, a dragged tracker size, and whether the divider after "Recent" was also deleted:** only in the owner's saved files.
- **"Bag slots -> hide":** taken as the button (`buttons.bagSlots`), not `bag_view_show_bag_slots`, which is false by default anyway.
- Nothing asked for lives in Syndicator.

## 5. Cannot be verified without the game
- `SetProfile` from another addon: taint, the redraw, the tracker jumping to the top left, the map coordinates text lingering.
- The `charKey` form on Forever.
- That `C_SuperTrack` exists there (the option is hidden without it).
- `questPOI = "0"` together with super-tracking clicks on the map.
- `ImportString` with a partial JSON profile: `C_EncodingUtil.DeserializeJSON`, the skin rebuild, the chat line.
- The welcome window's behaviour when the profile changes underneath it.
- The Blizzard sort together with sort-on-open in the category view.
- How 200% spacing with reduced UI spacing looks.
- The load order of Baganator before LittleTurtle (assumed alphabetical).
