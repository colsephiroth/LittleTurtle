# LittleTurtle Forever

A better out-of-the-box experience for World of Warcraft: Forever: the setup the game arguably
should have shipped with.

- On a character's first login it sets up the interface layout, the keybindings, game settings and
  a OneForAll profile, and makes each kind of mark on the map come from one addon.
- It answers the first-time questions of the addons it installs, so a new player is not met by a
  row of windows.
- Everything is on by default and always reversible. What was there before is saved first, and
  each step has a switch that puts it back.
- Updates need no action. A new version, or an addon that is installed or removed, is followed by
  itself at your next login. What you changed by hand stays as you have it.
- It pulls in a small set of recommended addons, and builds on them rather than repeating what
  they do.
- The turtle button on the minimap keeps the other addons' minimap buttons in one bar.
- A help window (`/lt help`) says what was set up.

## Requirements

- WoW: Forever 1.60.1 (interface 16001), and 1.60.2 (16002) when it goes live
- OneForAll (required)
- Spoken: English (`SpokenAll`, required)
- Auctionator, Questie, QuestieDB, Baganator, Shortest Path Forever, OpenMap, Forever Fishing,
  Auto Potion and GatherMate2. They are installed alongside, and LittleTurtle still loads without
  them. They stay on their own settings, except for the few that the Map marks step sets in
  Shortest Path Forever, Questie and OpenMap, and the first-time answers, fishing sound levels,
  tracker text sizes, width and height and the Baganator profile that the Other addons' setup step
  sets.
- Auto Potion keeps five macros up to date (AutoPotion, AutoManaPotion, AutoFood, AutoDrink,
  AutoBandage) in your general macros. It makes them at login when there is room. Nothing puts
  them on a bar or a key: drag the ones you want from `/macro`.
- GatherMate2 remembers where you pick herbs, mine ore, fish in a pool or open a chest, and marks
  the place on the world map and the minimap. It comes without its data pack, so it starts empty
  and fills in as you gather. Herb, ore and fishing marks show only on a character with that
  profession. Its options are `/gathermate`.

## Install

- Use the CurseForge app. It installs the addons above automatically.
- A manual zip download does not. Install them yourself (LittleTurtle needs the first two to load)
  and copy this folder to `World of Warcraft\_forever_\Interface\AddOns\LittleTurtle`.
- It is a big download. OpenMap is about 230 MB (600 MB on disk, nearly all of it map art).
  Spoken: English brings the English voice packs: about 3.1 GB for places, readables and quests,
  not counting the bosses pack.
- When you update a copy by hand, restart the game completely. This version added files
  (`Modules\BaselineData.lua`, `Modules\OtherAddons.lua`, `Modules\OtherAddonsData.lua`), and the
  game only picks up new files when it starts. `/reload` is not enough.

## What happens on first login

A few seconds after a character's first login, once the world has loaded and you are out of combat
(otherwise when combat ends), LittleTurtle applies these six steps in order:

