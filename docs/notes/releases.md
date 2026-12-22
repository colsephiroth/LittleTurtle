# Releases

- What is here: the release pipeline, the versioning rule, the history of the releases, and
  the CurseForge page text.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The rule: no release without the owner's say-so. Pushing a `v*` tag publishes to
  CurseForge.
- The dependency slugs in `.pkgmeta` are listed in `CLAUDE.md`. A wrong slug fails the whole
  release.

## Pipeline and versioning

- GitHub: https://github.com/colsephiroth/LittleTurtle (public, `main`).
- `.github/workflows/release.yml`: on a `v*` tag, BigWigsMods/packager builds the zip, replaces
  `@project-version@` in the `.toc`, and uploads to GitHub Releases and CurseForge. Repo secret
  `CF_API_KEY` is set. `## X-Curse-Project-ID: 1841425` is in the `.toc`.
- Release notes: `CHANGELOG.md`, through `manual-changelog` in `.pkgmeta` (since `v7`, the
  owner's yes on 2026-12-22). The packager posts the whole file to CurseForge and GitHub. Add
  the new version's notes at the top before tagging. Up to `v6` they were the commit messages.
- Versioning (owner's choice, 2026-11-30): stable releases are plain counters, `v1`, `v2`, `v3`, ...
  with no dots.
  - A pre-release, if one is ever wanted, adds a suffix to the next number (`v2-beta1`): the
    packager uploads a tag containing "beta" as a beta, "alpha" as an alpha, anything else as a full
    release, and the CurseForge app only offers beta files when the addon's release type is set to
    Beta.

## History

- Next tag: `v7`, on the owner's say-so.
- Released: `v6` (2026-12-13), from a09c9ee, at the owner's request ("cut a release after you
  add it"). Uploaded to CurseForge as a 1.60.1 release.
  - On top of `v5`: GatherMate2 as a CurseForge dependency, without its data pack (PR #52);
    notes (PR #51).
  - Harness only when tagged. Not seen in game.
- Released: `v5` (2026-12-03), from 92b7f9c, at the owner's request. Uploaded to CurseForge
  as a 1.60.1 release.
  - On top of `v4`: the game's sound toggle off Ctrl-S while Keybindings is on, and
    Shortest Path's arrow label "distance" (PR #47); Auto Potion as a CurseForge dependency
    (PR #49); notes (PR #50).
  - The first two were harness only when tagged; the owner's in-game report covers `v4`.
- Released: `v4` (2026-12-03), from 9de8479 (PR #48), at the owner's request.
  - On top of `v3`: Shortest Path's journey key is Alt (Alt-click plans a journey to a quest
    icon or any spot on the map), and Questie's turn-in icons are off because the game shows
    its own.
  - The owner reported on 2026-12-03 that everything is good in game as of `v4`.
- Released: `v3` (2026-12-02), from 8e56a39, the same commit as `v3-beta8`, at the owner's
  request.
- Beta: `v3-beta8` (2026-12-02), from 8e56a39: the party row and the cast bar in the middle
  of the screen.
- Beta: `v3-beta7` (2026-12-02), from 61e6e3e: the cast bar just above the party frames, and
  Spoken's subtitles just above the cast bar.
- Beta: `v3-beta6` (2026-12-02), from 02aad6f: the first run takes over what the player
  already had, `/lt defaults`, updates that are waiting and `/lt reconcile`, OneForAll's node
  glow notes out of the bundled profile, and a notice before installing in the CurseForge
  description.
- Beta: `v3-beta5` (2026-12-02), from 09b7951: the options as a main page and a sub-page, the
  tooltip at the mouse hidden at once, the swing timer only in combat, Questie's tracker
  height 0.60, the party quest button's area quests, the turtle's place, three Map marks
  changes (quest icons on top, low-level quests, no Nearby services button), and the owner's
  settings of 2026-12-02.
- Beta: `v3-beta4` (2026-12-01), from f3b2964: the tracker's height (0.66), and the Minimap
  buttons module with the party quest button's yellow question mark.
- Beta: `v3-beta3` (2026-12-01), released from 79773e7 to CurseForge's beta channel.
  - On top of `v3-beta2`: the width of Questie's tracker (`trackerWidthRatio = 0.16`).
  - After it, and not in a release: the tracker's height (`trackerHeightRatio = 0.66`).
  - Stable `v3` still waits for the owner's word.
- Beta: `v3-beta2` (2026-12-01), released from f458125 to CurseForge's beta channel.
  - On top of `v3-beta1`: the tutorials are left as the game has them, and Other addons sets
    Questie's tracker (four text sizes, no play buttons).
- Beta: `v3-beta1` (2026-12-01), tagged at 6e96a1c at the owner's request and uploaded to
  CurseForge's beta channel.
  - It holds everything on `main` after `v2`. The list is under item 4 in `open-items.md`.
  - It still switched the tutorials off, like `v1` and `v2`. That was taken out after it
    (2026-12-01, in `v3-beta2`).
  - Stable `v3` waits for the owner's word, after they have tested the beta in game.
- Released: `v2` (2026-12-01), at the owner's request.
  - On top of `v1`: OpenMap as the eighth CurseForge dependency, with Map marks switching off
    OpenMap's own flight, boat, zeppelin and guild icons, hiding unexplored areas and taking dungeon
    and raid entrances from OpenMap; and the keybinding rework (a snapshot of the player's bindings,
    only the keys the game binds by default put back to their defaults, the scheme applied on top,
    and only LittleTurtle's own changes undone on switch-off).
  - None of it had been confirmed in the live client from this side when it was tagged.
- Released: `v1` (2026-11-30), the first stable release, at the owner's request: on by default with
  save-and-restore, the help window, the keyboard-order key scheme with a modifier per bar, the
  sectioned options, Map marks, and seven CurseForge dependencies (OneForAll, Spoken: English,
  Auctionator, Questie, QuestieDB, Baganator, Shortest Path Forever).
  - The packager (v2.7.0) detects Forever from `## Interface: 16001` on its own and uploaded it as a
    1.60.1 release.
  - Since 2026-12-20 the `.toc` has `## Interface: 16001, 16002`, 16002 for patch 1.60.2 (the
    owner: "Add 1.60.2, then merge"), added before 1.60.2 had a live date. Not yet through a
    release: check on the `v7` run that the packager still uploads to CurseForge, which may
    not list a 1.60.2 game version yet. If it refuses, take 16002 out until it does.
  - Before it: `v0.1.0-beta1` (2026-11-30), the setup-window version, a beta from before the vN
    scheme.

## CurseForge page text

- CurseForge page text: `docs/curseforge-description.md` is exactly what goes in the page's
  description box (Markdown, nothing else in the file, so it can be copied whole), and
  `docs/curseforge-summary.txt` is the one-line Summary field.
  - The owner pastes both by hand; keep them current with every change that players would notice.
  - Logo: `docs/logo-400.png`.
