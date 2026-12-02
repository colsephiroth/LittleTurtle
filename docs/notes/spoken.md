# Spoken

- What is here: what "Spoken: English" installs, and what LittleTurtle sets in Spoken.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Its welcome and its invitation in chat, and the download sizes: `first-run-windows.md`.
- Open: whether `SpokenAll` stays in the `.toc` (item 2), and items 12 (e) and (h), in
  `open-items.md`. The Spoken configuration (item 3) is "The settings of 2026-12-02" below.

- **Spoken: English** (CurseForge project 1721569, slug `spoken-english`) is a meta package of a few
  kilobytes: it names Spoken (which carries Spoken Quests, Places, Readables and Bosses) and every
  English voice pack as dependencies, so the real download is those audio packs and is large: about
  3.1 GB for the packs found, not counting the bosses pack (the sizes are in
  `docs/notes/first-run-windows.md`).
- **Spoken** was not configured by LittleTurtle until 2026-12-02, except for two flags the Other
  addons feature sets (its welcome marked as seen, its invitation in chat hidden). The owner's
  list of that day answers the open question (item 3): six settings, below.

## The first run (2026-12-02)

- On a first run (`setup-framework.md`) the two settings that could hold a choice of the
  player's are LittleTurtle's like the rest, saved first and back with the switch: subtitles
  the player had dragged (`global.Layout.Subtitle`), and "Read Quest Lines Once per Account"
  where the player had switched it off. The four switches of the profile have only Spoken's
  default and LittleTurtle's value, so nothing changed for them.
- After the first run, and on an account an earlier version set up: as described below.
  Dragged subtitles are left, also by `/lt addons`. `/lt defaults` moves them back.

## The settings of 2026-12-02

- The owner's list, under "spoken" and "layout" ("better spoken frame placement + lock (no
  overlap with party frame)"). The research, with file and line:
  `research/settings-openmap-spf-spoken.md`. Read at Spoken 3.13.2 (SpokenAll 3.1.0); nothing
  seen in game.
- They are prompts of the Other addons feature (`spoken.questPlayback`, `spoken.places`,
  `spoken.readables`, `spoken.lock`, `spoken.subtitle` in `Modules/OtherAddons.lua`), with the
  values in `spokenPlayback` in `Modules/OtherAddonsData.lua`.

| The owner's item | Where Spoken keeps it | Spoken's own | Set to |
| --- | --- | --- | --- |
| read quest lines once per account | `VoiceOver.Addon.db.global.SkipHeardQuestLines` (Spoken Quests' own settings object): the account's | nothing saved | true |
| show story beside map | `SpokenEnv.Addon.db.profile.Modules.Places.showMapPanel` | true | false |
| include places found before | `...Modules.Places.autoplayExplored` | true | false |
| stop when book closes | `...Modules.Readables.stopOnClose` | false | true |
| lock | `...profile.Frame.LockFrame` | false | true |
| placement | `...db.global.Layout.Subtitle = { top, x }`: the account's | nothing saved: top 336, x 0 | `{ top = 528, x = 0 }` |

- **Scopes.** This file used to say "its settings are per character". The layout, the welcome
  flag and the quests switch are the account's; the rest is in Spoken's profile, which is the
  character's own unless the player chose a shared one. So four of the six are set per
  character, like the invitation, and two once.
- **When.** At PLAYER_LOGIN: Spoken and its modules made their tables when they loaded, and
  its frames are built at its own PLAYER_LOGIN. The module tables are only there while
  Spoken_Places and Spoken_Readables are loaded; each prompt looks.
- **Setters.** Where Spoken has one it is called too, in an error trap:
  `VoiceOver.Addon:SetSkipsHeardQuestLines(on)`, `SpokenPlaces:SetMapPanelShown(shown)`, and
  `SpokenEnv.Subtitle:Place()` after the place was written. A setter that fails leaves the
  setting as it was.
- **`autoplayExplored`.** Spoken Places forces it true once per profile behind the marker
  `autoplayExploredTurnedOn`, when it loads. By PLAYER_LOGIN the marker is set, so false
  sticks.
- **The subtitles.** `top` is the top edge's height above the bottom of the screen, `x` the
  middle's offset from the screen's middle, in UIParent units. Spoken's own place spans about
  y 744 to 908 from the top on a UI 1080 high and covers the party row of LittleTurtle's
  layout. `{ top = 528, x = 0 }` spans about 552 to 716 and ends above the cast bar. The owner
  picked it of two ("the second position"); the other was `{ top = 860, x = 0 }`.
  - Written only while nothing is saved for it, or it is still what LittleTurtle wrote. A place
    the player dragged is theirs, also for `/lt addons`.
- **Not covered.** Spoken's other narrator styles (the small and the large window, and
  DialogueUI's) keep their own places.
- A setting is LittleTurtle's to set while it is on Spoken's default and LittleTurtle has not
  set it before. Quest lines the player switched off in Spoken Quests (false saved, not
  nothing) are left.