| Step | What it does | What is saved first |
| --- | --- | --- |
| Interface layout | Adds a "LittleTurtle" layout to Edit Mode and switches to it | Which layout was active |
| Keybindings | Puts the keys the game binds by default back to their defaults, then applies the key scheme (see Keybindings) | Every keybinding you have, and the self-cast modifier |
| Game settings | Shows action bars 2 and 3 and sets the game options listed under Game settings | The old value of every option it changes, and whether the bars were shown |
| Quest and vendor helpers | Switches OneForAll to the "LittleTurtle" profile | The profile the character was on |
| Map marks | Gives each kind of mark one addon (see Map marks) | The old value of every setting it changes |
| Other addons' setup | Answers the other addons' first-time questions, sets Forever Fishing's sound levels and a few of Spoken's settings, and puts Questie and Baganator on a profile of their own (see Other addons' setup) | What each of those settings held, and the Questie and Baganator profile the character was on |

- Other addons' setup also acts earlier than that: while the game loads LittleTurtle and at login, which
  is when the other addons decide whether to show their first-time windows.
- Questie's profile follows a little later, when Questie has finished starting.
- Then the help window opens, once per character.
- A step that could not be applied says why. It is not tried again at every login. It is tried
  again when LittleTurtle is updated, when what it was missing has arrived, and with `/lt <step>`.
- Each step is applied once and then kept up to date (see Updates). A key or an option you change
  by hand afterwards stays as you set it.
- What the game keeps for the whole account is set up and backed up once, not again for each
  character: the account's key bindings, account-wide options, the installed layout, the stored
  OneForAll profile, and the settings of Shortest Path Forever, Questie and OpenMap.
- What it keeps per character is done on each character's first login: the active layout, the
  OneForAll profile in use, per-character options, the minimap tracking.

### If you already had some of these addons

You may have used Questie, Baganator, OpenMap, OneForAll, Shortest Path, Spoken or Forever Fishing
before LittleTurtle, with your own settings. On the first run you still get LittleTurtle's setup,
not a mix. What you had is saved first, and switching the step off gives it back.

- That covers what the other steps leave alone later on: a question you had already answered, a
  setting you had moved off its addon's default, Spoken's subtitles where you had dragged them,
  your own sound levels in Forever Fishing, a character's own choice for unexplored areas in
  OpenMap.
- A profile or layout that already has the name "LittleTurtle" (in Questie, Baganator, OneForAll
  or Edit Mode) gets LittleTurtle's values too. What it held is saved, and comes back when the
  step is switched off.
- "First run" means the first time LittleTurtle gets to a thing, on an account it has not set up
  before, or on a character that is new to it. Switching a step off and on again is a first run
  again.
- After that nothing is taken over again. What you change by hand stays (see Updates).
- An account that LittleTurtle v1, v2 or a v3 beta set up keeps the earlier way: there, what you
  had answered or set yourself in the other addons is left. `/lt defaults` gives such an account
  the same result as a first run.
- One exception, about sharing:
  - If you had told OpenMap not to share where you are, sharing stays off.
  - If you had answered QuestieTrace's question, your answer stays. LittleTurtle only ever
    answers it with "no".
  - The help window says so on the Other addons' setup page ("Location sharing: left off, as you
    had it").
  - OpenMap's "Send new pins to group" has no such question. It is switched on. If you switch it
    off later, `/lt defaults` leaves it off.

## The help window

`/lt help`, or the Show button at the top of the options.

- Page 1 lists every part with a word for where it stands.
- Then one page per part, in short lists.
- A page also says what could not be done and what was left as you have it:
  - "Not on this client": a game option this client does not have.
  - "Not set": an addon that is not loaded, or a part that failed.
  - "Left as you have it": what you changed by hand, which an update does not touch.
- A long list is cut short ("and 4 more"), and a long reason is cut with "...". The full reason
  was in chat when it happened.
- When something wants a reload, the window says so and offers a Reload UI button.
- It does not open by itself for an update. One line in chat says what was brought up to date.

## Updates

Updating LittleTurtle needs no action. Neither does installing or removing one of the addons it
works with. A few seconds after every login, out of combat, each step that is switched on and
applied checks two things:

- Has LittleTurtle's own setup for it changed (a new version sets something else)?
- Has what it works with changed (Questie or OpenMap installed or removed, a game option that did
  not exist before)?

If so, the step brings itself up to date, thing by thing:

| What LittleTurtle finds | What it does |
| --- | --- |
| Still as LittleTurtle set it | It gets the new value |
| Changed by you since | Left as you have it, and listed on the step's page in the help window |
| New to LittleTurtle's setup | What it was is saved first, then it is set |
| No longer set by LittleTurtle | It gets its saved value back, unless you have changed it since |

- One line in chat says which steps were brought up to date. The help window stays shut.
- A step that is switched off is never touched.
- When an update has a new value for something you changed, LittleTurtle can't give it to you
  without taking your change away. It leaves your change, and says so once in the same line:
  "Game settings has an update waiting for what you changed. /lt reconcile takes LittleTurtle's
  version."
  - The help window shows "Update waiting" for that step, and its page says what `/lt reconcile`
    would do.
  - `/lt reconcile` takes LittleTurtle's version of exactly those things. Everything else you
    changed stays as you have it.
  - Where LittleTurtle can only tell the whole apart, the whole is taken: a LittleTurtle layout
    you edited is replaced by the new one (your edits to it go), and a character you put on
    your own OneForAll, Questie or Baganator profile is put on LittleTurtle's.
  - It is said once per update. A later update that has another new value for something you
    changed says it again.
  - An update that changes nothing you touched says nothing about your changes.
  - `/lt <step>` and `/lt defaults` take the waiting update too, with everything else.
- A step that could not be brought up to date says so once. It is tried again at the next change,
  or with `/lt <step>`, not at every login.
- `/lt <step>` still means "all of it, now". It also sets what you had changed by hand in that step.
- `/lt defaults` does that for every step that is switched on, as on a first run: everything is
  set back to LittleTurtle's setup, also the other addons' questions and a profile or layout
  called "LittleTurtle". What you had before LittleTurtle stays saved, so switching a step off
  still gives that back. A step that is switched off stays off. The sharing exception holds
  (see "If you already had some of these addons").

For each step that means:

- **Interface layout:** a newer bundled layout replaces the installed "LittleTurtle" layout only
  while that is still exactly what LittleTurtle installed. One you changed in Edit Mode is kept,
  and the help window says that `/lt layout` installs the newer one. A character you put on
  another layout stays on it.
- **Keybindings:** each key on its own. A key that still holds what LittleTurtle bound gets the new
  action. A key you bound to something else stays. The game's default keys are not looked up again
  for this.
- **Game settings:** each option and each of the two action bars on its own.
- **Quest and vendor helpers:** each value LittleTurtle wrote into its profile on its own. What OneForAll
  added to the profile and what you changed in it stay. The help window counts those.
- **Map marks:** each setting on its own, and the parts follow the addons:
  - Questie or OpenMap arrives after the setup: its part is set.
  - OpenMap goes away, or you switch its dungeon entrances off: OneForAll draws the entrances again.
  - OneForAll's quest marks on nameplates go off: Questie's come back.
- **Other addons' setup:** each answer on its own. An addon that arrives later has its questions answered
  at your next login. Forever Fishing's levels are written again when Forever Fishing has reset
  them. Each value of Questie's profile on its own. The Baganator profile is yours once it is
  made: an update does not change it.

### Coming from v1 or v2

Those two releases kept no note of what they had set. LittleTurtle keeps what v2 set instead
(`Modules\BaselineData.lua`, never changed), and at your first login with a later version it
judges each thing against that:

| What it finds | What it does |
| --- | --- |
| Still as v2 left it | It is LittleTurtle's. It gets the new value if the setup has changed since |
| Not something v2 set | New: what it was is saved first, then it is set |
| Different from what v2 set | You changed it. It is left. Nothing is said about it, unless today's setup has another value for it than v2 had: then an update is waiting for it (see Updates) |

- Nothing is applied again as a whole.
- So what is new since v2 arrives by itself: the power bars on party frames, Questie's nameplate
  icons going off, and OpenMap's part for a character that was set up before OpenMap was installed.
- What v2 set and LittleTurtle no longer sets is given back: the tutorials get the value they had
  before LittleTurtle, unless you have changed them yourself since.
- The Other addons' setup step is new as a whole. It is applied at your first login with it, and only
  answers what you have not answered yourself.
- Questie and Baganator get their "LittleTurtle" profiles at your next login, also on a character
  that is already set up, and the townsfolk pins v2 had switched off in your own Questie profile
  come back there. That holds for a setting a later version adds too: no command is needed.
- A v1 setup keeps v1's keybindings, which did not put the game's default keys back, until
  `/lt keybinds`. That includes the sound toggle on `Ctrl-S`.

## Undoing it

- Every step is a switch under "Set up for you" in the options (Options > AddOns > LittleTurtle, or
  `/lt`).
- Switching one off puts back what was there before: the layout that was active, every key
  LittleTurtle changed, the old value of each option, the OneForAll profile, who drew which mark,
  the other addons' questions unanswered again, and the Questie and Baganator profile the
  character was on.
- Switching it on again saves what is there at that moment and applies the step again.
- `/lt restore <step>` and `/lt restore all` do the same as switching off.
- The switches are for the whole account. A character you are not logged in on puts its own things
  back the next time it logs in.
- The LittleTurtle layout and the LittleTurtle profiles of OneForAll, Questie and Baganator stay
  installed, so you can still pick them by hand. Where one of that name was there before
  LittleTurtle, it holds what it held then again.
- A layout or OneForAll profile you have chosen yourself since is not changed back.
- Nothing is changed in combat. It waits until combat ends and says so in chat.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options |
| `/lt help` | Open the help window |
| `/lt restore <layout\|keybinds\|settings\|oneforall\|mapmarks\|addons\|all>` | Switch a step off and put back what was there before |
| `/lt layout` | Switch the step on and apply it again now: the layout is put back to the bundled version and activated |
| `/lt keybinds` | The same for the keybindings. `/lt keybinds bar1=none bar2=ctrl bar3=shift extra=alt` also sets the modifiers (any of the four) |
| `/lt settings` | The same for the game settings and the extra action bars |
| `/lt oneforall` | The same for OneForAll: its LittleTurtle profile is put back to the bundled version |
| `/lt mapmarks` | The same for the map marks |
| `/lt addons` | Switch Other addons' setup on, answer what is still open, and set its settings again (see Other addons' setup) |
| `/lt defaults` | Set everything back to LittleTurtle's setup: every step that is switched on is applied again as on a first run (see Updates) |
| `/lt reconcile` | Take LittleTurtle's update for what you changed, and nothing else (see Updates) |
| `/lt share` | Offer the quests for the area you are in to the party (or all of them: see Party quest sharing) |
| `/lt buttons` | List the minimap buttons the turtle button holds |
| `/lt list` | Show modules and whether they are on |
| `/lt enable\|disable\|toggle <module>` | Switch a module (for a setup step: apply it, or put back what was there) |
| `/lt commands` | List the commands in chat |
| `/lt debug` | Toggle debug messages |

## Options

`/lt` opens the options (Options > AddOns > LittleTurtle). There are two pages.

The main page has only on/off switches and two buttons:

