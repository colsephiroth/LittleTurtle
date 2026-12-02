# Minimap buttons: the turtle button and the collector

- What is here: what the owner asked for, the research behind the decision, what was built, each
  pitfall and how it is handled, what is easy to break, and what to check in game.
- New on 2026-12-01. Harness only: nothing was run in the game, and nothing visual was judged.
- Code: `Modules/MinimapButtons.lua` (the module), `Modules/MinimapButtonsData.lua` (measures,
  timings, skip rules, other collectors), `Core/RimButton.lua` (the round button on the rim,
  shared with Party quest sharing).
- The party quest button, which is now one of the collected buttons: `party-quest-sharing.md`.
- Unverified in the game: `unverified.md`, under `Modules/MinimapButtons.lua`.
- Still to do in game, and the decisions left with the owner: item 14 in `open-items.md`.
- Tests: `BUTTONS OK` (`testing.md`).

## What the owner asked for (2026-12-01)

- "we definitely also need a minimap addon button collector, we can just build that one by hand
  unless you can use oneforalls and use our turtle icon"
- After hearing that OneForAll's collector button floats on the screen and right-clicks into
  OneForAll's window: "damn i would like it to be on the minimap border and for right click to
  open our settings"
- "the party quest icon should be the yellow question mark"
- The decision that follows: LittleTurtle builds its own collector. OneForAll's stays off in the
  bundled profile (`mmCollect = false`, as before).

## The research (OneForAll's collector)

- From OneForAll 6.5.0, 6.7.0 and 6.7.1 (its collector file is the same in all three). Nothing
  run in game.
- Its settings are in `OneForAllDB.qol`, carried by a profile: `mmCollect` (the bundled profile
  and the v2 baseline have false), `mmDir`, `mmAutoClose`, `mmCollectPos`, `mmHide`.
- Its collector button is `OneForAllMinimapCollector`: on `UIParent`, free-floating (default top
  right, -232, -36), draggable. Left-click opens its bar, right-click opens OneForAll's window.
  While it is on, OneForAll hides its own rim button.
- That is why it was not reused: the owner wants the button on the minimap's rim, and the
  right-click to open LittleTurtle's options. Swapping its icon from outside was possible (about
  40 lines of hooks on its `ApplyLogoSize` and `ApplyLogoColor`), but not its place or its clicks
  without rewriting its handlers.
- Which buttons exist in LittleTurtle's own setup:
  - LibDBIcon: Questie, Spoken, Forever Fishing.
  - Own frames: OpenMap (`OpenMapMinimapButton`), OneForAll (`OneForAllMinimapButton`, a child
    of `Minimap`), LittleTurtle's party quest button (`LittleTurtlePartyQuestButton`).
  - Addon compartment only, so nothing to collect: Shortest Path, Baganator.
- OneForAll is GPL-3.0 and LittleTurtle is MIT. Its source was read for the list of problems
  only. The code here is LittleTurtle's own, and is built differently: OneForAll shadows a held
  button's methods with empty functions; LittleTurtle hooks them and writes down what the addon
  asked for, so that it can be given back.

## What was built

- **The turtle button** (`LittleTurtleMinimapButton`, the name the old button had).
  - On the minimap's rim, with `Media\LogoRound` under the standard ring. Drag moves it. Its
    angle is `LittleTurtleDB.modules.MinimapButtons.angle`. Never dragged, it is at 247: the
    bottom left ("Where the turtle sits" below; 215 until 2026-12-01).
  - Left-click shows or hides the bar. Right-click opens the options (`ns:OpenSettings()`, what
    `/lt` opens).
  - Tooltip: "LittleTurtle", "Holds 6 addon buttons", "Left-click: show them" (or "hide them"),
    "Right-click: options", "Drag: move the button".
  - It is made at login whether the module is on or off.
- **The switches.** A section "Minimap buttons" on the options page, before Party quest sharing.
  Since 2026-12-01 the turtle's checkbox comes first and the collector's sits under it, grey while
  the turtle is hidden (`help-window-and-options.md`).
  - "Turtle button" (until then "Turtle button on the minimap") hides the turtle. Without it
    nothing is collected.
  - "Keep other buttons behind it" (until then "Enable") is the collector, on by default. Off puts
    every button back and closes the bar.
  - While nothing is collected (off, or another collector at work) the turtle stays and both
    clicks open the options. Its tooltip then reads "Click: options".
