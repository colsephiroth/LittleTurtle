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
- Versioning (owner's choice, 2026-11-30): stable releases are plain counters, `v1`, `v2`, `v3`, ...
  with no dots.
  - A pre-release, if one is ever wanted, adds a suffix to the next number (`v2-beta1`): the
    packager uploads a tag containing "beta" as a beta, "alpha" as an alpha, anything else as a full
    release, and the CurseForge app only offers beta files when the addon's release type is set to
    Beta.

## History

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
  - Before it: `v0.1.0-beta1` (2026-11-30), the setup-window version, a beta from before the vN
    scheme.

## CurseForge page text

- CurseForge page text: `docs/curseforge-description.md` is exactly what goes in the page's
  description box (Markdown, nothing else in the file, so it can be copied whole), and
  `docs/curseforge-summary.txt` is the one-line Summary field.
  - The owner pastes both by hand; keep them current with every change that players would notice.
  - Logo: `docs/logo-400.png`.
