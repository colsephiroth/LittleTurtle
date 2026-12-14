# Open items and decisions

- What is here: what is still to do, what to check in game, and every decision that is left
  with the owner. Items 1 to 12 keep the numbers they had in `CLAUDE.md`; other notes refer
  to them by number.
- Items 1 to 12 were moved here from `CLAUDE.md` on 2026-12-01. The wording is the old
  file's. Items 13 and 14 are new. Items 18 to 20 were added on 2026-12-02; 18 and 19 are
  only written down, at the owner's word, and not started.
- On 2026-12-03 the owner went through what was left with them: "everything is all good atm".
  - Closed that day: 1, 2, 6, 8, 9, 10 and 12 to 17. What was in game as of `v4` is confirmed
    by the owner, and every lettered "built this way, say if not" list is accepted as built.
  - Still open: 4 (the next release, `v7`), 5, 11, 18, 19 (Auto Potion is a dependency since
    2026-12-03; its settings wait for the owner) and 20 (it came after `v4`).
- The points that only the game can confirm, by source file: `unverified.md`.

## 1. The in-game test

- **Confirmed by the owner on 2026-12-03:** everything is good in game as of `v4`. Closed.
  The same holds for the in-game checks under items 6, 8 to 10, 12 and 14 to 17. It is the
  owner's report on the whole, not each step below one by one. Item 20 came after `v4` and
  is not covered.
- In-game test of the first login, each switch off and on again, a second character, the help window
  and the party quest sharing; fix what breaks.
- And of keeping up to date (item 9), and of what was built on 2026-12-01 (item 10).

## 2. `SpokenAll` in the `.toc`

- **Decided by the owner on 2026-12-03:** `SpokenAll` stays in the `.toc`. Closed.
- Decide whether `SpokenAll` stays in the `.toc`.

## 3. Spoken configuration