| Row | What it is |
| --- | --- |
| What LittleTurtle set up [Show] | Opens the help window |
| **Set up for you** | |
| Interface layout | The layout step. On means applied and kept up to date. Off puts back what was there before. The same holds for the five below |
| Keybindings | The keybinding step |
| Modifier keys [Change] | Opens the Keybindings page |
| Game settings | The game settings step |
| Quest and vendor helpers | The OneForAll profile (see Quest and vendor helpers) |
| Map marks | The map marks step |
| Other addons' setup | The other addons' first-time answers (see Other addons' setup) |
| **Minimap buttons** | |
| Turtle button | Shows or hides the turtle button |
| Keep other buttons behind it | The other addons' minimap buttons behind the turtle button |
| **Party quest sharing** | |
| Share quests with my party | Sharing on or off, the same switch as the question mark button's right-click |
| Share button on new quests | A Share button for each quest you accept |
| Only quests for this area | The question mark button and `/lt share` offer the quests for the area you are in, not the whole log |
| Question mark button | Shows or hides the question mark button |
| **Tooltip** | |
| Hide the mouse tooltip at once | At your mouse, the tooltip goes away as soon as you point elsewhere (see Quest and vendor helpers) |
| Hide the tooltip's health bar | The health bar under a unit's tooltip is not shown. It works by itself, whatever the row above says |

- A row that depends on another sits under it, and is grey while that one is off: Modifier keys
  under Keybindings, Keep other buttons behind it under Turtle button, Share button on new quests
  and Only quests for this area under Share quests with my party.
- The Keybindings page (LittleTurtle > Keybindings in the list on the left, or the Change button)
  has a dropdown each for Action bar 1, Action bar 2, Action bar 3 and the Pet/Stance/Totem bar:
  None, Ctrl, Shift or Alt. They are grey while Keybindings is off.
- Debug messages are not on the page. `/lt debug` switches them.
- On a game version without sub-pages the four dropdowns sit under Keybindings on the main page.

## Interface layout

- Adds a layout called "LittleTurtle" to Edit Mode and switches the character to it. It moves the
  action bars, unit frames and other parts of the interface.
- Your own layouts are kept. The LittleTurtle layout stays in Edit Mode's list when you switch the
  step off.
- Switching it off goes back to the layout the character used before.
- The layout was made on one screen size, so some frames may sit a little differently on yours.
  Move them in Edit Mode.
- `/lt layout` puts the layout back to the bundled version. That also replaces a layout you
  changed in Edit Mode.
- A layout called "LittleTurtle" that was there before the first run is replaced by the bundled
  one. It is saved first, and is back in its place when the step is switched off.
- The swing timer's bars show only in combat (see Game settings).
- From the bottom of the screen up, in the middle: the action bars, the party frames, the cast bar
  just above them, and Spoken's subtitles just above the cast bar.
  - The party frames and the cast bar are in the middle of the screen, over the action bars. The
    party frames stay there with two players or five, and on a screen of any width.
    - If you save the layout in Edit Mode, the game pins the party frames by their left end
      again: a smaller party then sits to the left. `/lt layout` installs LittleTurtle's again.
  - An earlier version had the cast bar higher. A LittleTurtle layout you have not changed gets
    the new place at the next login. One you changed keeps its own; `/lt reconcile` or
    `/lt layout` installs the new one.
- It wants a reload. The help window offers one.

Group loot rolls:

- The game stacks the roll frames at the bottom centre, which is where the layout has the action
  bars. They are not part of Edit Mode, so the layout can't move them.
- While the step is on and the LittleTurtle layout is in use, LittleTurtle puts them in a column
  above your player frame instead: the first roll just over it, each further one above the last.
- That also holds for a LittleTurtle layout you changed in Edit Mode. If you moved the player
  frame, the column stays where the frame was.
- With any other layout, or with the step off, the game places them as it always does.
- Nothing is saved for this.

## Keybindings

How the step is applied, every time:

1. The first time only, it saves every keybinding you have: each key and what it does, also keys
   bound to a macro, a spell, an item or a button of another addon, and the self-cast modifier.
2. Every key the game itself binds by default is put back to its default action.
3. LittleTurtle's keys are bound on top, and the result is saved.
4. What the game binds by default on `W`, `A`, `S`, `D` or `Space` together with Ctrl, Shift or
   Alt is unbound (see The sound toggle below).

What that means for your own keys:

- A key the game does not bind by default, and that LittleTurtle does not use, stays as it is:
  bound by you to a command, a spell, a macro or an item, or bound by another addon.
- "LittleTurtle uses it" includes the commands it moves or leaves without a key. They lose every
  key they had, also one you gave them: the six in the table further down, the keys that flip
  action bar pages, and the pet bar's default keys.
- A key you bind by hand after the setup stays. The exception is a key the game binds by default
  or one of LittleTurtle's keys: the next apply overwrites it (a modifier change, or
  `/lt keybinds`).
- An update of LittleTurtle is not such an apply. It leaves every key you bound by hand as it is.

Switching Keybindings off:

- Every key LittleTurtle changed goes back to what it had in step 1, or is unbound if it had
  nothing. A default key you had unbound is unbound again.
- The self-cast modifier is as it was.
- Every other key stays as it is at that moment, also the keys you or an addon bound since.

The sound toggle:

- The game binds `Ctrl-S` to its sound toggle, which switches sound effects and ambience off
  and on. With action bar 2 on Ctrl, it is easy to hit while moving backward.
- So LittleTurtle unbinds it. `Ctrl-S` then moves you backward like `S`.
- The same holds for anything else the game binds by default on a movement key (`W`, `A`, `S`,
  `D`, `Space`) held with a modifier that one of your bars uses.
- A key you or another addon bound there yourself is left alone.
- `Ctrl-M`, the music toggle, stays.
- Switching Keybindings off puts the sound toggle back on `Ctrl-S`.
- If your sound effects and ambience are silent, switch them back on in the game's audio
  options.

How it knows the game's defaults:

- It loads them once, reads them, and loads your own keybindings again straight away, without
  saving in between. It remembers them until the game is patched.
- If your keybindings do not come back exactly as they were, it stops with an error. Your saved
  keybindings are in force, and nothing is bound or saved.

Why only the default keys (the owner, 2026-11-30): so that LittleTurtle does not get in the way of
other addons or of the rest of your keybindings. An earlier version, never released, reset every
key first.

### The keys

Every action bar uses the same twelve keys, and each bar has its own modifier. With the
LittleTurtle layout an action bar is four buttons wide and three rows tall, and the keys sit on it
the way they sit on the keyboard:

| Row on screen | Keys | Buttons |
| --- | --- | --- |
| Top | `1 2 3 4` | 9 to 12 |
| Middle | `Q E R F` | 5 to 8 |
| Bottom | `Z X C V` | 1 to 4 |

- The game fills those bars from the bottom row up, which is why button 1 is on `Z`.
- With another layout the keys stay on the same buttons, so the rows may read differently.

You choose the modifiers on the Keybindings page of the options (the Change button under
Keybindings), or with `/lt keybinds`:

| Bar | Default modifier |
| --- | --- |
| Action bar 1 | none |
| Action bar 2 (bottom left) | Ctrl |
| Action bar 3 (bottom right) | Shift |
| Pet, stance or totem bar (first eight buttons) | Alt |

- Each modifier is used by one bar, so choosing one that is taken swaps the two.
- While Keybindings is on, a change binds the keys again straight away. The keys of the old
  modifiers go back to what they were before LittleTurtle, then the keys are bound with the new ones.
- The keybindings saved the first time are kept, so switching Keybindings off later still returns
  the keys you had before LittleTurtle.

The last row follows your class:

- Those bars are a single row, so their first eight buttons take `1 2 3 4 Q E R F` from left to right.
- A key can hold only one binding. So those keys drive the pet bar on hunters and warlocks, the
  totem bar on shamans (where the game has one), and the stance bar on every other class.
