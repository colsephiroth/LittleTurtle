# Auto Potion

- What is here: why it was added, what it does on its own, and what is left for the owner to
  decide. LittleTurtle writes none of its settings.

- **Auto Potion** (CurseForge project 312940, slug `auto-potion`, by ollidiemaus; folder
  `AutoPotion`; about 1.3 million downloads; 25 release files tagged 1.60.x on 2026-12-03, the
  newest 4.2.1 of 2026-12-02).
  - The owner picked it on 2026-12-02 for the consumable macros: macros that point at the best
    item in the bags and are pressed by the player, not used automatically (open item 19).
  - Added 2026-12-03 as a CurseForge dependency only (`.pkgmeta`), not in the `.toc`: LittleTurtle
    reads and writes nothing of it, so it does not need to load first. Forever Fishing was added
    the same way at first.
  - Source: github.com/ollidiemaus/AutoPotion, read at 4.2.1 (commit 6089f6a, the tag of the
    CurseForge file) on 2026-12-03. Not seen in game.
  - Licence: none in the repository, so all rights reserved. Depend on it, never copy from it.
- **What it does by itself**, from the source:
  - Its `.toc` has `## Interface-Forever: 16001`. Saved variables: `HAMDB`, one table for the
    account, no profiles. It embeds LibStub and AceLocale.
  - At login, and again when the bags, the level, the zone, talents or gear change, it writes five
    general (account-wide) macros: `AutoPotion` (class and racial self-heals, Healthstones, the
    best healing potion, as a `/castsequence`), `AutoManaPotion`, `AutoFood`, `AutoDrink` and
    `AutoBandage`. Two more are opt-in: `AutoManaGem` and `AutoFoodDrink`. Writing waits for the
    end of combat.
  - When the general macros are full it cannot make one, and says so in chat once a session for
    each macro.
  - Nothing is put on an action bar or a key. Its seven key bindings (category "Auto Potion") have
    no default keys, so nothing clashes with LittleTurtle's key scheme.
  - No first-run window, no popup, no welcome line in chat, no minimap button. Its pages in
    Options > AddOns include one that lists the author's other addons. Commands: `/ap` (its
    settings), `/ap debug`.
  - Defaults worth knowing (`Core/DB.lua`): the "weakest first" options for potions, food and
    drink (each "meant for leveling" in its tooltip) are off; buff food is not eaten; the
    Forever-only discoloured potions are not used; Rejuvenation potions and mana gems are; the
    class heals are ticked.
- **Left with the owner** (nothing decided yet, so nothing is set):
  - Whether any of its settings should be set for a new player, such as the "weakest first"
    options for leveling. It would be a new part of the Other addons feature.
  - Whether its macros get a place in the bundled layout or the key scheme. Today the player drags
    them from `/macro`.
  - Whether it goes into the `.toc`'s `OptionalDeps` anyway (open item 19's first plan said so).
    Only needed once LittleTurtle reads or writes something of it.