- Spoken configuration (needs the owner's list of changed settings).
- The Other addons feature already sets two flags of it (welcome seen, invitation hidden).
- **Done on 2026-12-02, harness only:** the owner's list of that day names six settings, and the
  Other addons feature sets them (`spoken.md`). What is left is in item 16.

## 4. The next release, `v7`

- **Updated 2026-12-13.** Stable `v3` was released on 2026-12-02 from 8e56a39 (the same
  commit as `v3-beta8`), `v4` on 2026-12-03 from 9de8479 (PR #48: Alt plans a journey in
  Shortest Path, the game draws the turn-ins), `v5` the same day from 92b7f9c (the game's
  sound toggle off Ctrl-S and Shortest Path's arrow label "distance", PR #47, item 20; Auto
  Potion as a dependency, PR #49, item 19), and `v6` on 2026-12-13 from a09c9ee (GatherMate2
  as a dependency, without its data pack, PR #52). The history is in `releases.md`.
- The next tag is `v7`. It still needs the owner's say-so.
- What follows is the item as it stood before `v3`.
- Next release is `v3`, when in-game fixes or new features are ready.
- Each tag still needs the owner's say-so.
- Not yet in a stable release (all of it is in the beta `v3-beta1` and the two after it): Forever Fishing as a dependency
  and the setup features keeping themselves up to date (on `main` after `v2`), the work of
  2026-12-01 that went in from the branch `help-window` (the rewritten help window, the minimap
  button's right-click, the power bars on party frames, Questie's nameplate icons, the baseline for
  v1 and v2 records), and the Other addons feature (item 12; it went in from the branch
  `other-addons` and is on `main` since a85af3c).
- All of it harness only.
- After `v3-beta1`, in `v3-beta2`: Game settings no longer switch the tutorials off (the owner's
  decision, 2026-12-01). A `v3-beta1` character gets them back at its first login with a later
  version. Also in `v3-beta2`: Questie's tracker text sizes and no play buttons. In `v3-beta3`: the
  tracker's width.
- In `v3-beta4`: the tracker's height (0.66), the minimap buttons and the options pages.
- The CurseForge description already says that updates need no action, so it should be pasted with
  that release, not before.
- New on 2026-12-01: `v3-beta1` (6e96a1c), `v3-beta2` (f458125) and `v3-beta3` (79773e7)
  were released to CurseForge's beta channel. Stable `v3` waits for the owner's word, after
  they have tested the beta in game. See `releases.md`.

## 5. Candidate dependencies

- Candidate dependencies, ranked by worth adding (Auctionator, Questie, QuestieDB, Baganator,
  Shortest Path Forever and OpenMap were added on 2026-11-30, Forever Fishing on 2026-12-01,
  Auto Potion on 2026-12-03, GatherMate2 on 2026-12-13 without its data pack; Shortest Path
  covers the waypoint arrow, and OpenMap is the map addon, picked by the owner where this list
  had Leatrix Maps): boss alerts (DBM/BigWigs), mail helper (could be a small module here), rare
  alerts.
- GatherMate2 is a dependency only (`gathermate2.md`). Left with the owner there: its settings,
  and how its marks look on OpenMap's map, which nobody has seen in game.
- Reskins and nameplate addons are ruled out by the native-look rule.
- A second map addon is out: OpenMap warns about Leatrix Maps, Mapster and Magnify at login.

## 6. Map and minimap marks

- **Closed by the owner on 2026-12-03.** The checks below are confirmed in game as of `v4`.
  Every decision left below is accepted as built:
  - `mapFlightMasters` and `minimapPins` are not forced on.
  - OpenMap's guild badges stay off, as Map marks sets them (OneForAll draws the guild dots).
  - Nothing is done about OneForAll and OpenMap and the map window's place.
  - Low-level quests: every lower zone's grey "!" is shown, not a level range.
  - Quest icons on top: on the game's own map they stay just under the arrow.
- Map and minimap marks: built as the Map marks feature on 2026-11-30 (see `map-marks.md`), harness
  only.
- Still to do in game: see the town marks on the map and the minimap after a first login without a
  reload, the game's tracking menu showing flight masters ticked and the seven town kinds unticked,
  Questie's three pins and OneForAll's flight and transport landmarks gone, then the switch off and
  everything back; then `/lt oneforall` with Map marks on.
- Decisions left with the owner: whether `mapFlightMasters` and `minimapPins` should be forced on as
  well.
- (OneForAll's welcome setup, whose "Recommended settings" button switches the landmarks back on, is
  skipped for new players by the Other addons feature since 2026-12-01.)
- (Whether a part skipped because its addon was missing should follow by itself was settled by the
  owner on 2026-12-01: it does.)
- With OpenMap (added the same day, harness only): open the map after a first login and see
  OpenMap's stitched map with Shortest Path's flight masters, boats, zeppelins and town marks,
  Questie's quest marks and OneForAll's zone transitions and books on it, at several zoom levels and
  while panning into the next zone, and none of OpenMap's own flight masters, boats, zeppelins or
  guild badges; answer its two first-run questions both ways; then the switch off and its icons back
  without a reload.
- Since the owner's two decisions of 2026-11-30 (entrances from OpenMap, unexplored areas hidden;
  harness only), also: OpenMap's entrances with their level ranges and none of OneForAll's, a click
  on one opening OpenMap's dungeon map, unexplored areas hidden on the stitched map, the switch off
  bringing OneForAll's entrances and the whole map back without a reload, a character with "Only for
  this character" ticked in OpenMap keeping its own setting, and OpenMap disabled in the addon list
  followed by `/lt mapmarks` (OneForAll's entrances back).
- Decided by the owner on 2026-11-30 and no longer open: OpenMap's entrances win over OneForAll's,
  and `unexplored` is set to match the bundled OneForAll profile.
- Settled by the owner on 2026-12-01 ("the addon should just take care of that") and built, harness
  only: characters that were set up before OpenMap was installed get its part by themselves at their
  next login, and OneForAll's entrances come back by themselves at the next login when OpenMap is
  disabled or its entrances are switched off.
- To check in game: both, each with its one line in chat.
- Settled on 2026-12-01: OpenMap's first question is answered for the player with "OpenMap" (the
  Other addons feature), so "Classic" is only met with that feature off; it still counts as the
  player's choice then.
- Decisions left with the owner for OpenMap: whether its guild badges should stay; and what to do if
  OneForAll and OpenMap fight over the map window's place.
- The Nearby services button (new 2026-12-01, harness only). To check in game: no button on the
  map after the first login with this version and no reload offered for it, the tab on the
  right still opening the list, the button back when Map marks is switched off.
- Low-level quests (new 2026-12-01, harness only). To check in game: on a character above
  level 10, grey "!" in a starting zone on the map and the minimap after the first login with
  this version, "Trivial Quest" ticked in Questie's menu and "Trivial Quests" in the game's
  tracking menu; the switch off takes them away without a reload.
  - Left with the owner: whether every lower zone full of grey "!" is what was meant, or a
    level range (Questie's 3 or 4) would be better.
- Quest icons on top (new 2026-12-01, harness only). To check in game, with and without OpenMap:
  a quest giver standing on a town's service marks or under a OneForAll landmark shows its "!"
  on top; the player's arrow is still over the icons; the first map opening after a login already
  has it; Map marks off puts the order back without a reload; `/fstack` on an icon reads 3100 to
  3102 (OpenMap) or just under the arrow (the game's map).
  - Left with the owner: on the game's own map, "under the arrow" keeps the icons under
    OneForAll's landmarks and Shortest Path's journey stops. The other way round is one number.

## 7. Questie and Baganator settings

- Questie and Baganator settings: wait for the owner's hand-made configuration (copied from
  SavedVariables), then bundle it as on/off features with save-and-restore, like the OneForAll
  profile.
- Map marks already owns three of Questie's townsfolk keys, and Other addons the answer to its
  chooser (icon theme, objectives); a bundled Questie configuration has to leave those to them.
- **Done on 2026-12-02, harness only:** both get a profile called "LittleTurtle", made by the
  Other addons feature (`questie.md`, `baganator-auctionator.md`). What is left is in item 16.

## 8. Keybindings with only the default keys put back

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and decisions (a) to
  (g) are accepted as built. So a difference after the lookup still stops the apply with an
  error, and the first apply asks for no reload.
- Keybindings with only the default keys put back (2026-11-30, harness only).
- Still to do in game, on a character or account with keys of its own (a default key bound to
  something else, a default key unbound, a key on a macro where LittleTurtle has none, one bound in
  another addon, a macro on one of LittleTurtle's keys such as `Alt-T`): log in, look at the Key
  Bindings panel (the player's own keys still there, the default keys on their defaults,
  LittleTurtle's keys), check that no other addon lost or re-saved its bindings and that nothing
  flickered, read `LittleTurtleDB.account.keybinds.snapshot` and `.touched` and
  `LittleTurtleDB.modules.Keybinds.defaultKeys` after a `/reload` (the default map must hold the
  game's defaults, not the player's keys), change a modifier (no button of the old layer left,
  `Alt-T` back on the macro when the extra bar leaves Alt), bind a key by hand, then switch
  Keybindings off and check every key: the changed ones as before, the unbound default unbound
  again, the key bound since still there.
- The unverified calls are listed under `Modules/Keybinds.lua` in `unverified.md`.
- Decisions left with the owner:
  - (a) when the keybindings in force do not come back exactly after the lookup (an addon's unsaved
    keys), the apply stops with an error, as instructed; the alternative is to bind the differing
    keys back from what was read before the lookup and carry on, which would keep such an addon's
    keys and save them with the rest
  - (b) unbinding by command still takes the player's own keys from the commands LittleTurtle moves
    (action bar paging, the pet bar's buttons, the six displaced defaults), also on keys
    LittleTurtle has no other use for; they are put back when the feature is switched off
  - (c) a key LittleTurtle changed and the player has bound to something else since goes back to its
    snapshot action at switch-off, not to what the player gave it
  - (d) a key that an apply returns to its snapshot action leaves `touched`, so what the player
    binds it to afterwards survives switching off (the instruction said a cumulative list; this is
    cumulative except for that)
  - (e) whether the first apply should ask for a reload so the snapshot is written at once
  - (f) whether a restore that cannot put a key back should keep the snapshot and show as failed (as
    built) or drop it with a remark
  - (g) the defaults are kept per build of the game only, so a change of the default set without a
    new build (none is known) would go unnoticed.

## 9. Keeping the setup up to date

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and decisions (a) to
  (l) are accepted as built ((i) was settled on 2026-12-01). (l): where nothing was saved, the
  tutorials stay off.
- Keeping the setup up to date (2026-12-01, harness only; see `setup-framework.md` and
  `unverified.md`).
- Still to do in game.
- With this version over a character that v2 set up: log in, and check that nothing changes but
  what is new or dropped since v2 (the power bars on, Questie's nameplate icons off, the tutorials
  back on), with one line in chat, that `/dump LittleTurtleDB.account.ours` has a table per
  feature, and that `/dump LittleTurtleDB.account.theirs` holds only what was really changed by
  hand (in particular not `layout`: if it does on an untouched layout, the layout's measure does
  not work on Forever).
- Change a setting, a key and a Questie pin by hand and relog: nothing.
- Disable OpenMap and relog (OneForAll's entrances back, one line in chat), enable it and relog (off
  again).
- Then with a test copy whose data differs (another value for one setting, another key in the
  scheme, another layout text, another value in the OneForAll profile): relog, and see one line in
  chat, the changed things moved, the hand-changed ones left and named in the help window, the help
  window not opening by itself, the Key Bindings panel sane, and nothing more after a `/reload`.
- Decisions left with the owner:
  - (a) the wording of the chat line
  - (b) a line is also printed when LittleTurtle's setup changed and all it would have changed was
    the player's own ("LittleTurtle's setup has changed. What you had changed by hand was left as
    you have it."), and nothing is printed when only an addon came or went and nothing had to be
    done
  - (c) keeping the keys up to date uses the default keys of the last lookup, also after a patch of
    the game, so that no binding set is ever loaded at login by itself: a default the game changed
    is picked up by the next `/lt keybinds`
  - (d) a key that is new to the scheme takes what the player has on it at that moment as its
    snapshot entry, so switching off gives that back and not what the key held at the first setup
  - (e) after "Classic" in OpenMap, OneForAll draws the entrances from the next login (item 6)
  - (f) a step that failed under v1 or v2 is tried again once at the first login with this version,
    and a step that failed for want of something (OneForAll's data, a function of the game, Edit
    Mode's layouts) is tried again when that is there
  - (g) switching a feature off still puts every backup back, also over what the player changed
    since, as before
  - (h) a v1 setup keeps v1's keybindings (no default key put back) until `/lt keybinds`
  - (i) settled on 2026-12-01: records of v1 and v2 are judged against the frozen baseline, so a
    skipped version no longer matters (what that still can't tell is under "Records from before the
    ledgers" in `setup-framework.md`)
  - (j) the help window shows what is left to the player, but the only way to hand one thing back to
    LittleTurtle is `/lt <feature>`, which sets all of that feature
  - (k) two characters that share a OneForAll profile, one with OpenMap and one without, switch
    OneForAll's entrances back and forth at each other's logins.
  - (l) new 2026-12-01, with the tutorials no longer switched off: an earlier version's character
    gets back what the tutorials were before LittleTurtle. Where nothing was saved they stay off,
    which includes the owner's own characters (LittleTurtle had been applied by hand before their
    backup was taken). Whether LittleTurtle should switch them on there is the owner's call. See
    "A dropped setting in practice: the tutorials" in `setup-framework.md`.

## 10. The help window, the minimap button and the nameplates

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and decisions (b) to
  (f) and (h) are accepted as built ((a) and (g) were settled on 2026-12-01).
- The help window, the minimap button and the nameplates (2026-12-01, harness only).
- Still to do in game: every page of `/lt help` (the lists, the three key rows, that the longest
  page fits), page 1 and a feature's page after switching a step off; the right-click on the minimap
  button (dimmed, one chat line, the "Share quests with my party" checkbox following, no Share button on accepting a
  quest, a left-click that only says it is off) and the button still there, dimmed, after a
  `/reload` with sharing off; the mana, rage and energy bars on the party frames after a login, and
  gone again with Game settings off; a quest mob with one mark on its nameplate (OneForAll's sword
  or bag) after the first reload, and Questie's icon back after Map marks is switched off; and on a
  character v2 set up: the power bars and the nameplate change arriving at the first login with one
  line in chat.
- Decisions left with the owner:
  - (a) Decided 2026-12-01 ("keep"): Party quest sharing keeps two switches in the options, "Share
    quests with my party" (what the right-click toggles) and under it "Share button on new quests"
    (off means sharing only by the minimap button and `/lt share`)
  - (b) while sharing is off the tooltip names only the right-click, since a left-click does nothing
    then
  - (c) the help pages no longer say which layout or profile a character had before, nor that the
    account's parts of Map marks were set from another character: the README says both in general
  - (d) "Shortest Path Forever" is "Shortest Path" in what players read in game (the help window,
    the status, chat)
  - (e) Questie's nameplate setting is one for the account while OneForAll's quest marks are per
    profile (see "Easy to break" in `map-marks.md`)
  - (f) Questie's icon on the target frame stays on
  - (g) Done 2026-12-01: the dropdown for the extra bar reads "Pet/Stance/Totem bar", from the help
    data; the label inside the keybindings' signature is untouched
  - (h) a long reason is cut at 160 characters in the help window, where the full one was in chat.

## 11. The NUL byte in `Modules/LayoutData.lua`

- `Modules/LayoutData.lua` has one NUL byte at the end of the layout string, just before the closing
  `]==]`.
- It is in v2 as well and is unexplained.
- It was left alone: taking it out changes the layout's signature.
- (`Modules/BaselineData.lua` holds the same byte, written as `\000`.)
- The swing timer change of 2026-12-01 edited three bytes in place and kept it. The harness
  asserts that it is there, once.

## 12. The Other addons feature

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and decisions (a) to
  (h) are accepted as built: Spoken does not become an OptionalDep. Questie's tracker too:
  its sizes, width and height stay as built, one ratio for every screen.
- The Other addons feature (2026-12-01, harness only; see `other-addons.md` and
  `first-run-windows.md`).
- Still to do in game, on an account with no saved variables of the other addons: log in, and see no
  window but Baganator's, no question on the first two map openings, a dot for you on a guild
  member's OpenMap, Questie showing quest givers and turn-ins with the game's objective areas, no
  invitation line from Spoken, and the other sounds at 20% with a fishing pole out.
- Then `/ofa news` (after the first 10 seconds) and `/ofa setup`;
  `/dump LittleTurtleDB.account.addons`; the switch off (each addon asks again, OpenMap on its map,
  the others after a relog) and on again in mid-session; an existing character (nothing they chose
  changes; one chat line).
- Decisions left with the owner:
  - (a) OneForAll's news are held back by a function that does nothing, not by hiding its frame, so
    `/ofa news` typed in the first 10 seconds after login does nothing
  - (b) switching the feature off puts a thing back only where it still holds what LittleTurtle
    wrote, and one answer as a whole or not at all, which is stricter than the other features
  - (c) `/lt addons` never re-answers a question the player answered, also not the sharing
  - (d) QuestieTrace prints "Data collection is disabled" at every login and nothing hides that
  - (e) with Spoken's welcome marked as seen, Spoken no longer holds back its "narrator offer"
    window (no addon of its family asks for one today)
  - (f) Questie's answer is not given at a login in combat when the game's `questPOI` would have to
    change, nor while Questie is starting: its chooser shows that once
  - (g) the help page always says "Baganator asks once which bag view you want" while Baganator is
    loaded, also after it has asked
  - (h) whether `Spoken` should become an OptionalDep anyway.
- Questie's tracker (2026-12-01, harness only; `questie.md`, "The tracker"). To do in game:
  - A new character: the tracker in the new sizes at its first draw, no play buttons.
  - An existing character: the same at the first login with this version, with one chat line.
  - A size changed in Questie's options stays over a relog. `/lt addons` sets it again and the
    tracker redraws at once. The switch off gives Questie's sizes and the buttons back at once.
  - A tracker the player has sized by hand: whether the larger padding still fits it.
  - Left with the owner: whether 12, 12, 14 and 8 look right next to the game's tracker.
  - The width (0.16): an objective should wrap where the game's tracker wraps it. Look at it
    with a quest that has an item button, too.
  - Left with the owner: a width worked out per screen instead of one ratio, and the focus
    buttons, which no Questie setting can make larger (`questie.md`, "The tracker's width").
  - The height (0.60 since 2026-12-01; the owner saw 0.66 reach the bag bar): with a full quest
    log, Questie's tracker should end near 923 px of 1080, about 90 above the bag bar. Check
    that the mouse wheel scrolls it when the quests do not fit. After the update the value
    should read 0.6: `/dump Questie.db.profile.trackerHeightRatio`.
  - Left with the owner: the same question as for the width, a height worked out per screen
    (`questie.md`, "The tracker's height").

## 13. Raid-style party frames (new 2026-12-01)

- **Closed by the owner on 2026-12-03:** the party frames stay as they are for now. No skin
  is built, so the "no reskins" rule needs no new wording. The branch `party-frames` stays
  parked. `raid-frame-addons.md` and `raid-frame-skin.md` are kept as research.
- The owner finds the raid-style party frames ugly (2026-12-01). They want them to look
  Blizzard-like, and they want to keep them.
- The owner is trying two addons in game: "Improved Forever Unit Frames" and "Simple Party
  Frames Forever!". The survey is in `raid-frame-addons.md`.
- The fallback is a light skin inside LittleTurtle that uses only Blizzard's own art. The
  research and a spec are in `raid-frame-skin.md`. It is not built.
- Decision left with the owner: the fallback would need the owner's wording for the "no
  reskins" rule. It uses only Blizzard's art, but it is a reskin.
- Background: the bundled layout uses raid-style party frames, and the power bars on them
  were added on 2026-12-01. See `party-power-bars.md` and `bundled-data.md`.

## 14. Minimap buttons in game (new 2026-12-01)

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and decisions (a) to
  (h) are accepted as built.
- The turtle button, the collector and the question mark (`minimap-buttons.md`). Harness only.
- To do in game, after a full restart of the client (files were added):
  - The turtle on the rim where the old button was, and how it looks.
  - A left-click: one row with Forever Fishing, the question mark, OneForAll, OpenMap, Questie
    and Spoken. `/lt buttons` lists the same six. Anything else in the list, or anything missing
    from it, is a skip rule to fix in `Modules/MinimapButtonsData.lua`.
  - Nothing of the game's has left the minimap: tracking, mail, calendar, zoom, the addon list.
    Questie's and Shortest Path's pins and arrows are still on the minimap.
  - Each button in the bar: its left-click, right-click, tooltip and menu.
  - The bar: where it opens with the minimap in its usual corner and moved elsewhere in Edit
    Mode, that it stays on the screen, a second click, Escape, the five seconds.
  - A right-click on the turtle opens LittleTurtle's options.
  - Drag the turtle, `/reload`: it is where it was left.
  - Minimap buttons off: every button back on the rim exactly where it was, the question mark
    beside the turtle. On again: collected again.
  - A `/reload` and a fresh login: no button flickers on the rim for long, none is left behind.
  - Switch a button off and on in its own addon's options (Questie's is easy): it leaves and
    joins the bar without a gap.
  - OneForAll's collector switched on in its options: LittleTurtle's lets go when the mouse
    next comes over the turtle, and the help page says "Left to OneForAll".
  - The question mark: how it looks, bright and dimmed; its clicks in the bar and on the rim.
  - A character that had the old button moved: the turtle is in that place.
- Decisions left with the owner:
  - (a) The turtle's left-click also opens the options while nothing is collected.
  - (b) "Turtle button on the minimap" unticked means nothing is collected, since nothing could
    open the bar.
  - (c) A player who had hidden the old button gets the turtle shown: it is a new part, on by
    default. The question mark stays hidden for them.
  - (d) Protected buttons are never collected (see "Protected buttons and combat" in
    `minimap-buttons.md`). The other way, collecting them and waiting for combat to end, would
    stop the bar from opening or closing in combat.
  - (e) The bar closes after 5 seconds without the mouse over it, and that is not an option on
    the panel. Rows of six.
  - (f) A button can't be dragged while it is in the bar.
  - (g) The chat line and help page of Party quest sharing now say "the question mark button".
  - (h) The list of other collector addons is from memory and may name addons that do not
    exist for Forever.

## 15. The options pages in game (new 2026-12-01)

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and (a) to (c) are
  accepted as built: the two names stay, `/lt list` keeps the titles, the sub-page stays.
- The options were rearranged on 2026-12-01 (harness only): a main page of switches, a sub-page
  "Keybindings" for the modifier dropdowns, child rows, two features renamed. See "The options
  pages" in `help-window-and-options.md`.
- Still to do in game, in this order (the list of what only the game can confirm is under
  `Core/Settings.lua` in `unverified.md`):
  - `/lt`: the main page as drawn. The three indented rows, the two buttons, the header tooltips.
  - "Change": the sub-page opens, with the four dropdowns. LittleTurtle has an arrow in the AddOns
    list.
  - Untick Keybindings: "Modifier keys" and, on the sub-page, the dropdowns are disabled. Untick
    Turtle button and Share quests with my party: the row under each goes grey.
  - With the page open: `/lt disable keybinds`, `/lt enable keybinds`, and a right-click on the
    question mark. The checkbox and the rows under it follow.
  - Defaults on the sub-page, then on the main page.
  - A character that was set up before the rename: no chat line at login, the new names on the
    help window's first page.
- Left with the owner:
  - (a) The names. "Quest and vendor helpers" and "Other addons' setup" are the wordings the
    owner said yes to. The OneForAll profile also sets the loot feed, nameplate quest marks and
    more, which the name does not cover; the tooltip names the addon.
  - (b) `/lt list` now shows each module's title after its name
    ("OneForAllSetup [on] - Quest and vendor helpers: ..."), so that the renamed features can be
    found in it.
  - (c) If the sub-page turns out not to work for an addon on Forever, taking
    `Settings.RegisterVerticalLayoutSubcategory` out of the condition in `Core/Settings.lua` gives
    the tested fallback: the dropdowns under Keybindings on the main page.

## 16. The settings of 2026-12-02 in game (new 2026-12-02)

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`, and (b) to (i) are
  accepted as built ((a) was done on 2026-12-02). (f): Shortest Path 1.51.5 and Questie 12.18.0
  were read since, for the journey key (`map-marks.md`). (i): `cameraOrig` and `sparkleOrig`
  stay in the bundled profile.
- The owner's list of 2026-12-02 (`research/owner-changes-2026-12-02.md`) was built on the
  branch `beta5-resume`: three builds, interrupted, finished by another tool, then reviewed and
  completed. Harness only. What was found in the review is in `testing.md` ("The settings of
  2026-12-02").
- Not built, from the same list: the action bar recommendations ("new ideas"). Nobody has
  specified them.
- Still to do in game, most telling first (the full list is "The settings of 2026-12-02" in
  `unverified.md`):
  - A new character's first login with everything installed. Questie must not reload the UI.
    A few seconds after login (on a new install up to a minute) Questie redraws once and its
    tracker narrows: that is the switch to its profile. `/dump Questie.db:GetCurrentProfile()`
    gives "LittleTurtle".
  - Log out and in. Questie's tracker still has no play and no focus buttons, and its width is
    still narrow: its migrations did not run on the profile.
    `/dump Questie.db.profile.migrationVersion` is not 0.
  - Baganator: category view, Blizzard Black, sorted on open. Its welcome window opened once.
    A second character asks for one reload.
  - OpenMap: soften and "icons rest while zooming" are still on after the second login. Its
    coordinate bar is gone, and so are the game's coordinates on the map and at the minimap.
  - Drop a pin in a party: the other player gets it. More > Sharing in OpenMap's menu has the
    two switches.
  - The journey tracker of Shortest Path at the top left, locked, also after a relog.
  - The cast bar just above the party frames, and Spoken's subtitles just above the cast
    bar: a long line (four lines of text) ends just over it. The checks are under "The cast
    bar and Spoken's subtitles" in `unverified.md`.
  - A group loot roll: above the player frame, also in combat, and no "blocked" message.
  - Mouse button 5 pings. Point at a creature: no health bar under the tooltip.
- Left with the owner:
  - (a) **OneForAll's node glow on another machine: done on 2026-12-02** (the owner: "that
    makes sense, i agree with the fix"). OneForAll's two notes are out of the bundled profile,
    a profile that has them keeps them, and Game settings sets `SoftTargetIconGameObject`.
    "The interact key and OneForAll's node glow" in `bundled-data.md`. Still to see in game: a
    herb or an ore vein sparkles on a machine that is not the owner's.
  - (b) **The Keybindings page's last line** is now "Change the modifiers in the options. Off:
    your old keys come back." The sentence the owner had agreed took two lines and the page no
    longer fitted with the ping key's line.
  - (c) **Loot rolls with a LittleTurtle layout the player changed** are still moved. The list
    asked for "the bundled layout"; say so if only the untouched one should count.
  - (d) **`/lt addons` and the Baganator profile.** It imports the bundled profile again, also
    over a profile of that name the player made or changed. Questie's is different: its values
    are set again, the profile is never replaced. Say so if `/lt addons` should leave an
    existing Baganator profile alone.
  - (e) **A character on its own Questie profile** gets nothing of Questie's from Map marks
    either, so Questie's flight masters, innkeepers and mailboxes show beside Shortest Path's
    there. That is the price of leaving the player's profile alone.
  - (f) **Questie 12.17.1 and Shortest Path Forever 1.51.5** came out on 2026-12-02. This was
    read at 12.17.0 and 1.51.4.
  - (g) **The help page says nothing of Spoken's four new settings** (the page has no room;
    the README has them).
  - (h) **Sound.** Music and ambience at 100%, 128 channels and sound in the background are
    kept for the machine by the settings dump: they hold for every character on it.
  - (i) **`cameraOrig` and `sparkleOrig` in the bundled OneForAll profile** (new 2026-12-02)
    look like notes of the same kind as the node glow's: what the owner's machine had before
    OneForAll changed the camera zoom and the loot outline. Nobody has read what OneForAll does
    with them. If they are, they should leave the bundled profile the same way.

## 17. The first run, `/lt defaults` and `/lt reconcile` (new 2026-12-02)

- **Closed by the owner on 2026-12-03.** Confirmed in game as of `v4`. The sharing
  exception is accepted as built and as described below, so it is the owner's rule now, and
  `ns.keepEarlierNo` stays true:
  - (a) OpenMap's "Share where you are" stays off where the player had said no.
  - (b) QuestieTrace's consent is never written once the player has answered.
  - (c) "Send new pins to group" is switched on at a first run. `/lt defaults` leaves it off
    once the player has switched it off, and `/lt mapmarks` still switches it on.
  - (d) to (h) are accepted as built too.
- Built on 2026-12-02 on the branch `first-run-overwrite`, harness only: the first run takes
  over what a player already had in the other addons, `/lt defaults`, the chat line for an
  update that is waiting, `/lt reconcile`. All of it: `setup-framework.md`.
- **Left with the owner: the sharing exception.** The owner's instruction was general ("we
  definitely should trample the other addon's settings with our own"). The assistant made one
  exception, because it is a privacy matter, and it waits for the owner's word:
  - (a) OpenMap's "Share where you are" stays off where the player had been asked and had said
    no. Never asked: on, as the owner decided on 2026-12-01. Said yes: stays on.
  - (b) QuestieTrace's consent is never written once the player has answered. LittleTurtle
    only ever writes "no"; a "yes" given before stays.
  - (c) OpenMap's "Send new pins to group" has no question and is off by default, so an
    earlier "no" can't be found: it is switched on at a first run, as before. `/lt defaults`
    leaves it off once the player has switched it off after LittleTurtle. `/lt mapmarks` still
    switches it on again, as it always did: say so if it should not.
  - `/lt defaults` and `/lt reconcile` keep to (a) and (b) too.
  - The page says it in one line where it applies. It is one switch in the code
    (`ns.keepEarlierNo` in `Core/Setup.lua`): set it to false and the first run sets these
    like everything else.
- **Also the owner's to say:**
  - (d) An account an earlier version set up (the owner's own included) keeps the earlier
    behaviour for good, until `/lt defaults`. That is how "an update never tramples" was read.
  - (e) Switched off and on again counts as a first run again, on an account under the rule:
    a profile that stayed in Questie's, Baganator's or OneForAll's list with the player's
    tweaks is LittleTurtle's again, and the tweaks come back with the next switch-off.
  - (f) Forever Fishing: a level the player had saved is replaced also where theirs was lower
    (5% becomes 20% while fishing, where their own music is louder than that).
  - (g) A changed Baganator bundle is still not delivered to a character on LittleTurtle's
    profile, and nothing is said there: only a character on a profile of its own is told.
  - (h) The chat line when the player's own choice of modifier keys wants a key they bound by
    hand: "Keybindings has an update waiting for what you changed." It is true, but the
    "update" is their own choice.
- **To check first in game:**
  - Delete `LittleTurtle.lua` from the saved variables (or use a new account) with the other
    addons already set up, log in: no window of theirs, their settings are LittleTurtle's,
    `/dump LittleTurtleDB.firstRun` shows `account = true`. Switch Other addons' setup off: what
    was there is back.
  - On the owner's own account `/dump LittleTurtleDB.firstRun` shows `account = false`, and a
    login changes nothing. `/lt defaults` there, then `/lt restore all`.
  - With OpenMap's sharing declined beforehand: it stays off, and the help page says "Location
    sharing: left off, as you had it".
  - Edit the LittleTurtle layout in Edit Mode, then install a build with another layout text:
    one line with `/lt reconcile`, "Update waiting" on page 1, and `/lt reconcile` replaces it.
  - The profiles of that name put back by the switch: Baganator's and the layout's show after
    a reload; `C_EditMode.SaveLayouts` is called from the restore, which no earlier build did.

## 18. The cooldown reminder's place in the layout (new 2026-12-02)

- The owner wants the "cooldown reminder thing" placed centre right in the bundled layout
  (2026-12-02, their words). Noted only: the owner said not to start on it.
- Not yet worked out: which Edit Mode system that is in `Modules/LayoutData.lua`, and the
  exact anchor and offsets for "centre right".
- Changing the layout text changes the layout's signature, so it reaches existing characters
  as a setup update, and the new text has to be exported from Edit Mode in game
  (`bundled-data.md`).

## 19. Auto Potion as a dependency (new 2026-12-02)

- The owner picked Auto Potion (CurseForge slug `auto-potion`, by ollidiemaus) for the
  consumable macros: macros that point at the best item in the bags and are pressed by the
  player, not used automatically. The owner says it supports Forever (2026-12-02). Noted
  only, not started.
- **Done on 2026-12-03, as a dependency only:** `auto-potion` (CurseForge project 312940) in
  `required-dependencies` in `.pkgmeta`, the dependency lists in `CLAUDE.md`, the README and the
  CurseForge description, and `auto-potion.md`. Not in the `.toc`: LittleTurtle reads and writes
  nothing of it.
- Worked out from its source (4.2.1): the folder is `AutoPotion`; it has no first-run window,
  popup or minimap button, so the Other addons feature has nothing to answer; it makes five
  general macros at login, and its key bindings have no default keys.
- Left with the owner: whether any of its settings should be set (such as the "weakest first"
  options for leveling), whether its macros get a place in the layout or the key scheme, and
  whether it goes into the `.toc` anyway. See `auto-potion.md`.

## 20. The sound toggle key and the arrow's label in game (new 2026-12-02)

- Built on the branch `sound-toggle-key`, harness only: the game's defaults on the movement
  keys with a bar's modifier are unbound (Ctrl-S, the sound toggle), and Shortest Path's
  arrow label is "distance". `keybindings.md`, "The movement keys and the game's sound
  toggle"; `shortest-path.md`, "Guidance".
- **To check in game, the key:**
  - Before the update, `/dump GetBindingAction("CTRL-S")`: the command's name on Forever
    (`TOGGLESOUND` in the retail game). And
    `/dump LittleTurtleDB.modules.Keybinds.defaultKeys.keys["CTRL-S"]` has the same: the
    update goes by that saved lookup.
  - After the first login with it: one line "brought up to date: Keybindings.", and
    `/dump GetBindingAction("CTRL-S")` is empty.
  - Hold Ctrl and press S: the character moves backward, and the sound stays on. The same with Shift and Alt, and with W, A, D and Space.
  - Ctrl-M still toggles the music.
  - Keybindings off: Ctrl-S toggles the sound again.
  - If effects and ambience are silent again: `/dump GetCVar("Sound_EnableSFX")` and
    `/dump GetCVar("Sound_EnableAmbience")` first.
- **To check in game, the label:** after the first login with it, the label under Shortest
  Path's arrow shows the distance alone. The journey tracker's header, the time after each
  step and the boat countdown are as before.
- **Left with the owner:**
  - (a) Ctrl-M, the music toggle, stays bound. It is on no movement key. Say so if it should
    go too, or if the sound toggle should lose every key it has (one more line in
    `unbindCommands`, once its name on Forever is known).
  - (b) If the game does not fall back to the bare key, Ctrl+S would do nothing and the
    character would stop moving backward while Ctrl is held. Then the fifteen keys would have
    to be bound to the movement commands instead. Not built.
  - (c) Only what the game binds by default is unbound. A player's own key on Shift-D, say,
    stays, by the rule of 2026-11-30.
  - (d) Space is in the list (jumping with a modifier held). W, A, S, D and Space are the
    assistant's pick of "the movement keys".
  - (e) A character that still has a v1 backup keeps the toggle on Ctrl-S until
    `/lt keybinds`.
  - (f) Forever Fishing's mix is on whenever a pole is equipped, with other sounds at 20%.
    Switching its "Focus splash sound" off instead was approved while it was thought to be
    the cause, and dropped when it was not. Nothing changed; the owner's call
    (`forever-fishing.md`).
  - (g) Spoken turns the other sounds down while it speaks, and that can cross with Forever
    Fishing's mix (`first-run-windows.md`, "Forever Fishing"). By the source only; nothing
    was done about it.