- LittleTurtle points them at the right bar at every login, while Keybindings is switched on.
  These are temporary bindings that are never saved. They stop when you switch Keybindings off.
- The help window calls that row "Pet/Stance/Totem" on every character.

The rest of that row's layer (`Z X C V`, and `G` and `T`) holds what the bar keys used to do. With
the default Alt:

| Key | What it does |
| --- | --- |
| `Alt-Z` | Hide the interface |
| `Alt-X` | Sit, or move down |
| `Alt-C` | Character window |
| `Alt-V` | Show enemy nameplates |
| `Alt-G` | Target last hostile |
| `Alt-T` | Reply to a whisper |

- They move with the row's modifier.
- If you give that row no modifier, `G` stays Interact and target last hostile has no key.

The step also:

- binds `G` to interact with your target, and `A` and `D` to strafe instead of turn
- binds mouse button 5 to ping, and takes ping off the key the game gives it
- unbinds `5` to `=`, the keys that flip action bar pages, and the default pet bar keys
- unbinds the game's sound toggle on `Ctrl-S` (see The sound toggle above)
- turns self-cast on a modifier key off, so every modifier is free for a bar
- leaves sheathe weapon without a key

## Game settings

Shows action bars 2 and 3 (bottom left and bottom right), and sets these options:

- auto-loot
- enemy nameplates
- class colours on enemy nameplates
- class colours on friendly nameplates
- health and mana text
- health and mana as number and percent
- experience bar text
- target of target
- cooldown countdown numbers
- combined bags
- free bag slot count
- swing timer
- quest levels in the quest log
- class colours on raid frames
- power bars (mana, rage, energy) on party and raid frames
- power bars for every role, not only healers
- floating combat text
- interact key
- interact icon on herbs, ore and other objects
- action targeting
- camera follows only sideways while moving
- your silhouette when something hides you
- mature language filter off
- quick-join requests accepted by themselves
- Relaxed Ping mode
- sound while the game is in the background
- 128 sound channels
- music at 100%
- ambience at 100%
- no Lua error pop-ups

Good to know:

- Only what had another value is changed. Switching Game settings off sets those back, and hides
  an action bar that was hidden before.
- An option this client does not have is skipped. The help window lists it under "Not on this
  client".
- The swing timer shows only in combat. Game settings switch it on, and the LittleTurtle layout
  says when it shows. To change that: Edit Mode, click a swing bar, "Visibility" (Always, In
  Combat or Hidden).
  - An earlier version showed it all the time. A LittleTurtle layout you have not changed is
    replaced by the new one at your next login. One you changed in Edit Mode is left: set
    Visibility there yourself, or use `/lt layout`.
- The power bars are one game setting for party and raid frames alike. The LittleTurtle layout
  uses raid-style party frames, which show no mana, rage or energy bar without it.
- Some options only show after a reload. The help window offers one.
- Tutorials are left as the game has them. Earlier versions switched them off. Where one did, they
  come back at your next login, unless you have changed them yourself since.
- `/lt settings` sets all of them again, also the ones you changed by hand.
- Left out on purpose: graphics, frame rate, and what OneForAll manages itself (camera zoom, loot
  outline).

The last thirteen in the list, in the game's own words:

| In the list | In the game's options | Set to |
| --- | --- | --- |
| interact key | Controls > "Enable Interact Key" | on, for keyboard and gamepad. The key is `G` |
| interact icon on objects | no option in the game (`SoftTargetIconGameObject`) | on. The game then gives herbs, ore and other objects a nameplate, which OneForAll's sparkle on herbs and ore needs |
| action targeting | Combat > "Enable action targeting" | on, for keyboard and gamepad |
| camera | Controls > Camera > "Camera following style" | only horizontal while moving |
| silhouette | Combat > "Show silhouette when obscured" | on |
| language filter | Social > "Mature language filter" | off |
| quick-join | Social > "Auto accept quick-join requests" | on |
| ping | Ping System > "Ping mode" | Relaxed ping: press the ping key, then click to ping, or click and drag for the wheel |
| sound in the background | Audio > "Sound in background" | on |
| sound channels | Audio > "Audio channels" | 128 |
| music, ambience | Audio > "Music", "Ambience" | 100% |
| Lua errors | no option in the game | the error window does not pop up. `/console scriptErrors 1` shows it again |

- The sound settings and the ping mode are kept for the computer, not for the account or the
  character. LittleTurtle saves what they were once, not once per character.
- Music and ambience are not touched while Forever Fishing's fishing bar is open: it holds them
  down itself then. They are set at your next login outside it. Switching Game settings off while
  you fish puts the rest back and says that these two wait; do it again after fishing.
- Music and ambience at 100% are the levels outside fishing. While you fish they are at 20% (see
  Other addons' setup).
- The game's coordinates on the map and the minimap are switched off by Map marks, not here.
- The interact key and the interact icon on objects are what OneForAll's sparkle on herbs and ore
  needs. OneForAll switches both on itself the first time the sparkle is on. LittleTurtle sets
  them too, to the same values, for installs where OneForAll took that first time as done (an
  earlier LittleTurtle profile said so by mistake).

## Quest and vendor helpers

Switches OneForAll on the character to the "LittleTurtle" profile. It turns on, among others:

- automatic quest accept and turn-in
- selling junk and repairing
- the loot feed
- quest marks on nameplates: a sword or a bag with your progress ("3/10")
- node glow, and quest sparkles
- movable windows
- class colours, the durability display, quick loot, and its other quality-of-life options

Good to know:

- It takes effect after a reload. The help window offers one.
- Switching the step off switches back to the profile the character was on before.
- The LittleTurtle profile stays in OneForAll's Settings > Profiles, where you can also switch by
  hand. So does your old profile.
- `/lt oneforall` puts the profile back to the bundled version.
- OneForAll's own free-slot count on the bags is off in the profile. The game's own count is used
  instead (Game settings).
- The profile shows the tooltip at your mouse. There LittleTurtle hides it at once when you point
  elsewhere: the game would hold it for about a second and then fade it.
  - In the game's corner the game's slow fade stays. With the profile that is in dungeons, raids
    and battlegrounds, and wherever you switch OneForAll's "Tooltip at the mouse" off.
  - It is the "Hide the mouse tooltip at once" switch in the options. Off is the game's fade again,
    at once. It is not part of the profile, and saves nothing.

## Map marks

Several of the addons draw the same marks. The Map marks step gives each kind one source:

| Mark | Drawn by |
| --- | --- |
| Town services: innkeepers, repair, banks, mailboxes, the auction house, class and profession trainers, weapon masters | Shortest Path Forever, on the map and the minimap |
| Flight masters | Shortest Path Forever on the map, the game's own tracking on the minimap |
| Quest givers, on the map and the minimap | Questie |
| Quest turn-ins, on the map and the minimap | The game's own markers (Questie's turn-in icons are off: see Turn-ins below) |
| Quest objectives on the map | The game's objective areas and Questie's objective icons, both (see Quest objectives below) |
| Quest progress on nameplates | OneForAll |
| Dungeon and raid entrances | OpenMap when it is installed, otherwise OneForAll |
| Zone transitions, library books, guild members | OneForAll |
| The map itself: every zone joined into one map that zooms from the whole world down to street level | OpenMap, with unexplored areas hidden |

What the step sets for that, addon by addon:

