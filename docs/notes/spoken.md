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
- Since 2026-12-20 a third flag: Spoken 3.15.0's voice pack notices, hidden like the
  invitation ("Voice pack notices (3.15.0)" below).
- Since 2026-12-28 two more, for the two windows of Spoken 3.17.0 (the next section).

## The greeting question and the slow reload warning (3.17.0, 2026-12-28)

- The owner, asked whether to hide just the question or both: "Hide both".
- Read at Spoken 3.17.1 on GitHub (rusty-key/spoken-wow, tag `spoken/v3.17.1`, commit 4df8e6f),
  against 3.16.0, which has neither. Read only, nothing copied or run. Not seen in game.
- **The greeting question**, "NPC Greetings in Spoken's Voices" (`Spoken/UI/Welcome.lua`,
  `OptionOffer`; offered by `Spoken_Quests/Barks.lua` under the id `barks`).
  - A window with "Use Spoken's Voices" and "Keep the Game's". It comes 4 seconds after
    Spoken Quests or a voice pack has loaded, out of combat, when a pack in the voice language
    has greetings, Gossip is on, they are not on already and
    `SpokenEnv.Addon.db.global.SuggestedOptions.barks` is not true.
  - The mark says only that it was asked. The answer is `Audio.Barks` in Spoken Quests' own
    profile, false by default, and LittleTurtle does not touch it. So **greetings stay the
    game's own**, as with "Keep the Game's". A player who had said yes keeps Spoken's.
  - The way to them: Spoken's options > Gossip > the checkbox of the same name (shown only
    with a pack that has greetings).
  - Only this id is marked. Another option Spoken offers later is asked.
- **The slow reload warning** (`Spoken/SlowReload.lua`). After two reloads in a row of more than
  5 seconds, with 20,000 voice files or more under `AddOns`, once a session, unless
  `db.global.SlowReload.hide`. That is its "Don't Show Again". Spoken has no switch that
  brings it back; switching Other addons' setup off does.
  - The same table holds Spoken's own `leftAt`, `slow` and `told`. They are left.
- LittleTurtle: the prompts `spoken.greeting` and `spoken.slowReload`, things
  `spoken.greetingAsked` and `spoken.hideSlowReload`, the lines of the same names in
  `Modules/OtherAddonsData.lua`. Questions like the welcome, not settings: for the account,
  written at PLAYER_LOGIN, saved first, back with the switch.
- Spoken makes both tables only when it needs them, so what tells an older Spoken is its parts
  `SpokenEnv.OptionOffer` and `SpokenEnv.SlowReload`. Without them the prompt counts as absent:
  nothing is written, and the help page does not name it.
- **Full character names** (also 3.17.0, `Spoken/Core.lua`, `KeepFullName`): a character's
  profile moves from "First - Realm" to "First Surname", its settings copied over once, at
  Spoken's load or at its PLAYER_LOGIN. `db.global` is not part of it, so these two marks and
  the welcome's are not affected. The invitation and the voice pack notices are in the profile.
  What LittleTurtle saved there in earlier sessions is copied with it.

## Voice pack notices (3.15.0, 2026-12-20)

- Read at Spoken 3.15.0 on GitHub (rusty-key/spoken-wow, tag `spoken/v3.15.0`, commit 9536718),
  against 3.14.0. Read only, nothing copied or run. Not seen in game.
- New in 3.15.0: `Spoken/PackUpdates.lua`. At `PLAYER_ENTERING_WORLD` it lists the voice packs
  installed and sends their versions over the addon channel `SpokenPacks1` to the guild, the
  party or the raid. When another player's copy of a pack is newer it prints one chat line,
  "<pack> is out of date. Installed: x. Newest version seen: y." (`VOICE_PACK_UPDATE_FMT`),
  once per pack and session.
- The line is printed unless `SpokenEnv.Addon.db.profile.Contribute.HidePackUpdates`, read
  each time it would print. Default false (`Core.lua`, `Defaults.profile.Contribute`, beside
  `HideFeedback`). Spoken's own checkbox: "Hide Voice Pack Update Notices" on its Contribute
  page (`UI/Options.lua`). Per profile, like the invitation.
- The messages themselves are still sent and answered; only the chat line is hidden. Spoken has
  no setting for the messages.
- LittleTurtle: the Other addons prompt `spoken.packUpdates`, thing `spoken.HidePackUpdates`,
  value `spoken.hidePackUpdates = true` in `Modules/OtherAddonsData.lua`. Built like the
  invitation: written at PLAYER_LOGIN, saved first in the character's record, back with the
  switch, a hand change left, `/lt addons` sets it again.