- **The bar** (`LittleTurtleMinimapBar`, a child of `UIParent`, the game's tooltip border).
  - Rows of six (`perRow`), a 34 pixel square each (`slot`), sorted by name with LibDBIcon's
    prefix left out and capitals ignored. Six is LittleTurtle's own setup in one row.
  - It opens towards the middle of the screen: its corner nearest the screen's edge is anchored
    beside the turtle. `SetClampedToScreen(true)` keeps it on the screen.
  - It takes the minimap's scale, so the buttons are the size they are on the rim.
  - It closes on a second click, on Escape (`UISpecialFrames`), and after 5 seconds without the
    mouse over the bar or the turtle (`autoClose`; 0 leaves it open). An empty bar closes.
- **What is collected** (`AddonButton` in the module, the rules in the data file).
  - Children of `Minimap`, `MinimapBackdrop` and `MinimapCluster` only.
  - A button LibDBIcon knows (`GetButtonList`, `GetMinimapButton`), or one named
    `LibDBIcon10_...`: always.
  - Any other: a named `Button`, 20 to 44 pixels wide and high, width and height at most 6
    apart, and not caught by `skipNames`, `skipPrefixes` (the game's own minimap parts) or
    `skipWords` (pins and arrows: "Pin", "Arrow", "Waypoint", "Questie", "HandyNotes", ...).
  - Never: an unnamed frame, a protected frame, the turtle, the bar.
- **When it looks** (`Scan`): when the module is switched on, 1, 5 and 15 seconds after that
  (which at login is after login), 2 seconds after any addon has loaded (one timer however many
  load), when LibDBIcon makes a button (`LibDBIcon_IconCreated`), each time the bar opens, each
  time the mouse comes over the turtle, and when the party quest button is made.
- **Other collectors** (`OtherCollector`). LittleTurtle's stays inert, lets go of what it holds,
  and says why on its help page and in the turtle's tooltip, when:
  - `OneForAllDB.qol.mmCollect` is on, or `OneForAllMinimapCollector` is shown;
  - one of `collectors` in the data file is loaded (MinimapButtonBag, MBB, MinimapButtonButton,
    MinimapButtonFrame, MinimapBar, HidingBar, ButtonBin, AddonButtonCollector);
  - Leatrix Plus is loaded with `LeaPlusDB.CombineAddonButtons == "On"` (`collectorSettings`).
  - It is asked at every scan and twice a second while the bar is open.
- **`/lt buttons`** lists the names in the bar. It exists while the module is on.
- **The help window**: a page "Minimap buttons" (page 8 of 9) and a line on page 1: "On", "Off",
  or "Left to OneForAll".

## The pitfalls, and how each is handled

- **An addon pulls its button back** (LibDBIcon and others call `SetPoint` and `SetParent` at
  start-up, on a drag, when their options change).
  - The button's `SetParent`, `SetPoint`, `ClearAllPoints`, `SetAlpha`, `SetFrameStrata`,
    `SetFrameLevel` and `SetScale` are hooked once (`hooksecurefunc` on the button itself).
  - While it is held, a call that is not LittleTurtle's own is what the addon wants the button
    to have. It is written down as what to give back, and the button is put in its slot again.
  - So a button released later goes where its addon last put it, not where it was at login.
  - The hooks can't be taken off. They do nothing for a button that is not held.
- **A button the addon moves elsewhere on purpose** (`SetParent` to a frame that is not the
  minimap, or to none): it is let go at once, with everything else it had, and the others close
  up. Back on the minimap later, it is an addon button again.
- **Fixed strata or level** (LibDBIcon fixes both): unfixed while held, then strata `HIGH` and
  the bar's level plus 3 are set; fixed again when let go. A button its addon fixes again while
  held is found at the next look.
- **"Show on mouseover" buttons** (alpha 0 beside the minimap): alpha 1 in the bar, LibDBIcon's
  `fadeOut` animation stopped. `SetAlpha` by the addon is written down and undone. An alpha that
  an animation changed without `SetAlpha` is undone at the next look. Let go, the button has the
  alpha its addon last set.
- **Dragging in the bar**: the button's `OnDragStart` and `OnDragStop` scripts are taken off
  while it is held and come back when it is let go, so no rim position is written into its
  addon's settings. Scripts its addon sets again while it is held are taken off at the next
  look; if one runs before that, the button still stays in its slot.
- **Buttons that come later**: see "When it looks".
- **Buttons hidden by their addon**: held, so that they show up in the bar and not on the rim
  when shown, but without a slot. `OnShow` and `OnHide` are hooked, so the bar closes the gap or
  makes room at once. LittleTurtle never shows or hides a button.
- **Protected buttons and combat.** A choice that differs from "collect it and defer in combat":
  - A protected button is never collected. A frame with a protected child is protected itself,
    so one such button would stop the bar from opening or closing in combat.
  - A held button that turns out to be protected is let go at the next look.
  - In combat nothing is done to a protected frame: every move goes through `Locked`, which
    waits for `PLAYER_REGEN_ENABLED` and scans again then. That also covers the bar itself while
    it holds such a button (it is then not opened or closed, and a click says so).
  - Ordinary buttons are collected and let go in combat as out of it.
- **Two collectors**: see "Other collectors".
- **A button that misbehaves**: every call on another addon's frame goes through `Try` or `Ask`
  (`pcall`), and every entry point through `Guarded`, which keeps the last error in
  `M.lastError` and prints it while debug messages are on (`/lt debug`). A button that can't be read in full (anchors, parent) or can't
  be re-parented is left as it was.
- **Exact restore** (`Remember` and `Release`): parent, every anchor (the five values of
  `GetPoint`, or the arguments its addon passed to `SetPoint` since), scale, strata, level, the
  two fixed flags, alpha, the drag scripts. Whether it is shown is never changed, so there is
  nothing to restore.

## Where the turtle sits (2026-12-01)

- The owner, playing the beta: "the minimap button should also be in the bottom left corner of
  the minimap".
- The rim's measure (`Core/RimButton.lua`): x is the cosine and y the sine of the angle, with y
  up. So 0 is right, 90 is up, angles go counter-clockwise, and the bottom left corner is 225.
  The button's centre is 5 outside the minimap's edge: 104 from the centre on the game's
  minimap, which is 198 wide.
- The corner itself is taken. On Forever the game's Group Finder eye (`QueueStatusButton`, 45
  wide) is anchored to the minimap's centre at -68, -68
  (`Blizzard_EditMode/Camelot/EditModePresetLayoutConstants.lua`), which is 225 degrees, 96
  out. The bundled layout leaves it there (`27 -1 1 4 4 Minimap -68.0 -68.0`). It only shows
  while the player is queued.
  - At 225 the turtle would lie on it (the two overlap by 30). The old default, 215, overlapped
    it by 19 as well. Nobody had seen that: it needs a queue.
- The default is 247: the nearest whole degree below the corner where the turtle (31 wide) and
  the eye do not touch, with 1 to spare. It reads as the bottom left, a little towards the
  bottom.
- The question mark's first place (the collector off, never dragged) was 25 degrees clockwise
  of the turtle, which from 247 is 222: on the eye. It is 44 now: 203, the same distance from
  the eye on its other side. It still follows a dragged turtle.
- The other parts of the game's minimap, from its XML (`Blizzard_Minimap`), are clear of both:
  the zoom buttons are at the bottom right, the zone text with tracking, mail, calendar and the
  addon list at the top (or under the minimap with the header underneath, 20 below the
  turtle), the coordinates under the middle, the event button on the left at 189 degrees.
- Existing players:
  - The angle is only saved by a drag (the mouse's place, to many decimals). The default was
    never saved. So a turtle that was never dragged is at the new place at the next login, and
    a dragged one stays.
  - A saved angle of exactly 215 is taken as "never dragged" and cleared, also where it came
    over from the old button's `minimapAngle`.
- Not seen in game: the look at 247, and whether the eye is where the constants say.
- Left with the owner: the exact corner is possible if the Group Finder eye moves in the
  bundled layout instead (Edit Mode can place it anywhere).

## Existing players

- Until this version LittleTurtle had one minimap button: the turtle, owned by Party quest
  sharing, with its angle in `LittleTurtleDB.modules.PartyQuests.minimapAngle`.
- That angle moves to the turtle (`MinimapButtons.angle`) at the first load, in the module's
  `OnInitialize`, and the old key is removed. The turtle is where the player had it.
- The database version stays 2: this is one key, moved once.
- The question mark button is new. Its first place on the rim is 44 degrees clockwise from the
  turtle; its own angle, once dragged, is `PartyQuests.buttonAngle`.
- "Minimap button" under Party quest sharing keeps its saved value and now hides the question
  mark. It does not hide the turtle: a player who had it unticked gets the turtle, shown, with
  the collector on, like everyone else (the on-by-default rule).

## Easy to break

- `ours` is above 0 while LittleTurtle itself moves a button. Every function that calls a hooked
  method has to raise it first, or the hooks take the call for the addon's and loop.
- `Release` sets `held[button] = nil` before it moves the button, for the same reason.
- The turtle is made in `OnEnable` as well as at `PLAYER_LOGIN`: the game does not promise the
  order of two handlers of the same event, and without the turtle nothing is collected.
- `.toc` order: `MinimapButtonsData.lua` before `MinimapButtons.lua`. Party quest sharing calls
  `MinimapButtons:Scan()` when it makes its button, so the two modules' order does not matter.
- The skip words are plain text and match anywhere in a name. A new word can hide a real
  button: "Pin" already covers "Ping". LibDBIcon buttons are exempt, which is what keeps
  `LibDBIcon10_Questie` in spite of "Questie".
- A scan runs when a timer fires after the module was switched off. It then only lets go, which
  is why the timers need no check of their own.
- The text of both help pages and the tooltips is asserted in the harness. Change it there
  first.

## To check in game

- The list is item 14 in `open-items.md`. The first three things to look at:
  1. After a login: the turtle on the rim, and a left-click showing six buttons in one row,
     with the yellow question mark among them.
  2. `/lt buttons`, and a right-click on the turtle opening the options.
  3. Minimap buttons switched off: every button back on the rim exactly where it was.
