# GatherMate2

- What is here: why it was added, why its data pack was not, what it does on its own, and what
  is left for the owner to decide. LittleTurtle writes none of its settings.

- **GatherMate2** (CurseForge project 26120, slug `gathermate2`, by kagaro, xinhuan and
  nevcairiel; folder `GatherMate2`; about 37 million downloads; six release files tagged 1.60.1
  on 2026-12-13, the first of 2026-11-03, the newest 1.52.8 of 2026-12-12).
  - The owner asked for it on 2026-12-13: "add [GatherMate2] no data pack though".
  - Added the same day as a CurseForge dependency only (`.pkgmeta`), not in the `.toc`:
    LittleTurtle reads and writes nothing of it, so it does not need to load first. The same way
    as Auto Potion.
  - Source: the CurseForge file 10245933 (1.52.8), read on 2026-12-13. It is the same file as the
    release 1.52.8 on github.com/Nevcairiel/GatherMate2 (tag commit ae7091c). Not seen in game.
  - Licence: `LICENSE.txt` is the GPL, version 2 or later. The `.toc` says `## X-License: ARR`.
    Depend on it, never copy from it.
- **Forever:** the `.toc` has `## Interface: 16001,120107,120200`, the file is tagged 1.60.1 on
  CurseForge, and the packager's `release.json` lists the flavour `forever` with 16001.
  - The code knows Forever (`WOW_PROJECT_ID == WOW_PROJECT_CAMELOT`): gas clouds, archaeology
    and timber are hidden in its options, nodes of the expansions are left out of the filters,
    and 1.52.8 added Forever's own nodes (Heavy Thorium Vein, Demonsage, Marefoil, Chunk of
    Amber).
  - The `.toc` also has `## AllowLoadGameType: mainline`, with Forever locale files marked
    `[AllowLoadGameType camelot, forever]`. So the author means it to load on Forever. Only the
    game can confirm it (`unverified.md` has no entry: nothing of LittleTurtle's depends on it).
  - The zip also has three folders `GatherMate2Storage_*` (Dragonflight, The War Within,
    Midnight). Their `.toc` files have no 16001 and `AllowLoadGameType: standard`, so they do
    not load on Forever. They are empty storage for Retail zones.
- **The data pack is not added**, at the owner's word.
  - It is a project of its own: `gathermate2_data` (CurseForge project 26737, "GatherMate2_Data
    (Retail & Forever)", v43.0 of 2026-12-12 is tagged 1.60.1). Do not add it to `.pkgmeta`.
  - GatherMate2 does not pull it in. Its `.toc` has no `## Dependencies`, only
    `## OptionalDeps: Ace3, LibDataBroker-1.1, HereBeDragons`. Its `.pkgmeta` (at the tag) has no
    `required-dependencies`. Its CurseForge relations page lists three embedded libraries (Ace3,
    HereBeDragons, LibStub) and nothing else (looked at on 2026-12-13).
  - Without it the Import page in GatherMate2's options is greyed out, and nothing else changes.
    A player who installs the pack by hand still has to press Import there: `autoImport` is off
    by default.
- **What it does by itself**, from the source:
  - Saved variables: `GatherMate2DB` (AceDB, profile "Default", for the account) and one table a
    kind for the nodes (`GatherMate2HerbDB`, `GatherMate2MineDB`, `GatherMate2FishDB`,
    `GatherMate2TreasureDB` and three that Forever does not use). They start empty.
  - It writes a node down when the player's own gathering cast ends: herbs, ore, fishing in a
    pool, and opening a chest or picking a lock. Nothing is sent to other players: it has no
    addon messages.
  - It draws what it has on the world map (a data provider on `WorldMapFrame`) and on the minimap
    (its own pins, children of `Minimap`), with a tooltip on the minimap pins.
  - Defaults (`GatherMate2.lua`): herbs, ore and fishing show "only with profession", treasure
    "always"; both maps on; on the minimap a node nearer than 100 yards turns into a tracking
    circle.
  - First-run window: none. No popup, no welcome line in chat. It only prints after a cleanup or
    an import that the player starts.
  - Minimap button: none of its own. It has no LibDBIcon. It registers a LibDataBroker launcher
    called "GatherMate2" only when another addon has loaded LibDataBroker-1.1, which it does not
    embed. A Broker display would then show it (click: minimap marks on or off, Shift-click: world
    map marks, right-click: options). The turtle's collector gathers minimap buttons, not Broker
    launchers.
  - Key bindings: two, under the header "GatherMate2" (toggle minimap icons, toggle world map
    icons). No default keys, so nothing clashes with LittleTurtle's key scheme.
  - Options: Options > AddOns > "GatherMate 2" with six sub-pages (Minimap, Filters, Maintenance,
    Import, Profiles, FAQ). Command: `/gathermate`.
  - It embeds Ace3 and HereBeDragons. LittleTurtle itself still uses no libraries.
- **With the map marks rule:** gathering nodes are a kind of mark nothing else draws on the maps
  (OneForAll's node glow is in the world, not on a map), so GatherMate2 is their one source and
  Map marks has nothing to switch off.
- **Left with the owner** (nothing decided yet, so nothing is set):
  - Whether any of its settings should be set for a new player, such as showing herbs and ore
    "always" instead of "only with profession". It would be a new part of the Other addons
    feature, and GatherMate2 would go into the `.toc`'s `OptionalDeps` then.
  - How its marks look with OpenMap. It adds an ordinary data provider to the game's world map
    window, which OpenMap keeps, but OpenMap places Questie's pins itself and knows nothing of
    GatherMate2. Whether the nodes sit in the right place on the stitched map is not known.
  - Whether the README and the CurseForge page should say how to get the data pack for players
    who want it.
