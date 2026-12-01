# Questie and QuestieDB

- What is here: the two addons, which of Questie's settings LittleTurtle writes, the owner's
  decision to leave the rest on its defaults, facts for a later bundled configuration, the
  townsfolk pins, and the quest marks on nameplates (Questie's and OneForAll's).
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
