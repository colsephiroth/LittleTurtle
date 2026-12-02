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
  - **The Other addons feature also writes five values of its tracker** since 2026-12-01: four
    text sizes and `trackerShowPlayButtons` ("The tracker" below).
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

- Its own sliders allow 8 to 26 for the sizes and 2 to 15 for the padding
  (`Modules/Options/NativeOptions/NativeOptionsTracker.lua`).
- Left alone: `trackerFontSizeZone` (12), the four `trackerFont*` names, `trackerFontOutline`,
  the colours, the backdrop, `trackerEnabled`, `TrackerWidth` and `TrackerHeight` (the manual
  size), `trackerShowQuestFocusButtons`.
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
