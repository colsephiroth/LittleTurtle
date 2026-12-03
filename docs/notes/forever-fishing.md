# Forever Fishing

- What is here: why it was added and what LittleTurtle writes in it.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- The facts (its sound mix, its reset, keys, map, temporary game changes) are in
  `first-run-windows.md`, section "Forever Fishing".

- **Forever Fishing** (CurseForge project 1708816, slug `forever-fishing`; 38 release files tagged
  1.60.x on 2026-11-30, about 1.6 million downloads).
  - Added 2026-12-01 at the owner's request as a CurseForge dependency only, not in the `.toc`.
  - Read at 0.9.300 the same day (all rights reserved: depend on it, never copy from it).
  - LittleTurtle writes three of its settings, through the Other addons feature: the levels of
    music, ambience and dialogue while its fishing bar is open, which it would otherwise mute.
  - From its listing: one-button fishing without clicking the bobber (keyboard, mouse or gamepad),
    gear and lure management, session and lifetime stats, one-click campfire and cooking, a catch
    journal with guides, and map pins for fishing and cooking trainers.
  - By the source: no first-run window, no standing map pins (so nothing doubles Shortest Path's
    trainer marks), and no saved key bindings (temporary ones while its bar is open; no clash with
    LittleTurtle's scheme).
  - The facts are in `docs/notes/first-run-windows.md`.
  - OneForAll covers fishing only as a profession guide, so the casting side does not overlap.
- **2026-12-02, silent effects and ambience:** not Forever Fishing. The game's sound toggle
  on Ctrl-S had switched them off (`keybindings.md`). Its source was read again for it; what
  that adds is in `first-run-windows.md`. Noted for a later decision of the owner's: the mix
  is on whenever a pole is equipped, and "Focus splash sound" off would stop it altogether.
  Nothing was changed.
- **The first run (2026-12-02):** a level the player had saved in Forever Fishing is saved and
  replaced on a first run (`setup-framework.md`); one they save later is left. The level
  LittleTurtle writes follows the player's own sound levels, so another target for a level that
  is the player's is never counted as an update that is waiting.
