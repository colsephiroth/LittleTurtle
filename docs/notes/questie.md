# Questie and QuestieDB

- What is here: the two addons, which of Questie's settings LittleTurtle writes, the owner's
  decision to leave the rest on its defaults, facts for a later bundled configuration, the
  townsfolk pins, the quest marks on nameplates (Questie's and OneForAll's), and the tracker.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Read at Questie 12.16.0 and QuestieDB 1.1.7. Not seen in game.
- Its chooser and QuestieTrace's consent as the Other addons feature answers them:
  `first-run-windows.md`.
- What Map marks sets in it: `map-marks.md`.
- The later bundled configuration is open item 7 in `open-items.md`.

## The addons

- **Questie** (CurseForge project 334372, slug `questie`) and **QuestieDB** (project 1696795, slug
  `questiedb`; data only, global `LibQuestieDB`; Questie's `.toc` lists it as optional, but Questie
  stops with a message without it).
  - Both have only release files for 1.60.x; read at Questie 12.16.0 and QuestieDB 1.1.7 on
    2026-11-30.
  - Added 2026-11-30 as CurseForge dependencies; since Map marks they are also `OptionalDeps` in the
    `.toc`.
  - GPLv3 by intent: depend on them, never copy their code or icons.
  - **Map marks writes five of Questie's settings**: the townsfolk pins for flight masters,
    innkeepers and mailboxes, switched off, and since 2026-12-01 `nameplateEnabled` (its quest icons
    on nameplates), switched off while OneForAll draws its own, and `lowLevelStyle = 2` (see
    `map-marks.md`). It also hooks its draw order, which writes nothing.
  - **The Other addons feature writes the answer to its first question** (see `other-addons.md`),
    and QuestieTrace's consent.
  - **The Other addons feature also writes seven values of its tracker** since 2026-12-01: four
    text sizes, `trackerWidthRatio`, `trackerHeightRatio` and `trackerShowPlayButtons` ("The
    tracker" below).
  - Nothing else of Questie's is written.
  - Owner's decision (2026-11-30) for everything else: Questie and Baganator stay on their own
    defaults for now; the owner will configure them by hand in game and have the settings copied out
    of `WTF\...\SavedVariables` later, to be bundled the way the OneForAll profile is.
  - Facts for that later step, from reading the source, not seen in game:
  - Settings: AceDB in `QuestieConfig`. `Questie.db.profile.*` is one "Default" profile shared by
    every character, `Questie.db.char.*` is per character, `Questie.db.global.*` is account-wide.
    Before Questie's own ADDON_LOADED, `Questie.db` is a placeholder.
  - Tracker: on Forever, Questie hides the game's whole `ObjectiveTrackerFrame` and shows its own
    (`trackerEnabled`, default true). False gives the stock tracker back and keeps map icons,
    tooltips and nameplate icons. Written after login it needs a reload; written during our
    ADDON_LOADED (with Questie in `OptionalDeps`) it does not.
  - First-login popups: a "Welcome to Questie" chooser for how objectives show
    (`Questie.db.global.tutorialObjectiveTypeChosen`; "Blizzard" keeps the CVar `questPOI` at 1 and
    turns Questie's objective icons off, the other answers set it to 0; it writes the icon theme and
    objective settings only, not `townsfolkConfig`), and a consent prompt from QuestieTrace, a
    data-collection addon that ships inside the Questie zip
    (`QuestieTrace.settings.dataCollectionConsent`).
    - Both are answered by the Other addons feature since 2026-12-01.
  - Overlap with OneForAll: OneForAll hides its world-map quest icons and its NPC-tooltip quests
    while Questie is loaded.
    - Nameplate quest marks were the one overlap nobody handled (`qol.questMarks` is on in our
      bundled OneForAll profile and Questie's `nameplateEnabled` is on by default, so both showed);
      since 2026-12-01 Map marks switches Questie's off.
    - Flight masters on the world map are handled by Map marks.

## Townsfolk pins

- Questie: `Questie.db.profile.townsfolkConfig` is in the one profile every character shares;
  `Questie.db` is a real AceDB only after Questie's own ADDON_LOADED (before that a placeholder
  without `townsfolkConfig`, which the feature treats as "not loaded").
  - The three keys are on by default; its other townsfolk keys are off and nothing turns them on by
    itself; `["Meeting Stones"]` is on by default but draws nothing on Forever.
  - There is no public setter.
  - Questie redraws its townsfolk pins with `QuestieMenu:OnLogin(true)` (reachable as
    `QuestieLoader:ImportModule("QuestieMenu")`), which it calls itself near the end of its
    start-up; `Questie.started` becomes true after that, and is nil before.

## Quest marks on nameplates

- Quest marks on nameplates (read at Questie 12.16.0 and OneForAll 6.5.0 on 2026-12-01).
  - Questie (`Modules/QuestieNameplate.lua`): `Questie.db.profile.nameplateEnabled`, on by default,
    in the one shared profile, is read in `QuestieNameplate:NameplateCreated` each time a nameplate
    appears.
  - Its own checkbox (`NativeOptionsNameplate.lua`) writes the value and, when unticked, calls
    `QuestieNameplate:HideCurrentFrames()`, which takes down every icon that is up; ticking it calls
    nothing, and the icons return as nameplates appear.
  - The module is reached with `QuestieLoader:ImportModule("QuestieNameplate")`, which hands back an
    empty table for a module that does not exist.
  - `nameplateTargetFrameEnabled` (an icon on the target frame) is a separate setting.
  - OneForAll (`QuestMarks.lua`): `qol.questMarks`, "Quest marks on nameplates", off in its own
    defaults and on in the bundled profile; `OneForAll.QoL.Get("questMarks")` reads the live
    settings at once, but it only starts drawing at `PLAYER_LOGIN` or through `QoL.Set`.
  - Neither draws inside instances on Forever.

## Named profile

Other addons' setup creates the LittleTurtle profile once and switches each character after Questie
has started. It copies Questie's migration version and leaves the prior profile in the list.
Map marks owns townsfolk pins, low-level quests and nameplate marks. If an earlier beta wrote
those or tracker settings into the old profile, still-managed values go back to their backups.
The named profile uses both Blizzard and Questie objectives, limits the tracker to the current
zone where available, and keeps the tracker's usual position on the right. The width is 15%;
at 1920 pixels that is 288, with the disabled focus buttons returning 17 units to each line.
The exported profile's screen positions and character data are excluded. Check the first switch,
the live coordinates text, and a relog against the game client.

## Low-level quests

- Read at 12.17.0 on 2026-12-01. Not seen in game.
  - `Questie.db.profile.lowLevelStyle`: 1 `LOWLEVEL_NONE` (the default: "Show only quests
    granting experience"), 2 `LOWLEVEL_ALL` (all of them, with a grey "!"), 3 `LOWLEVEL_OFFSET`
    (with `manualLevelOffset`), 4 `LOWLEVEL_RANGE` (an absolute range).
  - Read in `Modules/Quest/AvailableQuests/IsLevelRequirementFulfilled.lua`, whose answers are
    kept in a cache per quest.
  - Its options (`NativeOptionsGeneral.lua`) and its "Trivial Quest" menu entry
    (`QuestieMenu.lua`) write the value and then call
    `AvailableQuests.ResetLevelRequirementCache()` and `AvailableQuests.CalculateAndDrawAll()`,
    both with a dot and no arguments. The second queues itself behind a pass that is running.
  - Resetting the profile puts it back to 1.
  - The game's side is the tracking kind `Enum.MinimapTrackingFilter.TrivialQuests`, off by
    default, the same switch as the world map filter's trivial quests (`map-marks.md`).

## Draw order on the world map

- Read at 12.17.0 on 2026-12-01 for "quest icons on top" (`map-marks.md`). Not seen in game.
  - `QuestieMap.utils.SetDrawOrder(frame)` (`Modules/Map/QuestieMapUtils.lua`) sets a fixed
    frame level: 2016, plus a per-icon-type order, plus a step that keeps manual icons
    (townsfolk) under quest icons; turn-ins (`frame.data.Type == "complete"`) in front of all.
    It ends with `SetFixedFrameLevel(false)`, `SetFrameLevel`, `SetFixedFrameLevel(true)`.
  - It is called through the table (`QuestieMap.utils.SetDrawOrder(frame)`) from the draw queue
    in `Modules/Map/QuestieMap.lua`, for map icons and minimap icons alike, so a
    `hooksecurefunc` on the table is seen by every call.
  - A map icon has `miniMapIcon = false`, its minimap twin `true`; a frame back in the pool has
    `nil`. Townsfolk pins have `isManualIcon = true`.
  - Icon frames are named `QuestieFrame<n>`, numbered from 1 without gaps
    (`Modules/FramePool/QuestieFramePool.lua`).
  - `Questie.started` is set true at the end of its third start stage
    (`Modules/QuestieInit.lua`), and false again if its start fails.

## The tracker

- Read at Questie 12.16.0 and 12.17.0 on 2026-12-01. Nothing was run in game. The first pass is
  the research note of that day; every key and default below was checked in the source again.
- The owner, testing in game (2026-12-01): "font size/style wise can we make the sizing more like
  the default tracker?", "i want questies tracker" (it stays on), and of the play button before
  each quest: "yeah i want that spoken button on the quests gone".
- The game's tracker on Forever, from the research note: Friz Quadrata, header 14, quest titles
  and objectives 12, shadow 1,-1, no outline, 4 px between lines, 10 px between quests.
- Questie's tracker already uses the same typeface (`trackerFont*` = "Friz Quadrata TT") and no
  outline (`trackerFontOutline = ""`). Only the sizes differ.
- What LittleTurtle sets, all in `Questie.db.profile` (the one profile every character shares).
  Defaults from `Modules/Options/QuestieOptionsDefaults.lua`:

| Key | Questie's default | LittleTurtle | What it is |
| --- | --- | --- | --- |
| `trackerFontSizeQuest` | 10 | 12 | quest titles; the buttons before a title are this plus 3 |
| `trackerFontSizeObjective` | 10 | 12 | objective lines |
| `trackerFontSizeHeader` | 12 | 14 | the header line and its icon |
| `trackerQuestPadding` | 4 | 8 | room between quests; a title line's height is the text plus this plus 2 |
| `trackerShowPlayButtons` | true | false | the play-button slot before each quest title |
| `trackerWidthRatio` | 0.20 | 0.16 | how wide the tracker may get, as a share of the screen width ("The tracker's width" below) |
| `trackerHeightRatio` | 0.50 | 0.60 (0.66 in v3-beta4) | how tall the tracker may get, as a share of the screen height ("The tracker's height" below) |

- Its own sliders allow 8 to 26 for the sizes and 2 to 15 for the padding
  (`Modules/Options/NativeOptions/NativeOptionsTracker.lua`).
- Left alone: `trackerFontSizeZone` (12), the four `trackerFont*` names, `trackerFontOutline`,
  the colours, the backdrop, `trackerEnabled`, `TrackerWidth` and `TrackerHeight` (the manual
  size, never written), `TrackerLocation` (its place), `trackerShowQuestFocusButtons`.
- The play buttons:
  - `Modules/Tracker/QuestieTracker.lua`, in `QuestieTracker.Initialize`: the layout keeps a
    slot for the button while `trackerShowPlayButtons` is on and VoiceOver or Spoken is loaded.
    `TrackerLayout.GetMargins` asks that each time it lays out.
  - `LinePool/SpokenPlayButton.lua` and `VoiceOverPlayButton.lua` show a button only while the
    setting is on.
  - Its checkbox "Show Play Buttons" (options > Tracker) is only there with one of the two
    addons loaded. It writes the value and calls `QuestieTracker:Update()`.
  - `Modules/Migration.lua`, step 46, writes `trackerShowPlayButtons = true`. Migrations run
    once per profile, in Questie's own ADDON_LOADED (`QuestieInit.OnAddonLoaded`), which is
    before LittleTurtle's. So it does not undo LittleTurtle's value, on a new install either.
    A profile that is reset in Questie runs them again.
- When the values are read:
  - Only while the tracker is drawn. Nothing reads them at load.
  - First draw: `QuestieTracker.Initialize()`, in stage 3 of the start-up coroutine
    (`Modules/QuestieInit.lua`). The coroutine is started from Questie's PLAYER_LOGIN handler
    (`QuestieInit:Init`, through `ThreadLib.Thread`) and runs over many frames.
    `Questie.started` becomes true at its end, after the tracker.
  - So a value written at PLAYER_LOGIN is there for the first draw.
- The redraw: `QuestieLoader:ImportModule("QuestieTracker"):Update()`.
  - It is what the three font-size sliders and the play-button checkbox call after writing.
  - It returns at once while `QuestieTracker.started` is not set or in combat
    (`InCombatLockdown()`), and it throttles itself to one draw per 0.1 seconds.
  - It is an internal function. LittleTurtle checks that it is a function and calls it in an
    error trap, only when `Questie.started == true` and out of combat.
- Where the source differs from the research note:
  - The padding slider does not just call `Update()`. It only redraws while the mouse button
    is down, and in manual size mode it resets `TrackerWidth` and `TrackerHeight` to 0
    instead. LittleTurtle writes the padding and calls `Update()`; it leaves the manual size
    alone. On a tracker the player has sized by hand, the new padding may not fit that size
    until they resize it. Not seen in game.
  - The migration step above was not in the note.
  - The sliders' tooltips say the objective size "will auto adjust to less than or equal to"
    the title size. No code that does so was found. LittleTurtle sets both to 12. Where the
    player had chosen one of the two, the other is still set, so they can end up apart.
- What can't be matched with settings (from the research note, not re-read): the grey of the
  objectives, the dash, 1 px against 4 px between lines, the zone lines, the header text
  "Questie Tracker: n/25", the title colours and tags.
- Not verified in game: how 12 and 14 look, the shadow after Questie's `SetFont`, `Update()`
  called from another addon (taint), and the manual-size case above.

## The tracker's width

- Read at Questie 12.16.0 and 12.17.0 on 2026-12-01 (the files below are the same in both, but
  for line numbers in `QuestieTracker.lua`). The game's side was read in the Forever UI source
  (`Blizzard_ObjectiveTracker`, `Blizzard_POIButton`). Nothing was run in game.
- The owner, after trying the sizes in game (2026-12-01): "that looks so much better thanks, i
  feel like it's too wide or the text doesn't wrap soon enough or something in comparison to the
  normal tracker".
- Their two screenshots (1920 x 1080, same character and spot):
  - The game's tracker: an objective wraps within about 225 px. Its quest button is about 20 px.
  - Questie's: the same objective ran about 270 px before it wrapped. From its buttons to the
    end of the text was about 325 px.
  - So one UI unit was one pixel there: the UI was 1920 wide. The sums below agree with both
    pictures at that scale, and with no other.

### How Questie computes it

- The most the tracker may be wide: `GetScreenWidth() * trackerWidthRatio`
  (`TrackerLayout.UpdateLineWidth` and `QuestieTracker:UpdateWidth`).
  - `GetScreenWidth()` is in UI units, the same units as `UIParent:GetWidth()`. It is not
    physical pixels. The tracker's frame is a child of `UIParent` with no scale of its own.
  - So the ratio is a share of the UI's width. In pixels it is the same share of the screen at
    any UI scale. In UI units it grows as the UI scale shrinks.
  - Default 0.20 (`QuestieOptionsDefaults.lua`; `Migration.lua` step 24 writes 0.20 too, once
    per profile, at Questie's own ADDON_LOADED, before LittleTurtle). The slider "Tracker Width
    Ratio" goes from 15 to 100 percent in steps of 1 and stores percent / 100.
- The tracker sizes itself to its longest line, up to that most:
  - Each line reports its text width plus its left margin (`TrackLineWidth`). The frame becomes
    the widest of those plus 30 (`MARGIN_RIGHT`), and not more than the most.
  - It is never narrower than the header line (its width plus the header font size plus 10)
    while the header is shown.
- The margins, from `TrackerLayout.GetMargins()`, with F = `trackerFontSizeQuest`:
  - Focus button and expand (+/-) button: F + 3 each. Quest item button: F + 12. Play button:
    F + 5. Gap between slots: 2.
  - Focus slot: F + 5 while `trackerShowQuestFocusButtons` is on (default). Play slot: F + 7
    while play buttons are on and Spoken or VoiceOver is loaded (LittleTurtle: off, so 0).
  - Item column: F + 12 while any tracked quest shows an item button, else F + 3.
  - Title's left margin = focus slot + play slot + item column + 2.
  - Objective's left margin = the title's + F. A quest with two item buttons adds F + 12.
  - Right margin: 30, always.
- So with F = 12, focus buttons on, play buttons off, no quest item shown:
  - Title margin 17 + 0 + 15 + 2 = 34. Objective margin 34 + 12 = 46.
  - A title's text gets the tracker's width minus 64. An objective's gets it minus 76.
  - With a quest item shown: 43 and 55, so minus 73 and minus 85.
  - With Questie's own F = 10 it was 30 and 40: minus 60 and minus 70.
- The manual size (`TrackerWidth`, `TrackerHeight`, set by dragging the sizer, 0 for auto):
  - With `TrackerWidth` above 0 the frame is that wide, whatever the ratio (but not narrower
    than the header or the first line). Lines then wrap at that width minus the same margins.
  - Its options say the ratio "only applies while in Sizer Mode: Auto".
  - Resetting the tracker sets both to 0. LittleTurtle never writes either.
- The height is `GetScreenHeight() * trackerHeightRatio` at most, or `TrackerHeight`. See "The
  tracker's height" below.

### The game's tracker

- `ObjectiveTrackerContainerTemplate` and the module header: 260 wide.
- A quest block starts 20 from the left (`blockOffsetX`) and runs to the right edge: 240.
- The title is the block's width: 240 (less a quest item button, 26 plus 2, when there is one).
- An objective line is 240 too. Its text starts after the dash ("- " in the 12 font, about 10),
  so the text has about 230. The screenshot's "about 225 px" fits that.
- The quest's round button: `POIButtonTemplate`, 20 x 20, its right edge 7 left of the title.

### The value: 0.16

- Wanted: 230 for an objective. So a tracker of 230 + 76 = 306.
- On a UI 1920 wide (16:9, one unit per pixel at 1080p): 306 / 1920 = 0.159. The slider's
  nearest step is 0.16.
- What 0.16 gives, for a UI 1080 units high (objective = 0.16 x width - 76):

| Screen | UI width | Tracker at most | Objective text | Title text | Against the game's 230 |
| --- | --- | --- | --- | --- | --- |
| 16:9 | 1920 | 307 | 231 | 243 | the same |
| 16:10 | 1728 | 276 | 200 | 212 | 13% narrower |
| 21:9 (2560 x 1080) | 2560 | 410 | 334 | 346 | 45% wider |
| 16:9, Questie's 0.20 | 1920 | 384 | 308 | 320 | 34% wider (what the owner saw) |
| 16:9, the slider's least, 0.15 | 1920 | 288 | 212 | 224 | 8% narrower |

- With a quest item button on screen every line loses 9 more: 222 on 16:9.
- 16:10 would be right at 0.18. A screen 1920 x 1200 at one unit per pixel is 1920 wide and
  gets the 16:9 numbers.
- 21:9 would need 0.12. That is under the slider's least (0.15), so it is not written. At
  0.15 it would have 308 there, what 16:9 had at Questie's default.
- The UI scale moves it the same way. A 16:9 UI is 1365 / scale wide (768 / scale high):
  - Scale 0.71 (the owner's): 1920 wide, 231.
  - Scale 0.64 (what the game is believed to use at 1440p and above without a UI scale): 2133
    wide, 265, 15% wider. Questie's 0.20 gives 351 there.
  - Scale 0.8: 1707 wide, 197. Scale 1: 1365 wide, 142, which is narrow. Questie's 0.20 gives
    197 at scale 1.
- A fixed ratio can't be right on every screen. What would be: LittleTurtle working the ratio
  out at login as 306 / `GetScreenWidth()`, held between 0.15 and 1. Not built. It would make
  the value depend on the screen, in a profile the whole account shares. The owner's call.
- The redraw: `QuestieTracker:Update()`, as for the sizes. The slider itself calls
  `QuestieTracker:UpdateFormatting()`; a full `Update()` ends in the same formatting.
- Not verified in game: all of it. Check that an objective wraps where the game's does, on the
  owner's screen, and how it looks with a quest item button and with the header as the widest
  line.

### The focus and expand buttons

- The owner (2026-12-01): "if we can make the focus buttons similar in size we should do that
  too".
- Questie: the round focus button is `trackerFontSizeQuest + 3` square
  (`LinePool/QuestFocusButton.lua`, `_GetButtonSize`). The +/- button is the same
  (`LinePool/ExpandQuestButton.lua`). So 15 at LittleTurtle's 12, and 13 at Questie's 10. The
  art has a clear edge, so they look smaller still.
- The game: 20 x 20 (`POIButtonTemplate`). Its quest item button is 26; Questie's is F + 12 = 24.
- No Questie setting changes the buttons alone. Every size comes from `trackerFontSizeQuest`.
  The other settings only show, hide or fade them (`trackerShowQuestFocusButtons`,
  `trackerFadeQuestFocusButtons`, `trackerFadeMinMaxButtons`).
- 20 would need a title size of 17, which is the text the owner just had matched to 12.
- Not done, and not to be done from LittleTurtle: sizing Questie's frames from outside. Questie
  sets the size again at every draw, the slots in `GetMargins` would not follow, so the buttons
  would overlap the titles, and it is the kind of reskin the rules leave out.
- What would do it: a setting in Questie for the button size (or the slot), which its author
  would have to add.

## The tracker's height

- Read at Questie 12.16.0 and 12.17.0 on 2026-12-01 (`QuestieTracker:UpdateHeight`, the slider
  and the frames are the same in both). The game's side was read in the Forever UI source
  (`Blizzard_ObjectiveTracker`, `Blizzard_EditMode`, `Blizzard_ManagedFrameSystem`,
  `Blizzard_UIParentPanelManager`). Nothing was run in game.
- The owner, after trying the width in game (2026-12-01): "width looks good! lets make the
  height similar too".
- Their screenshots (1920 x 1080, the UI 1920 wide and 1080 high):
  - The game's tracker: 12 quests. It starts at about 290 px from the top, under the minimap,
    and ends around 915 px.
  - Questie's, at its default height: 11 quests, ending around 810 px.

### How Questie computes it

- The most the tracker may be tall: `GetScreenHeight() * trackerHeightRatio`
  (`QuestieTracker:UpdateHeight`).
  - `GetScreenHeight()` is in UI units, like `GetScreenWidth()`. 1080 on the owner's screen.
  - Default 0.50 (`QuestieOptionsDefaults.lua`). No migration step writes it.
  - The slider "Tracker Height Ratio" goes from 20 to 100 percent in steps of 1 and stores
    percent / 100. Its tooltip: it "only applies while in Sizer Mode: Auto".
- The tracker sizes itself to its content, up to that most:
  - Content: the heights of all its lines added up, plus 3.
  - The frame: the content plus the header's height plus 20. Without the header: plus 20.
  - When that is more than the most, the frame is set to the most.
- The parts, top to bottom, with the header on (default):
  - 10 of margin. The header, `trackerFontSizeHeader + 5` high: 19 at LittleTurtle's 14.
  - The quests, in a frame that is the tracker's height minus the header minus 20.
  - So the quests get the tracker's height minus 39. They end 10 above its bottom edge.
- More quests than fit:
  - The quests sit in a scroll frame (`ScrollFrameTemplate`) whose scroll bar is hidden
    (`TrackerQuestFrame.lua`).
  - What is below the frame's bottom edge is cut off. The cut can be in the middle of a quest.
  - The mouse wheel over the tracker scrolls it. That comes from the game's scroll template
    (`ScrollUtil.InitScrollFrameWithScrollBar`, 30 a step). Questie has no wheel code of its own.
  - No quest is hidden or untracked, and nothing marks that there is more. Not seen in game.
- The manual size: with `TrackerHeight` above 0 that is the most, whatever the ratio. Dragging
  the sizer sets it. Resetting the tracker sets it to 0. LittleTurtle never writes it.
- Where its top sits:
  - A tracker that was never moved has no `TrackerLocation`. Questie then gives its frame the
    game's tracker's own anchor (`QuestieCompat.GetWatchFramePoint`, which on Forever returns
    `ObjectiveTrackerFrame:GetPoint()`). So it starts where the game's tracker would.
  - It grows down from there (`trackerSetpoint = "TOPLEFT"`). It is clamped to the screen.
  - A tracker the player moved is at `TrackerLocation`. LittleTurtle does not write that.
  - The screenshot agrees: 810 - 540 = 270, and the game's tracker starts at 275 (below).

### The game's tracker

- LittleTurtle's bundled layout (`Modules/LayoutData.lua`), the Objective Tracker's entry:
  `12 -1 1 2 2 UIParent -110.0 -275.0 -1 #K$#%#`.
  - System 12, no index. The third field, 1: in its default position.
  - Its anchor: TOPRIGHT to UIParent's TOPRIGHT, -110, -275.
  - Settings: Height raw 40, Opacity 0, Text Size raw 0.
  - It is the game's own preset entry, unchanged (`EDIT_MODE_MODERN_SYSTEM_MAP` in
    `Mainline/EditModePresetLayouts.lua`).
- The Edit Mode "Height" setting (`EditModeSettingDisplayInfo.lua`):
  - A slider from 400 to 1000 in steps of 10. The raw value counts steps from the least:
    units = raw x 10 + 400 (`ConvertValueDefault`). So raw 40 is 800 units.
  - Text Size is 12 to 20 in steps of 1: raw 0 is 12.
- **The Height setting is not used in the bundled layout.** Earlier research read "height 40"
  as the tracker's height. It is not:
  - The setting only shows, and only counts, while the tracker is out of its default position
    (`EditModeObjectiveTrackerSystemMixin:ShouldShowSetting`,
    `ObjectiveTrackerContainerMixin:UpdateHeight`). Then the tracker is 800 high, or more when
    a module that must fit needs more.
  - In its default position the tracker is a child of the right-hand container
    (`RightManagedFrameContainer`) and takes its height from that.
- The default position, in units, with H the UI's height:
  - The container hangs from UIParent's TOPRIGHT at y -260 (`RIGHT_CONTAINER_OFFSET_Y`). Its x
    is 5 left of the right-hand action bars.
  - Its height: H - `MinimapCluster:GetHeight()` - 100
    (`FramePositionDelegate:ManageRightFrameContainer`).
  - The tracker sits 15 below the container's top (`topPadding`): 275 from the top of the
    screen, which is the preset's -275.
  - The tracker's height: the container's height minus those 15 (`UpdateHeight`).
  - `MinimapCluster` is 256 high in its XML (the minimap's part is 226, 30 from the top). The
    game sizes it from its parts, so 256 is read, not measured.
  - So the tracker is H - 371 high and ends 96 above the bottom of the screen.
  - At H = 1080: the container is 724, the tracker 709, from 275 to 984.
  - Other frames in the same container (boss frames, the durability figure, the vehicle seat,
    the widgets under the minimap) sit above the tracker while they show, and take from it.
- Inside it:
  - The modules start 38 below its top (`BASE_TOP_PADDING`; that is the header). They have the
    height minus 38: 671 at H = 1080, from 313 to 984.
  - The quest module's own header takes 25 of that.
- More quests than fit (`ObjectiveTrackerModuleMixin:AddBlock`, `CanFitBlock`):
  - A quest's block is added only when all of it fits in what is left.
  - The first block that does not fit is left out, and so is every quest after it.
  - A module below a cut-off module gets no room and is not shown.
  - Nothing scrolls.

### The value: 0.60 (2026-12-01; 0.66 in v3-beta4)

- The first value was 0.66, to match the game's tracker (the sums under "The first value" below).
- The owner tried it in the beta with a full quest log (2026-12-01, 1920 x 1080, the UI 1080
  high): "better but should still have a gap between the tracker and the stuff at the bottom".
  - In the screenshot the tracker's last line is cut off at about 985 px, directly above the
    bag bar and the micro buttons, whose top edge is at about 1015 px.
  - That agrees with the sum: 0.66 gives a frame from 275 to 988.
- 0.60 x 1080 = 648. With the same top, 275:

| | Questie at 0.60 | Questie at 0.66 | The game's tracker |
| --- | --- | --- | --- |
| The frame | 648, from 275 to 923 | 713, from 275 to 988 | 709, from 275 to 984 |
| The room for quests | 609, from 304 to 913 | 674, from 304 to 978 | 671, from 313 to 984 |
| Above the bag bar (1015) | about 92 | about 27 | about 31 |

- Why 0.60 and not a step beside it: 0.59 gives 637 (ends at 912) and 0.61 gives 659 (ends at
  934). All three clear the bars. Nothing in the sources prefers one, so the round one was
  taken. The slider stores percent / 100, so 0.60 is one of its steps.
- At about 45 a quest, 609 holds 13 quests where 674 held 14. More than fit scroll with the
  mouse wheel, as before.
- It is now shorter than the game's own tracker would be (648 against 709). That is the owner's
  choice: the game's tracker ends 31 above the bag bar too.
- Other screens, Questie's 0.60 x H against the game's H - 371:

| UI height | UI scale | Game's tracker | Questie at 0.60 |
| --- | --- | --- | --- |
| 1080 | 0.71 | 709 | 648 |
| 1200 | 0.64 | 829 | 720 |
| 960 | 0.8 | 589 | 576 |
| 768 | 1 | 397 | 461 |

- At UI scale 1 it can still be taller than the room under the minimap (275 + 461 is 736 of
  768): it ends 32 above the bottom of the screen there, on top of the bars. A ratio worked
  out per screen would fix that. Not built; the owner's call, as before.
- **An existing install** (the first time a managed value got another target; the earlier ones
  were only ever added):
  - Nothing was built for it. `Judge` in `Modules/OtherAddons.lua` gives "set" for a thing that
    still holds what the ledger says LittleTurtle wrote (`qtk.trackerHeightRatio` = 0.66) when
    the data file names another value.
  - So a v3-beta4 install moves to 0.60 at its next PLAYER_LOGIN, before Questie draws, with
    no command. The ledger then holds 0.60. The backup stays 0.50 (first write wins), so the
    switch still goes back to Questie's own.
  - The pass says "brought up to date: Other addons' setup." once (the data file's signature
    changed).
  - A height the player changed by hand (anything but 0.66) is left and becomes theirs. One
    they had set to 0.60 themselves counts as LittleTurtle's again.
  - A v3-beta3 or older record, and a new install, get 0.60 directly.
  - v1 and v2 have no record of this feature: it is applied for the first time.
  - Tested with the data of v3-beta4 as `newVersion` (`beta4` in the ADDONS block).

### The first value: 0.66 (v3-beta4, replaced)

- Wanted: the game's 709 on a UI 1080 high. 709 / 1080 = 0.656. The slider's nearest step is
  0.66.
- 0.66 x 1080 = 713. With the same top, 275:

| | Game's tracker | Questie at 0.66 | Questie at 0.50 |
| --- | --- | --- | --- |
| The frame | 709, from 275 to 984 | 713, from 275 to 988 | 540, from 275 to 815 |
| The room for quests | 671, from 313 to 984 | 674, from 304 to 978 | 501, from 304 to 805 |

- 0.65 would give 702, and 663 for quests. 0.66 is the closer step.
- Against the screenshots:
  - Questie at 0.50 must end at 815. It was seen ending around 810.
  - The game's tracker showed quests down to 915, so it is at least 640 high. 0.50 gives 540,
    which is why Questie's looked short. 0.66 reaches 988.
  - The screenshots do not show the game's bottom edge: 915 is where the twelfth quest ended,
    under the 984 from the source. They can't confirm 709. They do not speak against it.
  - Questie showed 11 quests in 501, about 45 each. In 674 that is about 14. The same 12
    quests would end near 850, with no scrolling.
  - Questie's lines are closer together than the game's (about 48 a quest there), so the same
    height holds a quest or two more.
- Other screens, at 0.66. The shape of the screen does not matter: both heights depend on H
  only, and H is 768 / UI scale. The game's is H - 371, Questie's is 0.66 x H:

| UI height | UI scale | Game's tracker | Questie at 0.66 | Against the game's | The ratio that would match |
| --- | --- | --- | --- | --- | --- |
| 1080 | 0.71 | 709 | 713 | the same | 0.66 |
| 1200 | 0.64 | 829 | 792 | 4% shorter | 0.69 |
| 960 | 0.8 | 589 | 634 | 8% taller | 0.61 |
| 768 | 1 | 397 | 507 | 28% taller | 0.52 |
| 1080, Questie's 0.50 | 0.71 | 709 | 540 | 24% shorter (what the owner saw) | |

- 16:10 and 21:9 at H = 1080 get the first row. A screen 1920 x 1200 at one unit per pixel
  gets the second.
- At UI scale 1 the tracker may be taller than the room under the minimap: 275 + 507 is 782,
  on a screen 768 high. The frame is clamped to the screen, so it would move up. That only
  happens with enough quests to fill it; Questie's own 0.50 ends at 659 there.
- As for the width, a fixed ratio can't be right at every scale. What would be: LittleTurtle
  working it out at login as 1 - 371 / `GetScreenHeight()`, held between 0.20 and 1. Not
  built, for the same reason: one profile for the whole account. The owner's call.
- It is only the most. A tracker with few quests is as short as before.
- A tracker the player sized by hand keeps `TrackerHeight`. The ratio is not used for it.
- The redraw: `QuestieTracker:Update()`, as for the sizes. The slider itself calls
  `QuestieTracker:UpdateFormatting()`, and while it is dragged it shows the backdrop.
  LittleTurtle does not do that.
- Not verified in game: all of it. The list is under "The tracker's height" in
  `unverified.md`.
