# The setup framework (`Core/Setup.lua`)

- What is here: the on-by-default rule in full, the first run (2026-12-02), a feature's record,
  the pass after login, keeping up to date (signature, revision, surroundings), the ledgers,
  updates that are waiting with `/lt reconcile`, `/lt defaults`, records of v1 and v2 with the
  frozen v2 baseline, the early phase, what is saved, and what is easy to break.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- All of it is harness only. What only the game can confirm is in `unverified.md`.
- Per feature: `keybindings.md`, `map-marks.md`, `other-addons.md`, `bundled-data.md`.

## The rule: on by default, always reversible

- **On by default, always reversible** (the owner's decision, 2026-11-30).
  - It replaces the earlier "nothing silent" rule, under which nothing was applied until the player
    clicked Apply selected in a setup window.
  - The owner's words: "rather than having a setup page let's just make sure we save off whatever
    was there before where applicable and just enable everything by default", and "rather than the
    setup window that opens, we have a help/intro window (open with /help or in the options page)
    that explains what has been setup".
  - What follows from it:
    - The six setup features (Edit Mode layout, keybindings, game settings with action bars 2 and 3,
      OneForAll profile, map marks, the other addons' first-time answers) are on by default and
      apply themselves once per character, shortly after its first login, out of combat.
      - The sixth also acts earlier at every login (see `other-addons.md`).
    - Before a feature changes anything it saves what was there, once. A later apply never
      overwrites that backup: otherwise "before" would become LittleTurtle's own setup.
    - Each feature's module switch is the feature. Off puts the saved state back and drops the
      backup; on takes a fresh backup and applies.
    - **Applied once, then kept up to date** (the owner, 2026-12-01: "people also shouldn't have to
      do anything on new updates, the addon should just take care of that").
      - It replaces "applied once", under which nothing was set again at later logins, so that a new
        version of LittleTurtle, or an addon that was installed later, needed `/lt mapmarks` and the
        like.
      - Now the pass after login looks at every feature that is switched on and applied, and brings
        it up to date by itself when LittleTurtle's own setup for it has changed or when what it
        works with has come or gone (how: "Kept up to date" below).
      - What the player changed by hand still stays: a thing is only moved while it is as
        LittleTurtle left it, and what is the player's by now is shown in the help window, not set
        again.
      - A feature that is switched off is never touched.
      - `/lt layout`, `/lt keybinds`, `/lt settings`, `/lt oneforall` and `/lt mapmarks` are still
        "apply all of this again now", also over what the player changed in that feature.
      - `/lt addons` is the exception: it sets that feature's settings again and never answers a
        question the player answered.
    - One more thing is done at every login, approved by the owner on 2026-11-30 and kept: while the
      keybinding feature is on, the Keybinds module re-points the "extra bar" keys at the bar the
      character's class uses (pet, stance or totem) at each login, with override bindings that are
      never saved.
      - A key can hold only one binding, and this is what lets one set of keys work on every
        character.
      - Switching the feature off clears them.
    - A failure is recorded and shown, and never stops the other features.
      - It is not tried again at every login: it is tried once more when the feature's setup or its
        surroundings have changed (a new version of LittleTurtle, the addon it was missing), and
        whenever the player asks (`/lt <feature>`, or the switch).
      - The same goes for a feature that is applied and could not be brought up to date: it stays
        applied, says so once, and waits for the next change or the command.
    - The help window is `/lt help` and a button on the options page. `/help` is the game's own
      command and is not registered.

## The first run (2026-12-02)

- **The owner's words** (2026-12-02): "on first run of littleturtle we definitely should
  trample the other addon's settings with our own since the users may have already installed
  some of the addons we're including".
- So a player who had Questie, Baganator, OpenMap, OneForAll, Shortest Path, Spoken or Forever
  Fishing set up before LittleTurtle ends up with LittleTurtle's setup, not a mix. What was
  there is still saved first, and switching the feature off gives it back.
- **What a first run is.** The first time LittleTurtle gets to a thing, on an account or a
  character it set up under this rule. Two marks say which those are, decided once and kept
  (`LittleTurtleDB.firstRun`, written by `ns:NoteFirstRun` from `Core/Boot.lua`):

| Mark | Decided | `true` | `false` |
| --- | --- | --- | --- |
| `firstRun.account` | At LittleTurtle's ADDON_LOADED, the first time there is no mark | LittleTurtle has no record of any kind: no character with a feature's record, nothing kept in `LittleTurtleDB.account` | Anything else: an account that v1, v2 or a v3 beta set up |
| `firstRun["Name-Realm"]` | At that character's PLAYER_LOGIN, the first time it has no mark | The account's mark is true, or the character has no feature's record | A character an earlier version set up |

- `ns:FirstRun(shared)` is what the features ask. True for the account's things (`shared`)
  when the account's mark is true; for the character's things when the account's or the
  character's is; and for both while `/lt defaults` runs.
- **It only matters for a thing LittleTurtle has no record of.** The ledger has always saved
  and set such a thing ("new to LittleTurtle" in the table further down), so Game settings,
  Keybindings and most of Map marks needed no change. The rule is asked in the places that
  held back instead (the list below). There, with `ns:FirstRun` true, the thing is saved and
  set like everything else, and a thing that already holds LittleTurtle's value is written
  into the ledger, so that a later hand change is told apart.
- **What follows from the definition:**
  - A later login: every thing is in the ledger by then. Nothing is taken over again, and a
    hand change is left, as before.
  - An update: as before. Only a thing that is still as LittleTurtle left it moves.
  - A second character on such an account: the account's things are in the ledger (done). The
    character's own things are its first run.
  - A new character on an account an earlier version set up: its own things are a first run
    (its mark is true), the account's are not.
  - A thing whose addon arrives later, or that had to wait for a later login (Questie's
    profile, a fishing level during the mix): its first run is when LittleTurtle gets to it.
  - Switched off and on again: the switch drops the ledger, so on again is a first run again
    for everything, on an account under the rule. That is a deliberate apply.
  - An account an earlier version set up keeps the earlier behaviour for good, also for a
    feature it never had (Other addons' setup on a v2 account) and after off and on. That is
    what "an update never tramples" needs. `/lt defaults` is the way to the first-run result
    there.
- **How it relates to adoption.** Adoption (the tables under "Records from before the
  ledgers") is for a record without a ledger that v1 or v2 left. Such an account's marks are
  false, so the two never meet: `ledger.was` is checked where it could matter (the layout, the
  OneForAll profile).
- **Every place that held back, and what it does on a first run:**

| Where | Before, and still on an earlier version's account | On a first run |
| --- | --- | --- |
| Other addons: a question (OneForAll's welcome, Questie's chooser, OpenMap's map question, Spoken's welcome) | Answered only while open | LittleTurtle's answer and its values are set whatever was answered; an answer that is LittleTurtle's already is written down |
| Other addons: a setting (Questie's tracker in a Questie without profiles, Spoken's five, Shortest Path's notice, Spoken's invitation) | Set only while on the addon's default and not set before | Saved and set whatever it holds |
| Other addons: Spoken's subtitles | Placed only while nothing is saved for them | A place the player had dragged them to is saved and replaced |
| Other addons: Forever Fishing's levels | Written only while none is saved | A level the player had saved is saved and replaced |
| Questie: a profile called "LittleTurtle" that LittleTurtle did not make | Joined as it is, nothing written | LittleTurtle's values are filled in, each old value saved (`account.addons["qp.<setting>"]`); the switch gives them back where they still hold LittleTurtle's value |
| Baganator: a profile of that name | Pointed at, never imported over | The bundled one is imported over it; the whole profile is saved first (`account.addons["bg.replaced"]`) and put back by the switch |
| OneForAll: a stored profile of that name | Taken as it is; what differs is the player's | Replaced by the bundled one; saved whole first (`account.oneforall.stored`) and put back by the switch. OneForAll's own notes in it are kept (`bundled-data.md`) |
| Layout: an installed layout of that name that is not the bundled one | Left, as the player's | Replaced; saved whole first (`account.layout.replaced`) and put back by the switch |
| Map marks: a character's own choice for unexplored areas in OpenMap | Never written | Switched off on that character's first run (`backup.unexploredOwn`, ledger `omc.unexploredOwn`), back with the switch |

- **Checked, and nothing to change:** Game settings (every setting through the ledger),
  Keybindings (a first apply is the full five steps; "do not trample other keybinds" is the
  owner's own rule for keys the game does not bind by default, and stands), Map marks' parts
  for Questie, Shortest Path, OneForAll's landmarks, OpenMap's settings and the game's tracking
  (each new thing saved and set; a filter choice in Shortest Path that says otherwise is
  cleared on a first apply).
- **Not written even on a first run** (a thing's `hold` in `Modules/OtherAddons.lua`):
  - The sharing exception, below.
  - OneForAll's welcome while it is not due: another id there is OneForAll's own note of a
    window the player saw, and writing LittleTurtle's would make the window due again.
  - OpenMap's `presetAsked` while nothing is there and OpenMap does not say it is a new
    install: OpenMap decides at its login.
  - OpenMap's `newsSeen` while it is `false` (a new install: OpenMap sets it itself).
  - A value of another kind than LittleTurtle writes (a later version of the addon).
- **The sharing exception.** The assistant's rule, pending the owner's confirmation (open item
  17): the owner's instruction was general, and this is a privacy matter. Neither the first run
  nor `/lt defaults` switches sharing or data collection on over a "no" the player gave. It is
  one named switch, `ns.keepEarlierNo` in `Core/Setup.lua`, asked in three places. To take the
  exception out, set it to false.

| Key | What is held | Where |
| --- | --- | --- |
| `OpenMapDB.worldmap.friendsShare` | Stays off while OpenMap has asked (`shareAsked`) and the player is not sharing. Never asked: switched on. Said yes: stays on | `Modules/OtherAddons.lua` |
| `QuestieTrace.settings.dataCollectionConsent` | Never written once the player has answered. LittleTurtle only ever writes "no": a "yes" is their data, their choice | `Modules/OtherAddons.lua` |
| `OpenMapDB.worldmap.pinsShareGroup` | `/lt defaults` does not switch it on again where it is in the ledger and off (LittleTurtle had set it, the player switched it off). On a first run it is switched on: OpenMap never asks about it, off is also its default, so there is no "no" to find | `Modules/MapMarks.lua` |

  - The help page says it in one line under "Left as you have it:", only where the rule would
    otherwise have set it: "- Location sharing: left off, as you had it", "- QuestieTrace: left
    on, as you had it".
  - `pinsGroupAdd` (the group's pins added) receives, it does not send: not covered.
- **Chat and help.** No extra line. The pages say what was set, as before; "switch it off to
  get back what you had" on page 1 covers what was replaced. Nothing lists replaced values.
- Tests: "The first run" at the end of `ADDONS OK`, and beside the profiles there
  (`testing.md`).

## `/lt defaults` (2026-12-02)

- The owner: "one of our commands should apply everything as if it were a first run". The name
  is the owner's.
- `ns:Defaults` in `Core/Setup.lua`. Every feature that is switched on is applied with `force`
  (as `/lt <feature>` does) and with `ns:FirstRun` true for as long (`ns:Redoing`). So on top
  of what the feature commands do, the other addons' questions are answered again, Spoken's
  subtitles are moved back, and a profile or layout of LittleTurtle's name that LittleTurtle
  has no note of is replaced, saved first.
- What the player changed by hand is set again, the `theirs` marks go, the ledgers are written
  anew, and what was waiting (`missed`) is taken.
- A backup that exists is never written over (every feature saves first-write-wins), so the
  switch still gives back what was there before LittleTurtle.
- A feature that is switched off stays off and is not touched: the command re-applies what is
  on, as the pass does.
- In combat it waits for combat to end and says so, like `/lt <feature>`.
- One line: "back on LittleTurtle's setup: A, B and C. Type /reload to finish." (or "No reload
  is needed."), with "Not done: X (why)." for a feature that failed or lacks what it needs.
- The sharing exception holds: the command is no statement about sharing.
- It is the way to the first-run result on an account an earlier version set up.

## Records and the pass after login

- `Core/Setup.lua` keeps each feature in line with its module's switch, for the character that is
  logged in.
- Its record is `LittleTurtleDB.chars["Name-Realm"].features[key]`: no record and switched on means
  apply; a record and switched off means restore, then drop the record; a record that is applied and
  no longer current means bring it up to date (below).
- A record holds `status` ("applied" or "failed"), `reason`, `note`, `backup`, `restoreError` after
  a restore that failed, and since 2026-12-01 `sig`, `rev` and `around` (what it was made against),
  `ours` and `theirs` (the character's ledger), `updateError` (why it could not be brought up to
  date) and `unready` (it gave up waiting for the game). Since 2026-12-02 also `seen` and
  `missed` (updates that are waiting, below).
- The pass that runs after login does not try a failure again unless something has changed; the
  player can at any time (`/lt <feature>`, `/lt restore <feature>`, or the switch).
- `introShown` beside `features` is what opens the help window once per character.
- In combat the feature is marked as waiting and the pass runs again at `PLAYER_REGEN_ENABLED`.
- A feature can name what it can't do without (`needs`, a function that returns words such as "needs
  Shortest Path", or nil).
- While that returns something, the feature is not applied and no record is made, whoever asks: the
  status is "Needs ..." (kind `needs`), the pass after login says nothing, and `/lt <feature>` or
  the switch print the reason.
- With no record it counts as never applied, so it is applied at the first login that has what it
  needs.
- Putting back is never held up by it.
- Only Map marks uses this.

## Kept up to date (2026-12-01)

- The rule is at the top of this file.
- Every record is made against three things, written into it after every try, whether the try worked
  or not:
  - `sig`, the feature's signature: twelve hex digits worked out from the data its `targets`
    function returns (`ns.Signature`: the values written out with table keys in order, then two sums
    that stay below 2^24, so the result is the same on every client).
    - The layout's is of the bundled text, the settings' of `ns.gameSettings` and the list of bars,
      OneForAll's of the profile's name and table, Map marks' of `ns.mapMarks`, the keybindings' of
      the scheme's tables together with the modifiers the player chose.
    - A change in a data file changes it.
  - `rev`, the `revision` in the feature's `RegisterFeature` call (1 for five of the six; Map
    marks 2 since 2026-12-03, for the journey key and Questie's turn-in icons).
  - `around`, its surroundings: a short text from its `surroundings` function, naming what it works
    with that can come and go.
    - Layout: whether Edit Mode's functions are there.
    - Keybindings: the binding set the feature was applied to, whether the backup for that set still
      exists (it is gone when the account's bindings were put back from another character), and the
      function an apply lacks, if any.
    - Game settings: the names of the settings this client does not have.
    - OneForAll: whether its saved data is there and has profiles.
    - Map marks: which of Questie, the game's tracking functions, OneForAll (with the name of the
      profile in use) and OpenMap are there, and whether OpenMap draws the entrances
      (`OpenMapDraws`).
    - Other addons: which of its prompts find their addon, and whether a Forever Fishing level is
      waiting to be written.
- At login, for a feature that is switched on: when one of the three is not what its record has, a
  record that is `applied` is brought up to date (`Update`: the feature's `apply(state, false)`,
  quietly) and one that `failed` is applied again (`Apply`, with its usual chat line).
- Otherwise nothing of the feature is looked at, read or written, as before.
- The record then holds the new three, so each change is acted on once: a feature that keeps failing
  is not tried at every login.
- A feature whose `ready` stayed false (Edit Mode's layouts) is marked `unready` instead, and is
  done at the first login that finds the game ready when the pass runs, without waiting for it
  again.
- A feature that is switched off is never looked at; one that is missing what it `needs` is left
  until that is back.

### What a developer has to do

- **What a developer has to do when a feature changes.**
  - For a change in its data file (another value, a line added or taken out): nothing.
  - The signature notices it, and every player's next login brings the feature up to date.
  - For a change in what the code does with the same data (another function called, another order, a
    new rule): bump the feature's `revision`.
  - A new kind of thing needs an id in the feature's ledger that nothing else has, and an id is
    never reused for something else: players' saved ledgers hold it.
  - Something outside LittleTurtle that the feature depends on (an addon, a function of the game)
    belongs in its `surroundings`.
  - And see the note on skipped versions under "Records from before the ledgers".

### The ledgers

- **The ledgers** are what "is it still as LittleTurtle left it?" is answered from.
- A ledger is two flat tables of id to value: `ours`, what LittleTurtle set each thing to, and
  `theirs`, the ids the player has taken over (each `true`).
- For what the account shares they are `LittleTurtleDB.account.ours[key]` and
  `LittleTurtleDB.account.theirs[key]`, for the character `state.ours` and `state.theirs` in the
  feature's record.
- Since 2026-12-02 two more tables sit beside them, in the same places (`account.seen[key]`,
  `account.missed[key]`, `state.seen`, `state.missed`): see "Updates that are waiting".
- A value is kept as it is when it is a switch, a number or a text of at most 40 characters, and as
  `"#"` with its twelve-digit signature when it is a table or a longer text (`ns.Fingerprint`).
- That keeps the saved data small: a whole layout, or a list in the OneForAll profile, is thirteen
  characters.
- An empty `theirs` is not saved, and a feature's tables go when it is switched off.
- The ids:

| Feature | With the account (`account.ours[key]`) | With the character (`state.ours`) |
| --- | --- | --- |
| layout | `layout` = the signature of the installed layout as the game gave it back right after the install; `bundle` = the signature of the bundled text it came from | `active = true` |
| keybinds | every key the scheme or the default pass sets = what it held right after the last apply, `false` for nothing (`Z = "ACTIONBUTTON1"`, `["5"] = false`), and `["click:SELFCAST"]`; about 150 entries, for the account's bindings | the same, for a character with its own bindings |
| settings | each setting the account shares, by name = its value as text | each per-character setting; `bar2 = true`, `bar3 = true` |
| oneforall | each value of the bundled profile by where it sits: `["qol.autoAccept"]`, `["browse.hiddenBrackets"]`, `windowAlpha` (about 70; `qol` and `browse` are taken apart, every other value is one thing) | `profile = true` |
| mapmarks | `["sp.level"]`, `["sp.townServiceRepair"]`, `["q.Innkeeper"]`, `["qn.nameplateEnabled"]`, `["ofa.<profile>.lmFlight"]`, `["om.icons"]` (about 35) | `["t.Repair"]` and the other tracking kinds |
| addons | what it wrote, and on a first run what it found in place: `["ofa.welcomeSeen"]`, `["q.chosen"]`, `["q.iconTheme"]`, `["q.enableObjectives"]`, `["q.questPOI"]`, `["qt.consent"]`, `["om.presetAsked"]`, `["om.friendsShare"]`, `["om.shareAsked"]`, `["om.newsSeen"]`, `["spoken.Welcomed"]`, `["sp.whatsNew"]`, `["ff.Sound_MusicVolume"]` and the other two channels, `["qtk.trackerFontSizeQuest"]` and the other four tracker values | `["spoken.HideFeedback"]` |

- A feature gets its ledger with `ns:Ledger(key, shared)` (the template is in the header of
  `Core/Setup.lua`) and runs every thing it sets through
  `ledger:Manage(how, id, live, target, write, backup, backupKey)`, and every thing it no longer
  sets through `ledger:Release(id, live, write, backup, backupKey)`.
- Where the writing has to be apart from the judging it uses `Judge` and `Settle` (the keybindings,
  which write down nothing before the keys are saved; the layout).
- `how` comes from `ledger:How(force, was)`.
- Per thing:

| What is found | What happens |
| --- | --- |
| It has the target | Nothing; it counts as LittleTurtle's (`ours`) |
| It holds what `ours` has for it | It gets the new target |
| It holds something else | Left alone, and moved from `ours` to `theirs`; counted once, for the chat line |
| It is in `theirs` | Left alone, until it has the target again or the player asks for the feature |
| It is in neither: new to LittleTurtle | What it holds goes into the feature's backup (first write wins), then it gets the target |
| The feature no longer sets it (`Release`) | It gets its backup again if it still holds what `ours` has; either way its backup entry and its place in the ledger go |
| The player asked (`force`) | It gets the target whatever it holds, and it leaves `theirs` |

- Switching a feature off is as before: every backup is put back, also for a thing the player
  changed since, and the ledgers go (`ns:Forget(key)` for the account's, the character's with its
  record).

### Updates that are waiting, and `/lt reconcile` (2026-12-02)

- The owner: "for updates do we do change detection e.g. user has manually changed a setting
  which is both a part of what we manage with littleturtle and that section has been updated?
  we should if not", and then: "this should actually be a different command called reconcile
  which only applies littleturtles settings for the part that both the user changed and we've
  updated ... tell the user that this is the case and prompt them to reconcile if they want
  littleturtle's update".
- **What the ledger knew.** That a thing is the player's (`theirs[id] = true`), but not what
  LittleTurtle had wanted for it: `ours[id]` goes when the thing becomes theirs. So it could not
  tell "you changed this, and nothing new came" from "you changed this, and this update has
  another value for it".
- **What it keeps now** (`Ledger:Settle` in `Core/Setup.lua`):
  - `seen[id]`: the newest value of LittleTurtle's that a thing of the player's was judged
    against, as a fingerprint.
  - `missed[id]`: `"new"` when that value is another one than last time, `"told"` once the chat
    line has said so. It stays until the thing is LittleTurtle's again.
- **What the first comparison is against**, when a thing is found to be the player's and
  nothing is in `seen` yet:

| The ledger | Compared with | So |
| --- | --- | --- |
| The thing was LittleTurtle's until now (`ours[id]`) | What LittleTurtle had set | A hand change and a new value that meet at the same login count as waiting |
| A record of v1 or v2 being taken over | What v2 had set (the baseline) | Only a value that has really moved on since v2 counts. A thing the player changed whose value today is v2's: nothing is claimed |
| Neither is known: a ledger a beta left with the thing already in `theirs`, or a feature without a baseline | Today's value | Nothing is claimed at that login; it is written down, and the next change counts |

- **Where only the whole can be told**, the feature passes the signature of what it bundles
  (`bundle` in `Settle`), and a changed bundle is the update that is waiting:
  - The installed layout the player edited or removed: the bundled text now against the one the
    layout came from (`ours.bundle`; for v2, the baseline's). An edited v2 layout is told at
    its first login with this version, because the bundled layout is no longer v2's.
  - A character the player put on a profile of their own in OneForAll (`profile`), Questie
    (`qp.active`) or Baganator (`bg.on`): the bundled profile's signature, which is remembered
    while the character is still on LittleTurtle's profile too.
  - Baganator's bundled profile is in the feature's signature since then, so that the pass
    looks. For a character on LittleTurtle's Baganator profile a changed bundle still changes
    nothing and says nothing (the profile can't be told from outside).
  - Not counted: a character on another Edit Mode layout (it uses nothing of LittleTurtle's
    there), and Forever Fishing's levels, whose target follows the player's own sound levels
    (`derived`).
- **The chat line.** `Report` adds one sentence for the features with something `"new"`, and
  marks it told: "brought up to date: Game settings. Game settings has an update waiting for
  what you changed. /lt reconcile takes LittleTurtle's version." With nothing else to say it
  is the whole line. More than three features: two names and "N more". The earlier sentence
  ("What you had changed by hand was left as you have it.") is still said where a hand change
  is found and nothing is waiting.
  - Once per update: `"told"` things are not said again. A later update with another value
    makes the thing `"new"` again.
  - Wherever it is found (the early phase, a first apply on another character, the look after
    Questie has started), it is said by the next line that is due; where the session has said
    its line already, at the next login.
  - A feature that is switched off is not looked at and not named.
- **The help window.** `ns:FeatureStatus` gives the kind `update`, "Update waiting" in yellow
  on page 1, and two lines at the top of the feature's page: "An update is waiting for
  something you changed." and "- /lt reconcile <what it does>." The feature says what it does
  where that is more than setting a value (`reconciles` in `RegisterFeature`): the layout
  ("replaces your LittleTurtle layout with the new one; your edits to it go"), a character on
  its own profile ("puts this character on LittleTurtle's profile, with its new values").
- **`/lt reconcile`** (`ns:Reconcile`): every feature that has something in `missed` is looked
  over as the pass does it (`apply(state, false)`), with one difference in `Ledger:Judge`: a
  thing of the player's that is in `missed` is set. What it held is saved where nothing is
  saved yet, it is LittleTurtle's again, and its notes go. Every other hand change stays.
  - The layout: the installed LittleTurtle layout is replaced in place, as `/lt layout` does.
    The edits are gone; no copy is kept.
  - A profile: the character is put on LittleTurtle's profile and the profile is brought up to
    date; Baganator's is imported again, as `/lt addons` does.
  - Nothing waiting: "nothing to reconcile: no update is waiting for something you changed."
  - In combat it waits, like the other commands. One line: "took LittleTurtle's version: A and
    B. Type /reload to finish." (the reload only where one is wanted).
  - The sharing exception needs nothing here: its things only wait when their target changes.
- **What clears it:** `/lt reconcile`, `/lt defaults`, `/lt <feature>` for that feature, the
  switch (the notes go with the ledger), and the player setting the thing to LittleTurtle's
  value themselves.
- Tests: "An update that is waiting, and /lt reconcile" in `UPDATE OK`, and for the profiles
  and a prompt's value in `ADDONS OK` (`testing.md`).

### Records from before the ledgers (v1 and v2)

- **Records from before the ledgers** (the releases v1 and v2) have no `sig` and no `ours`.
- They are not applied again.
- Having no `sig` they count as not current, so their first login with this version looks at them;
  and a ledger that does not exist yet, for something that was applied before, makes `How` answer
  "adopt".
- Each thing is then judged against what v2 had set it to (the owner's rule, built 2026-12-01:
  "people also shouldn't have to do anything on new updates"; before that, everything that differed
  from the target was taken as the player's, which was only right while the data files were v2's):

| What is found | What happens |
| --- | --- |
| It has the target | It becomes `ours` |
| It is as v2 left it | It is LittleTurtle's: it gets the target the data files have now |
| v2 did not set it | New to LittleTurtle: saved first, then set |
| It differs from what v2 set | It becomes `theirs`. Not counted for the "left as you have it" sentence. Since 2026-12-02: where today's value is another one than v2's, an update is waiting for it, and that is said ("Updates that are waiting") |
| v2 set it and the data files no longer have it | Given back like any released thing, if it is still as v2 left it |

- **What v2 set** is kept frozen in `Modules/BaselineData.lua` (`ns.baseline`): v2's data files as
  they were, written by a script from `git show v2:Modules/<name>Data.lua` (the tables without their
  comments, the layout text byte for byte).
- Never edit it: the harness holds its signature.
- It holds data and not a list of ids, because some ids and values are only known at run time: each
  feature works them out with the code it uses for today's data (its `baseline(shared)` in
  `RegisterFeature`, which `Ledger:Before(id)` asks once).
- The layout: the print of v2's layout as the game converts it.
- The keys: v2's scheme with the modifiers the keys were last saved with, on the default keys of the
  last lookup.
- The landmarks: under the OneForAll profile in use.
- Where the baseline can't be worked out (no Edit Mode, no looked-up defaults, a feature without a
  `baseline`), everything that differs is the player's, as before.
- It is asked about only where v1 or v2 left a record (`legacy` and `was`): a feature that was
  switched off and on again with a later version has no ledger either, and there an installed layout
  or stored profile is the player's own, not replaced on sight.
- v1 set what v2 set, except in two places the features handle themselves: it had no part for
  OpenMap (a part without a backup table is not adopted but applied as new, and OneForAll's
  entrances with it), and its keybindings were the scheme alone (a `keys` backup: the baseline is
  then the scheme without the default keys).
- "Applied before" is, for the character's ledger, a record that is applied and has no `sig`; for
  the account's, that some character has such a record, or what the feature itself knows (`was`: a
  Map marks part has its backup table, the keybindings have a backup with `modifiers`, the installed
  layout or the stored OneForAll profile exists).
- What was never applied is not adopted but applied as new, in the same pass: a Map marks part
  without a backup table (OpenMap's, for everyone who was set up before OpenMap), OneForAll's
  entrances with it, and a value the stored OneForAll profile does not have at all.
- A ledger that is new is kept aside while the feature's apply runs and only saved when that went
  through (`Ledger:Commit`), and no feature saves another's while that one still has to be adopted
  (Map marks' landmarks are set from the OneForAll feature too): half a ledger would make the rest
  look new to LittleTurtle, and it would be set over what the player changed.
- A step that had failed under an earlier version is tried again once, since its record has no `sig`
  either.
- Such an account is not under the first-run rule (its mark is false): what the player had set
  in the other addons stays, as before 2026-12-02.
- What the two releases end up with at their first login with this version:
  - **v1** (set up before OpenMap was a dependency; keybindings bound over the player's own, with a
    backup of only the keys that were touched).
    - Layout, game settings, OneForAll profile and the four Map marks parts are taken as they are.
      The one exception is what today's data no longer has: the tutorials, as for v2.
    - Where OpenMap is loaded, its part is applied: its six settings, each saved first, and
      OneForAll's entrances off; that is the one chat line.
    - The keybindings stay exactly as v1 left them, and from then on are kept up to date in v1's own
      way (the scheme's keys only, no default key put back and no lookup of the defaults, each key's
      earlier command added to the `keys` backup the first time it is changed) until `/lt keybinds`
      turns the backup into a snapshot, as before.
    - The power bars and Questie's nameplate icons come in as for v2.
  - **v2**.
    - What v2 set is left as it is, and what the player had changed by hand shows in the help window
      as left to them.
    - What v2 set and today's data no longer has is given back: the two tutorial settings (the
      section after this one).
    - What is new since v2 comes in, each thing saved first, with the one chat line: the power bars
      on party and raid frames (Game settings), and Questie's nameplate icons off where OneForAll
      draws its quest marks (Map marks).
    - A character that was set up before OpenMap or Questie was installed gets that part, like a v1
      one.
  - A jump from v1 or v2 straight to any later version is judged the same way, against the frozen
    baseline: a target that changed in between is followed, and a hand change is still told apart.
    - What it can't tell: a setting this client did not have when v2 ran and has now, and a key the
      game refused under v2, read as changed by the player and are left until `/lt <feature>`.
  - A snapshot of the full-reset keybinding version (never released) is left as it is until
    `/lt keybinds` or the switch: what that version changed is only worked out then.

### A dropped setting in practice: the tutorials (2026-12-01)

- v1, v2 and v3-beta1 switched the game's tutorials off: `showTutorials = 0` and
  `showNPETutorials = 0` in `Modules/GameSettingsData.lua`.
- The owner took that out on 2026-12-01. The addon is "primarily optimized towards a better out of
  the box experience for players who will probably never hit level 60", so "we should actually
  probably not disable the tutorial by default".
- The two lines are gone from `Modules/GameSettingsData.lua`. LittleTurtle does not read, write,
  save or write down the two settings any more. `Modules/BaselineData.lua` still has them.
- Nothing else was built for it. It is the "no longer set" row of the two tables above
  (`Release`), reached through `LetGo` in `Modules/GameSettings.lua`.
- What a character gets at its first login with this version, in the pass after login, without a
  command:

| The character | The tutorials |
| --- | --- |
| Set up by v2 or v1 (no ledger) | What v2 set is known from the baseline. A setting that still reads `0` gets its saved value back |
| Set up by v3-beta1 (a ledger) | The ledger says LittleTurtle set them to `0`. A setting that still reads `0` gets its saved value back |
| New to LittleTurtle | Left as the game has them. Nothing is saved for them |
| Any of them, later | They are the player's alone. No apply, no `/lt settings` and no switch writes them |

- "Its saved value" is what the setting was before LittleTurtle. A setting that was already `0`
  then has nothing saved, and stays `0`. So tutorials that were off before LittleTurtle stay off.
- A setting the player has switched back on by hand reads `1`, which is not what LittleTurtle
  wrote. It is left, and its saved value goes.
- Either way the claim and the backup go. The Game settings switch does not put the tutorials
  back afterwards.
- What is said: the usual one line ("brought up to date: Game settings."). A v1 or v2 character
  gets that line anyway, for the power bars. A beta character with nothing to give back hears
  nothing. No line names the tutorials.
- Where the game keeps the two settings is not known for Forever (`unverified.md`). The mock keeps
  them with the account. Both ways work:
  - With the account: the first character that logs in gives them back, also one that is new to
    LittleTurtle.
  - Per character: each character gets its own back at its own login.
- What to know about the rule, found while this was built:
  - It gives back, it does not switch on. A character with no saved value keeps tutorials off.
    That is every character that was set up after LittleTurtle had been applied by hand before
    (the owner's own, see the last point of "Easy to break"): there the tutorials were already
    off when the backup was taken.
  - It can't tell "left alone" from "wanted". A player who was glad the tutorials were off, and
    never touched the setting, gets them back on.
  - A feature that is switched off is not looked at. That is right here: switching Game settings
    off had already put the tutorials back.
  - A give-back the game refuses (`SetCVar` returns false for a setting that reads fine) is not
    said. On a beta record the claim stays, and the next change tries again. On a v1 or v2 record
    it is not tried again, by itself or by `/lt settings`: the new ledger does not hold the
    setting. Its saved value stays in the backup, so switching Game settings off still writes it.
    This holds for every dropped thing of every feature, and was left as it is.
- Tests: "The tutorials" in `UPDATE OK`, and the page and README checks in `INTRO OK`
  (`testing.md`).

### What is said

- **What is said.**
  - A pass that brought something up to date prints one line: which features ("brought up to date:
    Game settings and Map marks."), then any that could not be, with the reason, then that what was
    changed by hand was left as it is; nothing at all when nothing was done.
  - What turned out to be the player's own is only mentioned when LittleTurtle had something new for
    the feature (its signature or revision changed) or changed something in it: when only the
    surroundings changed and nothing had to be done, it is the player who changed things.
  - The help window does not open (`applied` in `RunSetup` counts first applies only).
  - `ns:FeatureStatus` returns a kind, a word or two for page 1 and the lines for the feature's own
    page (nil when it is simply applied); the kind `stale`, in yellow, is "Applied, not up to date".
  - Under "Left as you have it:" each feature's page lists what is left to the player
    (`ns:Kept(key)`): the settings by name and the keys on one line (both cut short with "and N
    more", because the pages have to fit their window), the OneForAll values as a number, the Map
    marks sources by addon, an edited layout with "/lt layout installs the newer one" when the
    bundled one has changed since.

## The early phase

- Built on 2026-12-01 for the Other addons feature (`other-addons.md`). "These" in the
  first line are that feature's prompts.
- **The early phase.**
  - Most of these are decided before the pass.
  - A feature can name `early` in `RegisterFeature`; `Core/Boot.lua` calls `ns:RunEarly("loaded")`
    at LittleTurtle's ADDON_LOADED and `ns:RunEarly("login")` at PLAYER_LOGIN, for every feature
    whose switch is on.
  - At "loaded" the character is not known (the realm's name can be nil): only the account's ledger
    and backup may be touched, which is why `ns:Ledger(key, true)` and `ns:Kept(key, true)` no
    longer look at the character.
  - At "login" `ns:EarlyState(key)` makes the character's record.
  - A record made early has no status: it counts as not applied yet, the pass applies the feature as
    usual, and switching off before the pass still puts everything back.

## What is saved

- The backups, which hold what was there before LittleTurtle (the ledgers above hold what
  LittleTurtle set):

| Feature | With the character (`...features[key].backup`) | With the account (`LittleTurtleDB.account`) |
| --- | --- | --- |
| layout | `index`, `name`, `layoutType` of the layout that was active | `layout = { replaced = <the layout> }` only where a first run replaced a layout of LittleTurtle's name that was there before; otherwise nothing, the installed layout stays |
| keybinds | `snapshot`, `touched`, `clicks`, `modifiers`, when the character has its own bindings | `keybinds = { snapshot, touched, clicks, modifiers }` for the account's bindings |
| settings | `cvars` for per-character CVars; `bars[n] = false` for a bar that was hidden | `cvars` for the others |
| oneforall | `profile` (its name) and `live` (the live settings at the time, used if that profile is gone) | `oneforall = { stored = <the profile> }` only where a first run replaced a stored profile of LittleTurtle's name; otherwise nothing, the stored profile stays |
| mapmarks | `tracking[filter name]` = whether the game tracked that kind on the minimap; `unexploredOwn = true` where a first run switched the character's own OpenMap choice off | `mapmarks = { shortestpath = { level, switches, kinds }, questie = { key = value }, nameplates = { nameplateEnabled = value }, oneforall = { [profile name] = { lmFlight, lmTransport, lmDungeons } }, openmap = { key = value } }` |
| addons | `["spoken.HideFeedback"] = { was = value }` | `addons = { [ledger id] = { was = value } }`: what each thing held before it was written, an empty table when it held nothing. Also `["qp.<setting>"]` (a Questie profile of LittleTurtle's name a first run filled) and `["bg.replaced"]` (a Baganator profile of that name, whole) |

- The keybinding backup in detail (`snapshot`, `touched`, the two older kinds), and the kept
  default keys: `keybindings.md`.
- A map marks record's `parts`: `map-marks.md`.

## Easy to break

- The keybinding points are in `keybindings.md`, the Map marks points in `map-marks.md`, the
  help window's in `help-window-and-options.md`, the Other addons feature's in
  `other-addons.md`, party quest sharing's in `party-quest-sharing.md`.
- The first-run marks are decided once. A test that stands for an account of an earlier version
  sets them (`older()` in the harness); `legacy()` does it for v1 and v2.
- On a first run a thing that already holds LittleTurtle's value must be written into the
  ledger. Without that, a hand change the player makes later reads as "nobody set this", and
  the next login sets it.
- `ns:Ledger` makes and saves an empty ledger when it is asked for outside an apply. Code that
  only wants to look uses `ns:Ours`, `ns:Kept` and `ns:Missed`.
- Everything LittleTurtle does by itself goes through the ledger and only moves what is still
  LittleTurtle's (`force` false: the first apply on a character, a try again after a failure,
  bringing up to date).
  - So the first apply on another character only adds what is missing: it switches to an installed
    layout and a stored profile instead of replacing them (they may hold the player's tweaks), and
    leaves alone what the player has made of the account's bindings, settings and addons since
    another character set them. (The first-run rule does not change that: those things are in
    the ledger.)
  - `force` (the command, or the switch after a restore that could not be finished) replaces and
    sets.
- A setting that already has the bundled value is neither saved nor put back.
- Restore leaves alone what the player has moved on from: another active layout, another OneForAll
  profile, another binding set.
- The switches are for the account, the records per character: a character that is not logged in
  puts its things back at its next login.
- The ledger: a new one is only saved when the apply that filled it went through, and a mode that
  can be `false` (`how`) must not be chosen with `a and false or b`, which is `b` in Lua. The second
  is not theory: OneForAll's entrances were taken as they are on a v1 record for exactly that
  reason, until a test said so.
- Layout: an installed layout LittleTurtle has no note of (from v1 or v2, or after the feature was
  switched off and on) is compared with the bundled one and never replaced on sight.
- Restoring drops the account's ledger of the feature, also where the installed layout or the stored
  profile stays: switched on again, the feature looks at what is there afresh.
- `Modules/BaselineData.lua` is never edited. A new release does not add to it: it is what v2 set,
  and only v1 and v2 left records without a ledger.
- Upgrading from the setup-window version (`LittleTurtleDB.version` 1 to 2, `Core/Database.lua`):
  `setupShown` and `modules.Keybinds.applied` are dropped, the chosen modifiers and switched-off
  modules are kept, every character counts as not set up, and the flow runs once on each.
  - For someone who had applied LittleTurtle by hand before (the owner), what gets saved as "before"
    is LittleTurtle's earlier setup, so switching a step off returns to that and not to the game's
    defaults.