- **Shortest Path Forever**
  - "Town service icons" to All towns
  - repair on; stable masters, transmogrifiers, battlemasters and the vendor kinds off
  - a choice on its map filter menu that says the opposite is cleared
  - its "Nearby services" button on the map off. The Nearby services tab on the map's right
    side stays and opens the same list
- **The game's minimap tracking** (per character)
  - flight masters on
  - low-level quests on (the game calls them trivial quests)
  - innkeepers, repair, bankers, mailboxes, auctioneers, class trainers and profession trainers off
  - stable masters, battlemasters and tracking spells are not touched
- **Questie**
  - its flight master, innkeeper and mailbox pins off
  - its quest icons on nameplates off, while OneForAll draws its own quest marks there
  - low-level quests shown ("Show all low level quests" in its General options). Their "!" is
    grey
  - its turn-in icons off ("Completed Quests" in its Icons options), because the game shows its
    own
  - these go into Questie's "LittleTurtle" profile while the Other addons' setup step is on (see
    there), and into the profile in use while it is off
  - its icon on the target frame is not touched
  - its quest icons on the map are drawn on top of the other marks (no setting: see below)
- **OneForAll**
  - its flight master landmarks off
  - its boat, zeppelin and tram landmarks off
  - its dungeon and raid entrances off, but only while OpenMap draws them
- **OpenMap**
  - its icons for flight masters, boats, zeppelins and guild members off
  - its dungeon and raid entrances on
  - unexplored areas hidden
  - and thirteen of its menu's own choices (see OpenMap's own settings below)
- **The game's coordinates**
  - on the map for you and for the cursor, and at the minimap: off (see Coordinates below)
- **Shortest Path Forever's guidance**
  - the arrow's label: the distance, without the time left (v3 and v4 showed both)
  - the journey tracker loose at the top left of the screen, and locked (see The journey
    tracker below)
  - the key to plan a journey: Alt (see Planning a journey below)

Why it is split this way:

- Shortest Path Forever draws the town marks because one of its settings covers both the map and
  the minimap.
- OpenMap is there for the map, not for a second set of icons. Its flight masters, boats and
  zeppelins also have to go for another reason: wherever OpenMap shows one, Shortest Path Forever
  hides its own pin.
- With them off, Shortest Path's pins, routes and town marks show on OpenMap's map as they did on
  the game's, and so do Questie's and OneForAll's.
- OpenMap's own townsfolk icons are off unless you switch them on in its menu.
- What stays OpenMap's, because nothing else draws it: friends on the map, your party across the
  whole map, your own arrow, the zone levels in its hover text and its map pins.
- OpenMap's entrances show a level range and open its own map of the dungeon when clicked. So with
  OpenMap its entrances are on and OneForAll's are off. Without OpenMap, OneForAll draws them as
  before and its setting is not touched.
- OpenMap shows the whole map by default, explored or not. The step hides unexplored areas, as the
  bundled OneForAll profile does on the game's own map.
- OneForAll and Questie both mark quest mobs on their nameplates. The owner prefers OneForAll's,
  so Questie's go off.

Quest marks on nameplates, in detail:

- Questie's go off only while OneForAll's quest marks are on for the character. The LittleTurtle
  profile has them on.
- If OneForAll's are off, Questie's are left alone, so nameplates are not left without quest marks.
- If you switch OneForAll's off later, Questie's come back at your next login.
- Questie has one setting for the whole account. A character whose OneForAll draws no quest marks
  brings Questie's back for every character. Another character then shows both until
  `/lt mapmarks`.

Good to know:

- Nothing at all is changed unless Shortest Path Forever and QuestieDB are both loaded. Switching
  the other marks off with nothing in their place would only remove marks. The help window then
  says "Needs Shortest Path", and the step is applied at the first login that has both.
- Without Questie or OpenMap the rest is still applied. If one arrives later, its part is set at
  the character's next login.
- If you disable OpenMap later, OneForAll gets the entrances back at your next login. Until then
  nobody draws them, and the help window says so.
- If you disable Shortest Path Forever later, the town marks are missing. The help window says so.
  Enable it again, or switch Map marks off.
