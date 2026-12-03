# Keybindings

- What is here: the owner's rule in full (save, default keys, apply), the scheme and where it
  came from, what is saved (snapshot, `touched`, the two older kinds of backup, the kept
  default keys), and what is easy to break.
- The feature was reworked twice on 2026-11-30 after v1: first to save, reset, apply (never
  released), then to default keys only (released in v2). Both reworks are described below.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Code: `Modules/Keybinds.lua`, data in `Modules/KeybindData.lua`.
- Unverified in the game (the lookup of the defaults, `GetBinding`, `SetBinding` for actions
  that are not commands, the key universe, the overrides): `unverified.md`, under
  `Modules/Keybinds.lua`.
- Still to do in game, and the decisions left with the owner: `open-items.md`, items 8 and 9.
- Tests: `KEYS OK`, `SNAPSHOT OK` and the keybinding part of `UPDATE OK` (`testing.md`).

## The rule: save, default keys, apply

- **Keybindings: save, default keys, apply** (the owner's decision, 2026-11-30, the third way the
  feature has worked).
  - The owner's words: "for the keybinds rather than full default just worry about things which are
    set by default (that way it won't conflict with other addons or other keybinds the user has
    set)".
  - The reason is in the brackets: no conflict with other addons or with the player's other
    keybinds.
  - It replaces the owner's decision of earlier the same day ("save off the current keybinds, reset
    everything to the default then apply our keybinds"), which loaded the game's default set and so
    cleared every customised key, also the ones bound in other addons; that one had replaced the
    first version (v1), which bound its keys over whatever the player had and put no default key
    back.
  - What follows from it:
    - Every apply is the same five steps, whether it is the first automatic one, `/lt keybinds` or a
      modifier changed in the options.
      - (1) The first time only, a snapshot of every keybinding in the binding set in use (the
        account's or the character's own), with the self-cast modifier.
      - (2) Every key an earlier apply changed goes back to what the snapshot has for it; with no
        reset of everything, this is what keeps a change of modifiers clean.
      - (3) Every key that the game's default set binds is set to its default action.
      - Nothing else is cleared or reset.
      - (4) The scheme on top, as before (unbind by command, the fixed keys, the sections with their
        modifiers, the displaced defaults, the self-cast modifier). Since 2026-12-02 its last
        step unbinds the game's defaults on the movement keys with a modifier (see "The movement
        keys and the game's sound toggle").
      - (5) The keys that are now different from the snapshot because of this are written down
        beside it (`touched`), then `SaveBindings`.
    - So a key that the game does not bind by default and that the scheme does not use is left
      exactly as it is: bound by the player to a command, a spell, a macro or an item, or bound by
      another addon.
      - "The scheme uses it" includes unbinding by command: the commands in `unbindCommands` and the
        six in `extraTail` lose every key they have, also one the player gave them.
    - The snapshot is taken once. No later apply overwrites it, and it is dropped only when the
      feature is switched off and every touched key was read back as what the snapshot has for it.
    - Switching the feature off gives every touched key what the snapshot has for it (bound, or
      unbound when it had nothing) and leaves every other key as it is at that moment, also keys
      bound since the setup. The self-cast modifier goes back, the extra-bar overrides are cleared,
      the result is saved.
    - The bindings in force are never the result of loading the default set and leaving it loaded.
      The default set is loaded for one thing only: to read which keys it binds (the lookup, see
      `Modules/Keybinds.lua` in `unverified.md`), with the player's own set loaded again in the same
      breath and nothing saved in between.
    - Meant, and said in the help window, the options tooltip and the README: a key the player binds
      by hand after the setup stays, and switching off does not touch it.
      - The exception is a key bound by hand on a default-bound key or on one of LittleTurtle's
        keys: the next apply overwrites it, and switching off gives it what the snapshot has.

## The scheme

