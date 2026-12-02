# Baganator and Auctionator

- What is here: why each was added, that LittleTurtle sets nothing in Auctionator, and the
  profile it makes in Baganator since 2026-12-02.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Baganator's welcome window, left alone on purpose: `first-run-windows.md`.
- The bundled Baganator configuration that open item 7 waited for is "LittleTurtle's Baganator
  profile" below.

- **Baganator** (CurseForge project 914482, slug `baganator`; 46 release files tagged 1.60.x on
  2026-11-30).
  - Added 2026-11-30 as a CurseForge dependency only, not in the `.toc`.
  - It replaces the stock bag window when installed; OneForAll lists it as its one optional
    dependency and draws its upgrade arrows and junk coins on its item buttons.
  - The owner likes its category view.
  - Until 2026-12-02 LittleTurtle set nothing in it (same decision as for Questie). Since then
    it gets a profile (below).
  - Its welcome window is left alone on purpose (the owner, 2026-12-01: "for baganator just leave
    it's popup for now").
- **Auctionator** (CurseForge project 6124, slug `auctionator`; it has release files tagged 1.60.x).
  - Added 2026-11-30 at the owner's request, as a CurseForge dependency only: it is not in the
    `.toc`, because LittleTurtle uses none of its code and should still load if a player disables
    it.
  - It was picked over TradeSkillMaster because it stays close to the stock auction house and needs
    no desktop app.
  - OneForAll 6.5.0 reads auction prices from it (its "Auction prices from" option, Auto by default)
    and sends shopping lists to it.


## LittleTurtle's Baganator profile (2026-12-02)

- Built in `Modules/OtherAddonsBaganator.lua` (`ns.bags`), a part of the Other addons feature.
  The profile is `Modules/OtherAddonsBaganatorData.lua`. Read at Baganator 871. Nothing seen in
  game. The research: `research/settings-questie-baganator.md`, section 2.

### The owner's decisions

- The list of 2026-12-02, under "baganator": "create LittleTurtle profile and switch to it", and
  eleven settings.
- Baganator's download has a file addressed to AI tools (`AGENTS.md`) that asks them not to use
  the repository as a reference. The owner was told, and decided (2026-12-02): "i do want
  pre-set baganator, i don't feel like that's not in the spirit of their request".
  LittleTurtle ships none of Baganator's code. It writes two of its saved variables and calls
  one function of its public API.
- It ends "for baganator just leave it's popup for now" (2026-12-01) in one respect: the
  profile is pre-set. The popup itself is still left alone: it opens once on a new install.

### The profile

- From the owner's own profile "LittleTurtle", copied out of their saved variables. The
  harness reads the data file as text and fails on anything personal in it.
- Left out: every window position, which tab was open, tracked currencies, the collapsed
  currency headers, saved searches, the debug switches, and everything under
  `CharacterSpecific` (kept by character name).
- Kept although they are Baganator's defaults: `seen_welcome = 1` (without it the welcome opens
  on the profile at the next login and sets the bag view back to one grid), the whole `buttons`
  table and the whole `auto_open` table (Baganator does not complete a nested table of a
  profile made in mid-session), the category keys together (`category_display_order`,
  `category_sections`, `category_migration = 5`, `category_default_import = 3`,
  `category_hidden`, `category_modifications`, `automatic_categories_added`), and OneForAll's
  two plugins (they register once per session and are not offered to a profile made later).
- Compared with the owner's saved file in the review: every bundled value is the owner's.

### A profile of that name that was there already (2026-12-02)

- Until 2026-12-02 the automatic path never imported over a profile that was there. That is
  still so for a second character, and on an account an earlier version set up (the owner's
  own: a profile of that name made by hand).
- On a first run (`setup-framework.md`) a profile called "LittleTurtle" that LittleTurtle has no
  note of having made (`bg.profile` is not in the account's ledger) is the player's own, or
  left behind by an earlier install. The bundled one is imported over it (`takeover` in
  `B.Apply`), also for a character that is on it already.
  - The whole profile is saved first, as Baganator has it then
    (`LittleTurtleDB.account.addons["bg.replaced"]`). An import that fails leaves no backup.
  - The switch puts it back whole, once, from whichever character switches off first. Baganator
    works with the table it has until the next load, so that shows after a reload.
  - It is put back wholesale, not value by value: what is "still as LittleTurtle wrote it" can't
    be told in a Baganator profile.
- **An update that is waiting** (`setup-framework.md`): a character the player moved to another
  profile is told once when the bundled profile changes, and `/lt reconcile` imports it again
  and puts the character on it, as `/lt addons` would. The bundled profile is in the feature's
  signature for that. A character on LittleTurtle's profile is still told nothing, and the
  profile is still not changed by an update.

### How it gets there

- `BAGANATOR_CONFIG.Profiles[name]` holds the profiles. `BAGANATOR_CURRENT_PROFILE` is the
  character's, a name; Baganator reads it once, when it loads.
- `Baganator.API.ImportString(text, name)` (`API/Main.lua`) takes JSON
  `{"addon":"Baganator","version":3,"kind":"profile", ...}`, makes or replaces the profile and
  switches to it live. A version of 2 or less is read as a category import. It raises an error
  when it can't, and says thanks in chat with a link each time.
- LittleTurtle writes the JSON itself (lists as arrays, other tables as objects with their keys
  in order), so that it is the same on every client and the harness can read it.
- **The first character:** the account has no profile of the name. It is imported, at the
  pass after login (never in combat). The profile the character was on is saved first.
- **The account has the profile:** it is never imported over by itself. The character is
  pointed at it through `BAGANATOR_CURRENT_PROFILE`, and one reload is asked for.
- **`/lt addons`** imports it again, over the player's changes: the one way to get the bundled
  values back.
- **Switched off:** a character still on the profile is pointed back at the one it was on
  ("DEFAULT" when that is gone), after a reload. Baganator's API has no "switch to this
  profile", so there is no live way back. The profile stays.
- **Not kept up to date.** The profile is the player's once it is made: Baganator rewrites
  parts of a profile by itself, so "still as LittleTurtle wrote it" can't be told from outside.
- **The welcome window** opens before the pass on a new install. A click on one of its
  "Choose" buttons sets both view types of the profile in use, which by then is this one. When
  the import arrived behind the open window, the next login sets the two view types back once,
  if nothing else in the profile was changed.
- Missing pieces: no Baganator, no `API.ImportString`, no profiles table, an import that
  raises an error. Each does nothing and raises nothing; the help page says "not in this
  version of it" or "/lt addons tries again".
- `Baganator` is in the `.toc`'s `OptionalDeps` since this, so that its saved variables are
  there when LittleTurtle looks at the view types at its own load.