- OpenMap's setting for unexplored areas is one for the account. A character's own choice ("Only
  for this character" in OpenMap's menu) is switched off on that character's first run, so that
  the account's value shows, and comes back when Map marks is switched off. One you make later
  is kept, and the help window says so.
- A second character does not set the account's addons again. It only sets its own minimap
  tracking.
- Switching Map marks off puts every setting back on what it was before. `/lt mapmarks` sets them
  all again.
- Which kinds are on is a list in `Modules\MapMarksData.lua`.

The Nearby services button:

- Shortest Path Forever puts a button on the map and a tab beside it. Both open Nearby
  services, so the button goes.
- The button's right-click menu (which services show on the map) goes with it. The same
  choices are in the map's filter menu and in Shortest Path's settings.
- To have it back and keep the rest: tick "Show the Nearby services map button" in Shortest
  Path's settings. LittleTurtle leaves a setting that you changed.

Low-level quests:

- Questie and the game both leave out quests far below your level. The step shows them, so a
  zone you outlevelled still shows what is left to do there. Expect a grey "!" in every lower
  zone.
- If you had picked a level range in Questie, switching Map marks off gives it back.
- To hide them again and keep the rest: untick "Trivial Quest" in Questie's menu and "Trivial
  Quests" in the game's tracking menu. LittleTurtle leaves a setting that you changed.

Turn-ins:

- Questie's turn-in icons are off because the game shows its own, on the map and the minimap.
  The game shows them while its quest markers are on, which the Other addons' setup step keeps.
- Questie's quest givers and objectives are not touched.
- To have Questie's back and keep the rest: tick "Completed Quests" in Questie's Icons options.
  LittleTurtle leaves a setting that you changed.
- Switching Map marks off turns them back on.

Planning a journey:

- Alt-click a quest icon or any spot on the map to plan a journey with Shortest Path Forever.
- On the minimap, Ctrl-click a quest icon.
- Shift-click no longer plans one. On a quest icon it stays Questie's: on a "!" it offers to
  hide that quest.
- Alt-click on one of OpenMap's own map pins still deletes the pin.
- To plan with Shift again: "Key to plan a journey" in Shortest Path's settings, under
  Guidance. LittleTurtle leaves a setting that you changed.

Quest icons on top:

- On the map, Questie's quest icons are drawn over the other addons' marks and the game's own,
  and under your own arrow. Turn-ins are over available quests, and those over the rest.
- Questie has no setting for this. From Questie 12.21.0 on, LittleTurtle asks Questie through
  its public map functions to draw its quest icons that high, and Questie keeps its own order
  among them. With an older Questie, LittleTurtle raises each icon right after Questie has drawn
  it. Either way nothing is saved and nothing has to be put back. Switching Map marks off gives
  the icons Questie's own order again at once.
- OpenMap asks Questie for its own levels the same way. LittleTurtle only ever asks for higher
  ones, leaves Questie's town icons where OpenMap put them, and gives OpenMap's levels back when
  Map marks is switched off.
- On the game's own map (without OpenMap) the arrow is lower. The icons then go just under it,
  which leaves OneForAll's landmarks and Shortest Path's journey stops over them.
- The game's own quest badges on the map are not moved.
- On the minimap Questie's icons are over every other mark already. The game draws your arrow
  under all addon icons there, and no addon can change that.
- If a later Questie works differently inside, this does nothing, and the help page no longer
  says "Quests draw on top of other marks".

Quest objectives:

- Both draw them: the game its objective areas, Questie its objective icons, in a colour per
  quest. The owner uses both.
- Until 2026-12-02 LittleTurtle gave Questie's "Blizzard Objectives" answer, which switched
  Questie's icons off. An install from then gets Questie's icons back at its next login, where
  they are still as LittleTurtle had set them.
- The help window's Map marks page reads who draws them, from Questie's settings and the game's:
  the game, Questie, both or neither.
- You can change it at any time under Icons in Questie's options ("Objectives"), and the game's
  areas under Options > Interface.

OpenMap's own settings:

| In OpenMap's menu | Set to |
| --- | --- |
| Your arrow over everything | on |
| Quests from every zone | off |
| Say when OpenMap has an update | off |
| Send new pins to group | on. See Pins shared with your group |
| Auto-add group's pins | on. See Pins shared with your group |
| Coordinates | off |
| Other addons' icons rest while zooming | on |
| Fade while moving | 80% |
| Soften and add paper grain | on |
| When reopening the map | Center on player, keep zoom |
| Show places to explore | on |
| OpenMap's minimap button | on. The turtle button collects it like any other |
| Responsive ocean & border | on |

- They are the owner's own choices in OpenMap's menu. Each is saved first and goes back when
  Map marks is switched off. One you change in OpenMap's menu is yours and is left.
- "Show places to explore" draws a gold outline and a pin for each part of a zone you have not
  found yet. Unexplored areas themselves stay hidden.
- With "Say when OpenMap has an update" off, OpenMap also stops adding its version number to
  what it sends to your group, guild and friends.

Pins shared with your group:

- "Send new pins to group" is on. When you drop a pin on OpenMap's map and close its card, OpenMap
  sends it to everyone in your party or raid: where it is, its colour and the note you typed. It
  tells you in chat each time.
- "Auto-add group's pins" is on. Pins that members of your party or raid send are added to your
  pins without asking.
- Nothing is sent outside a party or raid, and only pins you drop from then on.
- To switch either off: OpenMap's menu > More > Sharing. OpenMap's menu is its button on the map,
  or `/openmap`. LittleTurtle leaves it off after that.

Coordinates:

- The owner wants none anywhere. Off: OpenMap's coordinate bar, the game's own coordinates on
  the map (yours and the cursor's) and at the minimap, and Questie's on the map (in its
  profile, see Other addons' setup).
- OpenMap holds the game's two map coordinates off by itself while its own bar shows, and keeps
  your values aside. LittleTurtle switches the game's off only after OpenMap has let go, so what
  it saves is your value.
- If OpenMap has not let go yet (its map is not built), the two wait for your next login.
  LittleTurtle says so in chat.
- To have them back and keep the rest: Options > Interface > Map Coordinates, or "Coordinates"
  in OpenMap's menu. LittleTurtle leaves a setting that you changed.

The journey tracker:

- Shortest Path Forever lists your journey in a column that the Forever addons share. It
  normally hangs under the quest tracker.
- The step puts it at the top left of the screen and locks it, so a drag on its header no
  longer moves it. It is done through the tracker's own functions.
- To move it: Shortest Path's settings > Guidance > Tracker > "Lock the tracker" off, then drag
  a header. LittleTurtle leaves a place you chose.
- Switching Map marks off puts it back under the quest tracker, or where you had dragged it,
  and unlocks it if it was unlocked.
- "Only my professions" is not set.

OpenMap's first question ("Choose your map"):

- The Other addons' setup step answers it for you with "OpenMap", which changes nothing. You only see
  the question when that step is off.
- Its other answer, "Classic", switches OpenMap's dungeon entrances off again. With OneForAll's off
  as well, none are drawn for the rest of that session.
- At your next login LittleTurtle takes OpenMap's switch as your choice and lets OneForAll draw the
  entrances. `/lt mapmarks` switches OpenMap's back on instead.
- "Classic" also hides the zone levels and the level ranges under the entrances.

What nobody draws under this split, because only Questie can and its pins for them are off unless
you switch them on in Questie's own menu:

- riding trainers
- hunter pet and warlock demon trainers
- spirit healers
- profession stations (anvil, forge, alchemy lab)

## Other addons' setup

The addons LittleTurtle installs each greet a new player with a window, a question or a line in
chat. The Other addons' setup step answers them before they are asked. It also sets things nobody
asks about: Forever Fishing's sound levels, a few of Spoken's settings, and a profile each for
Questie and Baganator:

| Addon | What it would show or do | What LittleTurtle sets |
| --- | --- | --- |
| OneForAll | Its setup window, a few seconds after login | The window is marked as seen, and nothing in it is switched on. Its "Recommended settings" button would undo parts of LittleTurtle's setup. `/ofa setup` opens it |
| OneForAll | "Noteworthy changes", after an update | It does not open by itself. `/ofa news` opens it |
| Questie | "Welcome to Questie": how to show quest objectives | Marked as answered. The game keeps drawing its objective areas, and Questie draws its objective icons too (Blizzard objectives and Questie's, both) |
| Questie | A bubble that says its Journey has been rebuilt (Questie 12.22.0 and later) | Marked as seen. The hints inside the Journey still show when you open it |
| QuestieTrace, which comes with Questie | A question: may it collect gameplay data? | data collection: no. `/qlt consent` asks again |
| OpenMap | "Choose your map", the first time the map opens | "OpenMap", which changes nothing |
| OpenMap | "Share where you are", the next time | Yes. See below |
| OpenMap | "What's new" in chat and a pulsing button, after an update | Marked as seen |
| Spoken | "Welcome to Spoken" | Marked as seen |
| Spoken | An invitation in chat to rate voices, at every login | Hidden |
| Spoken | A line in chat when someone in your guild or group has a newer voice pack (Spoken 3.15.0 and later) | Hidden |
| Spoken | A question: should NPCs greet you in Spoken's voices? (Spoken 3.17.0 and later, with a voice pack that has greetings) | Marked as asked. NPCs keep the game's own greetings. To change that: Spoken's options > Gossip > "NPC Greetings in Spoken's Voices" |
| Spoken | A warning after two slow reloads in a row that large voice packs may be the cause (Spoken 3.17.0 and later) | Its own "Don't Show Again" |
| Spoken | Reads a quest's lines again on every character | "Read Quest Lines Once per Account" on |
| Spoken | A story panel beside the map, and places you found before read out again | "Show Story Beside Map" off, "Include Places Found Before" off |
| Spoken | Keeps reading a book after you close it | "Stop When Book Closes" on |
| Spoken | Its subtitles sit over the party frames of LittleTurtle's layout, and can be dragged by accident | Moved to just above the cast bar, and "Lock Position" on |
| Shortest Path Forever | A notice on screen after its updates | Off |
| Forever Fishing | Mutes music, ambience and dialogue while you fish | 20%, or your own level where that is lower |
| Questie | Everything on its own defaults | A profile called "LittleTurtle". See Questie's profile |
| Baganator | One grid of bags, on its own defaults | A profile called "LittleTurtle". See Baganator |

Location sharing:

- "Share where you are" is answered with yes. OpenMap then sends your position, class and level to
  your guild and to friends who use OpenMap. They see you as a dot on their map.
- It sends every 10 seconds while you move and once a minute while you stand still, and never
  from inside a dungeon, raid or battleground.
- To switch it off: OpenMap's menu > More > Sharing > "Share where you are". OpenMap's menu is its
  button on the map, or `/openmap`. LittleTurtle leaves it off after that.
- If you had already said no to that question before LittleTurtle, it stays off.

Questie's profile:

- LittleTurtle makes a Questie profile called "LittleTurtle", once for the account, and switches
  each character to it. Your old profile stays in Questie's list, as it was.
- What the profile sets, in the words of Questie's options:

  | Questie's option | Set to |
  | --- | --- |
  | Show Map Coordinates | off |
  | Objectives (under "Show icons for...") | on |
  | Unique Map Icon Colors, Unique Minimap Icon Colors | on |
  | Hide Icons on Continent Map | on |
  | Hide Icons in Unexplored Areas | on |
  | Party members' quest objectives | off |
  | Follow Blizzard Super Tracking | on |
  | Only Show Quests In Current Zone | on (Questie 12.17.0 and later; an older one has no such option) |
  | Hide Completed Quest Objectives | on |
  | Objective Color | White and Green |
  | Objective Sorting | By Proximity |
  | Hide Tracker Sizer | on |
  | Show Quest Focus Buttons | off |
  | Show Play Buttons | off |
  | Fade the tracker's minimise and maximise buttons | on |
  | Text sizes | quest titles and objectives 12 (Questie's own 10), the header 14 (12), 8 between quests (4): the sizes of the game's tracker |
  | Tracker Width Ratio | 15% (Questie's own 20%) |
  | Tracker Height Ratio | 60% (Questie's own 50%) |

- Map marks adds its own to the same profile: the low-level quests, its turn-in icons off,
  three kinds of townsfolk pins off, and Questie's nameplate icons off (see Map marks).
- Not in the profile: where the tracker is, a size you dragged it to, Questie's minimap button
  and its text on the data bar. They start on Questie's own defaults: the tracker on the right.
- The switch happens a few seconds after login, once Questie has finished starting. On a new
  install that can take a minute, while Questie builds its database. Until then Questie shows
  its own defaults.
- It needs no reload. Questie redraws by itself.
- A profile called "LittleTurtle" that was there already gets LittleTurtle's values on a first
  run. What each value was is saved, and comes back when the step is switched off. (On an
  account an earlier version set up it is joined as it is, and nothing is written into it.)
- A later LittleTurtle with another value changes it in the profile where the value is still
  as LittleTurtle wrote it. What you changed in the profile stays.
- A character you move to another profile in Questie's Profiles tab stays there. LittleTurtle,
  Map marks included, then writes nothing of Questie's on that character.
- `/lt addons` sets every value of the profile again and puts the character back on it.
- To get back: switch Other addons' setup off. A character that is still on the profile goes back
  to the one it was on. The "LittleTurtle" profile stays in Questie's list as your own. Switched
  on again, LittleTurtle sets its values in it again and saves what you had made of it.
- Coming from a v3 beta or from v2: those wrote into the profile you were using (the tracker's
  sizes, the play buttons, "Blizzard Objectives", the townsfolk pins). Each of those goes back to
  what it was when the character moves to the new profile, where it still holds what LittleTurtle
  wrote. What you changed there yourself stays.

Spoken:

- "Read Quest Lines Once per Account" is one setting for the account. The story panel, the places
  found before, the books and the lock are kept per Spoken profile, which by default is the
  character's own: each character gets them at its first login.
- The subtitles are moved to just above the cast bar, so they no longer cover the party frames
  of LittleTurtle's layout. That is one place for the account. A place you had dragged them to
  before the first run is saved and comes back with the switch. A place you drag them to later
  is left.
  - Spoken hangs the subtitles from their top edge, and they grow downward with the text. The
    place is chosen so that four lines, the most a page has, end just above the cast bar. Fewer
    lines end a little higher.
  - The buttons that show under them while the mouse is on them can lie over the cast bar.
  - The place is for Spoken's own text size and scale, and for a screen 1080 units high.
  - An earlier version had them higher, over the character. Subtitles that are still there move
    at the next login. Subtitles you dragged stay; `/lt reconcile` takes the new place.
- To move them: Spoken's options > "Lock Position" off, then drag.
- Spoken's other narrator styles (the small and the large window) are not touched.

Baganator:

- LittleTurtle makes a Baganator profile called "LittleTurtle" and puts each character on it.
  Your old profile stays in Baganator's list.
- What the profile sets:
  - Bags and bank as category groups, with the "Recent" category taken out of the list.
  - Category spacing 200%, and "Reduce UI spacing" on.
  - The theme "Blizzard Black".
  - Junk greyed out, and items you can't use marked in red.
  - The bags are sorted when they open, with the game's own sort.
  - Buttons on the bag window: bank, swap layout and sort are shown. Customise, all characters
    and bag slots are hidden.
- The Customise button is hidden. Open Baganator's settings with `/bgr`, or from the addon list
  on the minimap.
- The first character makes the profile, and Baganator switches to it at once. Baganator thanks
  you in chat for the import, once.
- A later character is pointed at the profile that is there. That shows after a reload, and the
  help window offers one.
- A profile called "LittleTurtle" that was there already is replaced by LittleTurtle's on a first
  run. It is saved whole first, and comes back when the step is switched off. (On an account an
  earlier version set up it is used as it is.)
- The profile is yours once it is made. An update of LittleTurtle does not change it.
- `/lt addons` makes the profile again from LittleTurtle's values, over your changes in it.
- To get back: switch Other addons' setup off. A character that is still on the profile goes back
  to the one it was on, after a reload. Or pick a profile yourself in Baganator's settings, under
  "Profiles". The "LittleTurtle" profile stays in that list.
- Baganator's welcome window opens once on a new install, before LittleTurtle has made the
  profile. Close it. A view picked in it lasts until your next login. Then the category view is
  back, once, unless you changed something else in the profile.
- Not in the profile: where the windows are, tracked currencies and saved searches. They start
  on Baganator's own defaults.

Left alone:

- The "a newer version is available" notices of OneForAll and OpenMap.
- The rest of Questie's tracker: its fonts, colours, background, place, and a size you dragged it
  to yourself.
- The round buttons before each quest in Questie's tracker. They are smaller than the game's (15
  against 20) and follow the title's text size. Questie has no setting for them alone.
- QuestieTrace says in chat at every login that data collection is disabled. It has no setting
  that hides that line.

Good to know:

- On a first run every answer is given, also where you had answered the question yourself
  before, and every setting is set. What was there is saved first. See "If you already had some
  of these addons" for what a first run is, and for the exception about sharing.
- After the first run, and on an account an earlier version set up, only an open question is
  answered. One you answered yourself is left as it is.
- The other addons decide while the game logs you in, so these answers are given earlier than
  LittleTurtle's other steps: when the game loads LittleTurtle, and at login. Forever Fishing's
  levels are set with the other steps, a few seconds after the world has loaded.
- Spoken's settings are written at login too. Questie's profile follows once Questie has started,
  and Baganator's with the other steps.
- To get the play buttons back: Questie's options > Tracker > "Show Play Buttons". The sizes are
  on the same page, and so are the width ("Tracker Width Ratio") and the height ("Tracker Height
  Ratio").
- The width is a share of the screen, so it is not the same on every screen:
  - 15% is as narrow as Questie's slider goes. Until 2026-12-02 LittleTurtle set 16%.
  - Questie takes 76 off it for its buttons and margins, and 17 less with the focus buttons
    off: 59. The rest is the room for an objective. The game's tracker has about 230 there.
  - 16:9 (a UI 1920 wide, as at 1920 x 1080 without a UI scale): 288, so 229 for an objective.
  - 16:10 at the same height: 259, so 200. A little narrower than the game's.
  - 21:9 at the same height: 384, so 325. Still wider than the game's, and Questie's slider
    stops at 15%.
  - A larger UI scale makes it narrower in the same way, a smaller one wider.
  - A tracker you sized by dragging keeps that size. The width is not used for it.
- The height is a share of the screen too:
  - It is the most the tracker may be tall. With few quests it is as short as before.
  - The game's tracker, in LittleTurtle's layout, runs from under the minimap to about 96 above
    the bottom of the screen. On a UI 1080 high that is 709.
  - 60% of 1080 is 648. Questie's own 50% gave 540. A full tracker then ends about 155 above the
    bottom of the screen, with a gap of about 90 above the bag bar and the micro buttons.
  - An earlier beta set a taller one, which ran down to the bag bar. Where the height is still
    as that beta set it, it becomes 60% at your next login. A height you chose yourself is left.
  - More quests than fit: Questie's tracker cuts them off at its bottom edge. Turn the mouse wheel
    over the tracker to scroll to them. The game's tracker leaves out the quests that do not fit.
  - The shape of the screen does not matter here, only the UI scale. A smaller scale (a UI 1200
    high): 720, where the game's has 829. A larger one (a UI 960 high): 576, where the game's has
    589. At UI scale 1 (768 high): 461, where the game's has 397.
  - A tracker you sized by dragging keeps that size. The height is not used for it.
- What each setting held is saved first. Switching Other addons' setup off puts it back, but only where
  it still holds what LittleTurtle wrote. The addons then ask again: OpenMap on its map, the others
  at your next login.
- An answer made of several settings goes back as a whole or not at all. If you switched OpenMap's
  sharing off yourself, its question stays answered.
- An answer you change later is yours. LittleTurtle leaves it, and the help window names the addon
  under "Left as you have it".
- `/lt addons` answers what is still open and sets the settings again, also where you changed
  them: Forever Fishing's levels, Spoken's invitation, its voice pack notices and its four
  settings, Shortest Path's notice, and every value of Questie's profile. Spoken's subtitles
  stay where you dragged them. A question you answered yourself is never answered again.
  `/lt defaults` does both.
- The answers are for the whole account. Spoken's invitation, its voice pack notices, its story
  panel, places, books and lock are the exception: Spoken keeps them per profile, so each
  character gets them at its first login. Which Questie and Baganator profile a character is on is the character's too.
- Forever Fishing's levels never make anything louder: a channel you keep below 20% stays at your
  own level. Its boost of the sound effects and the master volume are not touched. A level you
  had chosen in Forever Fishing before the first run is saved and replaced. One you choose later
  is left alone.
- Forever Fishing drops the levels when its author changes the format of its settings.
  LittleTurtle writes them again at your next login.
- If an addon changes so that LittleTurtle no longer finds what it needs, that one answer is
  skipped. The help window lists it under "Not set", and nothing else is affected.
- Which answers are given is a list in `Modules\OtherAddonsData.lua`, with the values of Questie's
  profile in it. The Baganator profile is in `Modules\OtherAddonsBaganatorData.lua`.

## Minimap buttons

- The turtle button on the minimap keeps the other addons' minimap buttons, so the minimap's
  edge stays clear.
  - Left-click it to show or hide them. They come up in a bar beside the turtle.
  - Right-click it to open LittleTurtle's options.
  - Drag moves it around the minimap. Its place is remembered.
  - Until you drag it, it sits at the bottom left of the minimap, just below the corner. The
    corner itself is where the game shows its Group Finder eye while you are queued.
- The bar:
  - It opens towards the middle of the screen and stays on the screen.
  - It closes on a second click, on Escape, and after 5 seconds without the mouse over it.
  - The buttons are in rows of six, sorted by name. Their clicks and tooltips work as on the
    minimap. They can't be dragged while they are in the bar.
  - A button its addon hides takes no place. One that an addon makes later is picked up.
- What it collects: the buttons addons make with LibDBIcon, and any other named button on the
  minimap that is about square and the size of a minimap button. With LittleTurtle's own addons
  that is Questie, Spoken, Forever Fishing, OpenMap, OneForAll and the party quest button.
- It never touches the game's own minimap buttons (tracking, mail, calendar, zoom, the zone name,
  the addon list), any addon's map pins or arrows, or a protected button.
- Switching it off puts every button back exactly where it was, and closes the bar. It is
  "Keep other buttons behind it" in the options.
- While it is off the turtle button stays, and both clicks open the options. "Turtle button" in
  the options hides it. Without the turtle nothing is collected.
- It stands back when another addon collects the minimap buttons: OneForAll's own collector
  (off in the LittleTurtle profile), or an addon such as MinimapButtonBag. The help window then
  says which. Two collectors would fight over the buttons.
- `/lt buttons` lists what it holds.
- Nothing of the game's is changed by this, and nothing about the buttons is saved. Only the
  turtle's place is.

## Party quest sharing

- In a party, each quest you accept brings up a small Share button. One click offers the quest to
  your group.
- It takes a click because the game only lets an addon share a quest from a mouse click, and not
  in combat. So it can't be fully automatic.
- Its button has the yellow question mark:
  - Left-click offers the shareable quests for the area you are in. `/lt share` does the same.
  - Right-click switches sharing on or off. One line in chat says which.
  - It is an ordinary minimap button, so it sits with the other addons' buttons behind the turtle
    button. With Minimap buttons switched off it is on the minimap, and drag moves it.
- While sharing is off:
  - The button stays, dimmed.
  - No Share button appears when you accept a quest.
  - A left-click shares nothing. It says in chat that sharing is off.
- The right-click and "Share quests with my party" in the options are the same switch. It is one
  for the whole account.
- "Question mark button" in the options hides the button itself.
- "Share button on new quests" in the options: untick it to share only with the question mark
  button and `/lt share`.
- "Only quests for this area" in the options: untick it to offer every shareable quest in your
  log. It is on by default, because a full log floods the party.
  - A quest is for this area when your quest log files it under the zone you are in, or when
    the game marks something to do for it on the map you are on. A city or a cave inside a zone
    counts as that zone.
  - Class and profession quests are filed under no zone, so they are left out.
  - When none of your quests are for the area, one line in chat says so.
  - The Share button for a quest you have just accepted is not limited.
  - On a game version that can't say where a quest belongs, all of them are offered.
- Nothing of the game's is changed by this, so there is nothing to put back.

## Adding a feature

- Each feature is one file in `Modules\`, listed in `LittleTurtle.toc`.
- The header of `Core\Modules.lua` has the module template, and and `Core\Settings.lua` says where a
  module's switch and options go on the options pages.
- The header of `Core\Setup.lua` is for a feature that changes something the game keeps. It has
  to save that first and be able to put it back.
- `Core\IntroWindow.lua` says how a help page is written: short, plain, with `-` lists.

## Testing

```
pip install lupa
python3 tests/harness.py .
```

- This loads the addon against a mocked game and checks its behaviour. It should end with `PARTY OK`.
- It cannot show that the real game behaves the same.
- To try a change in game, copy the folder into `Interface\AddOns` and `/reload`. If you added or
  renamed a file, restart the game completely: new files are only picked up when it starts.