- A Spoken before 3.15.0 has no such key in its defaults (`HidePackUpdates` reads nil): the
  prompt counts as absent there, writes nothing and is not named on the help page. The Spoken
  that gets it later is in the feature's surroundings, so the next login sets it.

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
| placement | `...db.global.Layout.Subtitle = { top, x }`: the account's | nothing saved: top 336, x 0 | `{ top = 452, x = 0 }` (it was `{ top = 528, x = 0 }` first: "The place" below) |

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
  layout. The first place was `{ top = 528, x = 0 }`, which the owner picked of two ("the
  second position"; the other was `{ top = 860, x = 0 }`). It is `{ top = 452, x = 0 }` since
  the same day: "The place" below.
  - Written only while nothing is saved for it, or it is still what LittleTurtle wrote. A place
    the player dragged is theirs, also for `/lt addons`.
- **Not covered.** Spoken's other narrator styles (the small and the large window, and
  DialogueUI's) keep their own places.
- A setting is LittleTurtle's to set while it is on Spoken's default and LittleTurtle has not
  set it before. Quest lines the player switched off in Spoken Quests (false saved, not
  nothing) are left.

## The place: the bottom just above the cast bar (2026-12-02)

- The owner, after trying the beta on a screen 1920 x 1080 with the UI 1920 x 1080 units: "the
  spoken positioning is a little too right in the middle". The top of the screen was offered
  and refused: "i don't want it at the top, i want the bottom of the spoken window to be just
  above the cast bar, and the cast bar to be just above the party frames".
- So, from the bottom up, in the middle: action bars, party row, cast bar, subtitles. The cast
  bar moved too: "The cast bar" in `bundled-data.md`.
- **How Spoken places and sizes the window** (read in `Spoken/UI/Subtitle.lua` and
  `Spoken/Core.lua`, 3.13.2, the download for Forever; read only, nothing copied or run):
  - `Subtitle:Place` anchors the frame's TOP to the screen's BOTTOM at the saved `x` and `top`.
    The shaded band behind the text hangs from the frame's top, "so an eased height grows
    downward". A drag saves the top edge again (`Subtitle:Drop`).
  - **Nothing anchors it by its bottom or makes it grow upward.** `top` and `x` are the only
    saved values of the place, and no setting changes the direction. (A "host" such as
    DialogueUI can own the place; that is another narrator style.)
  - The band's height, with Spoken's defaults (portrait and name shown, the progress line
    off, scale 1, text size 16, "page" scrolling):
    - 12 above, the name row 36 (the portrait; the name's text alone is about 16), 8 under
      it, the lines, 12 below.
    - A line is the height of `QuestFont` (Friz Quadrata 13 on this client, by the Forever UI
      source: `SystemFont_Med2`) and 2 between lines: n lines are 15 n - 2.
    - One line 81, two 96, three 111, four 126. Never under 48.
  - A page has at most four lines (`MAX_LINES`) and, by default, three sentences. A longer
    text turns to the next page. Four lines is the tallest the window gets by itself.
  - The controls (seven buttons, 24 high, 192 wide) sit 2 under the band and show only while
    the mouse is over the window: 26 more, 152 at most.
  - The progress line (`SubtitleProgress`, off by default) adds 20. `SubtitleScale` (0.6 to
    1.6) and the text size (12 to 26) change every measure. "Line by line" scrolling shows
    two lines.
  - The text is at most 480 wide; the band's shade reaches 40 past the widest line each
    side: 560 at most, x 680 to 1240.
- **The sum** (UI 1080 high, y from the top). The cast bar's border starts at 758 (the bar's
  top is 760). Four lines end 4 above it: 754. The top edge is 754 - 126 = 628, so `top` =
  1080 - 628 = **452**.

| Shown | The band spans | Air above the cast bar |
| --- | --- | --- |
| one line | 628 to 709 | 49 |
| two lines | 628 to 724 | 34 |
| three lines | 628 to 739 | 19 |
| four lines | 628 to 754 | 4 |
| four lines and the mouse on it | 628 to 780 (the buttons 756 to 780) | the buttons lie over the cast bar, and end 7 above the party row |

- **Designed for** the tallest size without the mouse: a long line ends just above the cast
  bar and a short one leaves air. The owner's "bottom just above the cast bar" is met exactly
  only at four lines; with fewer lines the bottom is higher, because the window can only be
  held by its top.
- **Across** (since the same day's second change, "The party row and the cast bar in the
  middle" in `bundled-data.md`): the subtitles (x 680 to 1240 at most), the cast bar (856
  to 1064) and a full party's row (665 to 1255) all have the screen's middle, 960, for
  theirs. Before that the cast bar was at 851 to 1059, 5 left of the subtitles. `x = 0` did
  not change.
- **Down**, a correction from the same note: 787 is the top of the party frames' title
  ("Party"); the frames themselves start at 801. The numbers below that say "the party
  row (from y 787)" mean that title's top.
- **What it covers.** x 680 to 1240 at most, y 628 to 754: the ground under the character,
  from 88 under the middle of the screen (540) down. Over the character's feet at most zoom
  levels; that is what the owner asked for. It is clear of the player frame (to x 678), the
  target frame (from x 1242) and the party row (from y 787). The first place covered 552 to
  678: the character.
- **Not built: holding the bottom from outside.** It would take a hook after Spoken's own
  `Subtitle:Fit` (or `FitHeight`) that anchors the frame again at "cast bar's top + the band's
  wanted height" on every page, and again after Spoken's `Place` (a drag, a scale change, a
  host letting go). The band also eases between sizes over several frames, so the bottom
  would still swim unless the hook ran every frame. It hangs on names inside another addon
  that change between its versions. Left out on purpose; the owner decides if short lines
  with air under them are not good enough.
- **Existing installs.** The value is managed like before (a prompt of Other addons, id
  `spoken.Subtitle`, the account's):

| The account | At the next login |
| --- | --- |
| New | `{ top = 452, x = 0 }` at once |
| Subtitles still at `{ top = 528, x = 0 }` as an earlier build wrote them | Moved to 452, placed through `Subtitle:Place()`, no command. What was saved for the switch stays as it was |
| Subtitles the player dragged since | Left. Said once: "Other addons' setup has an update waiting for what you changed". `/lt reconcile` takes the new place; `/lt addons` leaves them |
| The player's own place from before LittleTurtle, on an account an earlier version set up | Left, as before |
| Other addons' setup off | Nothing |

- The tests: "The place itself moved" in `ADDONS OK`, and the sum against the layout's cast
  bar in `UPDATE OK`.
- The research file (`research/settings-openmap-spf-spoken.md`) says "about 164 high at
  most" and "552 to 716". That was an estimate before the parts were added up; the band is
  126 at most by itself and 152 with the buttons.
