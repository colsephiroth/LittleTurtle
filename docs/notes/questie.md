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
  - **Map marks writes four of Questie's settings**: the townsfolk pins for flight masters,
    innkeepers and mailboxes, switched off, and since 2026-12-01 `nameplateEnabled` (its quest icons
    on nameplates), switched off while OneForAll draws its own (see `map-marks.md`).
  - **The Other addons feature writes the answer to its first question** (see `other-addons.md`),
    and QuestieTrace's consent.
  - **The Other addons feature also writes six values of its tracker** since 2026-12-01: four
    text sizes, `trackerWidthRatio` and `trackerShowPlayButtons` ("The tracker" below).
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

- Its own sliders allow 8 to 26 for the sizes and 2 to 15 for the padding
  (`Modules/Options/NativeOptions/NativeOptionsTracker.lua`).
- Left alone: `trackerFontSizeZone` (12), the four `trackerFont*` names, `trackerFontOutline`,
  the colours, the backdrop, `trackerEnabled`, `TrackerWidth` and `TrackerHeight` (the manual
  size, never written), `trackerHeightRatio` (0.50), `trackerShowQuestFocusButtons`.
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
- The height is `GetScreenHeight() * trackerHeightRatio` (0.50) at most, or `TrackerHeight`.
  Not touched.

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