- Keybindings: originally the owner's `WTF\Account\<acct>\bindings-cache.wtf` (only differences from
  defaults: Q E R F Z X C V on the main bar, Ctrl and Shift layers for the two bottom bars, 5 to =
  unbound), plus self-cast modifier NONE. Reworked on 2026-11-30 into a scheme, with the owner's
  decisions:
  - The same twelve keys on every action bar, and a modifier per section that the player picks on
    the options panel or with `/lt keybinds` (defaults: bar 1 none, bar 2 Ctrl, bar 3 Shift, extra
    bars Alt). The choice is saved in `LittleTurtleDB.modules.Keybinds.modifiers`, one for the
    account.
  - Key order, per section (`keys` in the data file; changed 2026-11-30 after the owner saw it in
    game).
    - The three action bars: buttons 1-4 on `Z X C V`, 5-8 on `Q E R F`, 9-12 on `1 2 3 4`.
    - The bundled layout draws each action bar 4 wide and 3 rows tall and the game fills them from
      the bottom row up (button 1 bottom left), so this is what makes a bar read like the keyboard,
      `1 2 3 4` on top and `Z X C V` at the bottom.
    - It depends on that layout's 4x3 bars and the bottom-up fill, and is unverified beyond the
      owner's screenshot.
    - With keys in plain button order the rows read upside down, which is what the owner reported.
  - The extra bars (pet, stance, totem) are single rows, so their buttons 1-8 stay on
    `1 2 3 4 Q E R F` (the extra section's `keys` list; the owner may raise it to 10 buttons).
    - The rest of that layer carries the displaced defaults as real saved bindings on the extra
      section's modifier, so they move with it: Z hide UI, X sit, C character window, V nameplates,
      G target last hostile, T reply.
    - With no modifier on that section, bare `G` stays Interact.
    - Sheathe weapon is left unbound.
  - `G` interact, `A`/`D` strafe, `5` to `=` unbound.
  - Mouse button 5 pings (the owner's list of 2026-12-02: "ping hotkey -> mouse button 5"): one
    more line of `fixed`, `{ "BUTTON5", "TOGGLEPINGLISTENER" }`.
    - The command is from `Blizzard_PingUI/Bindings.xml`. Which key the game gives it on Forever
      is not in the source that was read. `TOGGLEPINGLISTENER` is in `unbindCommands`, so
      whatever key it has is taken off first and ping is on mouse button 5 only.
    - A key the player had on mouse button 5 is in the snapshot and comes back with the switch.
    - It goes with Game settings' `pingMode = 1` ("Relaxed Ping": press the key, then click).
    - The help page reads "Mouse button 5: ping" (`help.keys` in the data file names a key in
      words).
  - Action bar paging, the default pet bar keys and any old keys of the six displaced commands are
    unbound by command before the new ones are written.
  - Ideas the owner tried and dropped the same day: the displaced defaults on `5`/`6`/`7`, and on
    Alt with letters outside the bar keys (`Alt-T/G/B/H/N/U/L`).

## The movement keys and the game's sound toggle (2026-12-02)

- **What happened.** On 2026-12-02, on v3, the owner's sound effects and ambience were silent
  in normal play; music and Spoken's narration were heard.
  - In game: `Sound_EnableSFX` and `Sound_EnableAmbience` were both "0". Every volume was at
    its own level, `Sound_EnableAllSound` was "1".
  - Pressing Ctrl+S brought both back. That is the game's sound toggle, which switches those
    two together. The owner had hit it by accident: Ctrl is on their Caps Lock key, action bar
    2 is on Ctrl, and S moves backward.
  - Forever Fishing and its sound levels were looked at first and were not the cause
    (`first-run-windows.md`, "Forever Fishing").
- **The rule since.** What the game binds by default on a movement key held with a modifier
  that a section uses is unbound while the feature is on.
  - The movement keys are `moveKeys` in the data file: `W`, `A`, `S`, `D`, `SPACE`.
  - Every modifier but None is some section's, so it is Ctrl, Shift and Alt with each of the
    five: fifteen keys are looked at.
  - Only a key the game's default set binds. In the mock that is Ctrl-S alone
    (`TOGGLESOUND`). A key the player or another addon bound there is not a default: it stays,
    by the owner's rule of 2026-11-30.
  - The game then falls back to the bare key: Ctrl-S moves backward like S. Not verified on
    Forever.
  - Ctrl-M, the music toggle, is on no movement key and stays the game's. The owner's to
    say (open item 20).
- **How.** The last step of `WriteScheme`, after the sections. It needs to know the default
  keys (`byDefault`): the apply hands it the lookup, `Targets` the defaults it was given.
  - Never a bare key (a section with no modifier), never a key the scheme itself bound.
  - `moveKeys` is in the feature's signature. No `revision` bump: the signature alone brings
    every character up to date.
- **Existing characters.** `M:Update` sees a new target for Ctrl-S (none) on a key that still
  holds what LittleTurtle left it with (the default), unbinds it, saves once, and says
  "brought up to date: Keybindings.".
  - The snapshot has the toggle on Ctrl-S, the key enters `touched`, and switching off puts
    the toggle back.
  - A key the player bound to something else since, or unbound, is left. An unbound one
    stays unbound when the feature is switched off.
  - A v2 record works the same, by the baseline: v2's scheme has no `moveKeys`.
  - A v1 backup (`keys`) is kept up to date without the default keys, so it keeps the
    toggle on Ctrl-S until `/lt keybinds`.
  - The update uses the default keys as they were last looked up (`M:KnownDefaults`). It does
    not load a binding set.
- **Not in the help window.** Its Keybindings page is the longest and at its limit. The
  README has it ("The sound toggle").
- Unverified: the command's name and key on Forever, the fall back to the bare key, and that
  nothing else sits on those fifteen keys (`unverified.md`). Open item 20.

## What is saved

- The table of every feature's backup is in `setup-framework.md`.
- A keybinding record also has `set` beside `backup`: the binding set (1 or 2) it was applied to.
- In the backup, `snapshot` is every keybinding there was before the feature first changed anything,
  as key to action: the key as the game names it (`Q`, `CTRL-F5`, `ALT-CTRL-SHIFT-BUTTON4`), the
  action as `GetBindingAction` gives it (a command, or `MACRO name`, `SPELL name`, `ITEM name`,
  `CLICK button:mouse`).
- It is complete: a key that is not in it was not bound.
- `touched` is a set (`touched[key] = true`) of the keys LittleTurtle has changed since the snapshot
  and that do not hold what the snapshot has for them: the default-bound keys that were put back to
  a default they did not have, and the keys the scheme bound or unbound.
- These, and no others, are put back when the feature is switched off.
- A key that a later apply returns to its snapshot action leaves the set (the keys of a modifier
  layer a bar has left), so what the player binds it to afterwards is theirs.
- `clicks.SELFCAST` is the self-cast modifier from before, and `modifiers` the choice the keys were
  last bound and saved with (`"NONE CTRL SHIFT ALT"`, the sections in order).
- Two older kinds of backup are still read, and the fields are what tells the three apart, so
  `LittleTurtleDB.version` stays 2 and the migration hook in `Core/Database.lua` has nothing to do.
- A backup written before 2026-11-30 (v1) has `keys` where this one has `snapshot`: the command each
  key had before LittleTurtle first bound or unbound it (`""` for none), and only those keys.
- A backup written on 2026-11-30 by the full-reset version (never released, so at most on the
  owner's own machine) has `snapshot`, `clicks` and `modifiers` and no `touched`.
- The game's default keybindings, once looked up, are kept for the whole account in
  `LittleTurtleDB.modules.Keybinds.defaultKeys = { build = "1.60.1.58238", keys = { [key] = action } }`:
  `build` is the first two values of `GetBuildInfo()` joined with a dot, and `keys` every key the
  default set binds.
- It is not a backup and is not in `LittleTurtleDB.account`: nothing removes it, and it is looked up
  again when the build differs (a patch) or the game does not say its build.

## Easy to break

- Keybindings: the snapshot is written once, before the first key is changed, and by nothing else.
  - `Apply` takes it only when the store has none; every later apply (a modifier change,
    `/lt keybinds`, a second character whose modifiers differ) binds and leaves it alone.
  - Take the `if not store.snapshot` away and the second apply saves LittleTurtle's own keys as
    "before".
- Keybindings: the order inside `Apply` is the lookup of the defaults (`M:DefaultKeys`), the
  snapshot, the touched keys back to the snapshot, the default keys, the scheme, `SaveBindings`, and
  only then `store.modifiers` and the new `store.touched`.
  - The lookup comes first because it loads the saved bindings again, which would undo anything
    changed and not yet saved (the keys of an old `keys` backup put back in force, for one), and
    because nothing has been touched when it fails.
  - `store.modifiers` is what tells a second character that the account's keys are set already, so
    it is not written before the keys are saved.
  - The new `touched` waits for the save for the same reason: an error before it brings the saved
    bindings back, and the old list is what is true of those.
- Keybindings: `touched` is what makes switching off narrow, and it has to be exactly the keys that
  differ from the snapshot through LittleTurtle's doing.
  - A key missing from it keeps LittleTurtle's binding for good; a key too many is taken from the
    player when the feature is switched off.
  - It is built from the keys `Set` really changed (it skips a key that already has the action) plus
    the earlier list, minus every key that holds its snapshot action at the end.
- Keybindings: restore loads nothing.
  - It gives each touched key what the snapshot has, saves, and reads those keys back.
  - The snapshot is dropped only when all of them match.
  - Otherwise the restore counts as failed with the keys named, what could be put back is saved,
    `touched` shrinks to the keys that are still wrong, and the snapshot stays for
    `/lt restore keybinds`.
- Keybindings: the lookup of the defaults (`Probe`) is the only place a binding set is loaded on
  purpose: `LoadBindings` with the default set, a read of every key, `LoadBindings` with the
  player's set, with no `SaveBindings` between them.
  - It then compares every key with what was there before it started, and raises an error when one
    differs, when either load fails, or when the defaults come back empty.
  - `Core/Setup.lua` traps and reports that, the feature counts as failed, and nothing is bound: the
    scheme is never put on bindings that are not understood.
  - A lookup that failed is not kept.
  - Do not "repair" a difference by binding keys back and carrying on without the owner's say-so
    (see open item 8 in `open-items.md`).
- Keybindings: a backup from before 2026-11-30 (`keys`, see above) is not a snapshot and must never
  be read as one: it lists only the keys LittleTurtle touched.
  - Switching off with such a backup binds its keys back one by one (`PutBackOld`), as that version
    did.
  - An apply over such a backup does that first, in the bindings in force, then takes a real
    snapshot of what is there and drops `keys`; the keys of the old list are written down as touched
    at that moment, because in the saved bindings they still hold LittleTurtle's keys until the
    apply is saved.
  - Nobody who is marked applied is applied again because of an update: such a backup is kept up to
    date in its own way (`M:Update`, the scheme's keys only) and stays what it is.
- Keybindings: a snapshot of the full-reset version (no `touched`) is handled by working out what
  that version changed, not by resetting again: its result was always the game's defaults with the
  scheme on top, so `TouchedByReset` runs the scheme on a copy of the default keys (`WriteScheme` on
  a table, with the modifiers saved beside the snapshot) and takes every key on which that and the
  snapshot differ.
  - From then on it is an ordinary backup: switching off puts those keys back and leaves a key bound
    since alone, and an apply first returns them to the snapshot, which brings back the keys the
    reset had cleared wherever LittleTurtle has no key.
  - It is worked out the first time such a backup is applied over or put back, never at login.
  - A snapshot with no `modifiers` beside it was never saved by that version, so nothing counts as
    changed.
- Keybindings: `WriteScheme` is the scheme, and it is used twice: on the keybindings in force
  (through `Set`) and on a table (`TouchedByReset`). Keep the two in step by changing the scheme
  only there.
- Keybindings: an apply or restore that raises an error leaves `unsaved` set. The feature's
  `changed`, which also runs after a failure, then loads the saved bindings again, so that half a
  scheme does not stay in force. The snapshot a failed first apply took is kept, with an empty
  `touched`: it is from before anything changed.
- The modifier choice is one for the account, and part of the keybindings' signature. Changed from a
  character with other bindings, the keys of a character that uses these follow at its next login,
  key by key (`M:Update`): a key bound by hand since stays.
- Keybindings, kept up to date: `M:Update` judges every key first, then binds, saves, and only then
  writes anything down (the ledger, `touched`, `keys` of a v1 backup).
  - An error before the save leaves all of that as it was, and `Changed` loads the saved bindings
    again.
  - One snapshot entry may be written after the first apply, and only there: a key that is new to
    the scheme and is not in `touched` gets what it holds at that moment, because that is the
    player's by now and is what switching off has to give back.
  - A key the scheme has left goes back to its snapshot action if it still holds what LittleTurtle
    left it with, and leaves `touched` either way.
- Keybindings: the full apply writes into the ledger what each key holds after it, not what it was
  meant to hold. A key the game refused is then bound by the next look, instead of passing for a key
  the player unbound.
- Keybindings: keeping up to date never looks the game's defaults up when it has them from an
  earlier lookup, also after a patch (`M:KnownDefaults`). Only an apply the player asks for loads a
  binding set.
