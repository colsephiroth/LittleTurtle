-- LittleTurtle: the Baganator profile that Other addons' setup creates (Modules\OtherAddonsBaganator.lua).
-- Taken from the profile "LittleTurtle" the owner set up by hand in Baganator 871 and copied out
-- of its saved variables (2026-12-02). Only settings are here: none of Baganator's code is.
-- To update it: set the profile up in game, copy the values out of
-- WTF\Account\<account>\SavedVariables\Baganator.lua, and leave out what is listed at the end.
--
-- Baganator fills in every setting a profile does not name with its own default, so only these
-- are named:
--   the owner's choices (each differs from Baganator's default)
--   what has to travel with them (the welcome flag, the category keys, two migration marks)
--   tables that Baganator does not complete by itself when a profile is made in mid-session
--   (buttons, auto_open), whole, also where a line is its default
--   OneForAll's two plugins, which register themselves once per session and are not offered to
--   a profile made after that
-- A name here that Baganator does not know (a plugin that is not registered, a sort method or a
-- theme a later version drops) is skipped or reset by Baganator itself; see
-- docs\notes\baganator-auctionator.md.
local _, ns = ...

ns.baganatorProfileName = "LittleTurtle"

ns.baganatorProfile = {
    -- Bags and bank as category groups, not one grid.
    bag_view_type = "category",
    bank_view_type = "category",
    -- "Category spacing" 200% (the slider's value / 100; Baganator's default 0.3).
    category_horizontal_spacing_2 = 2,
    -- "Reduce UI spacing".
    reduce_spacing = true,
    -- The buttons along the top of the bag window: "show", "hide" or "default" (shown, unless
    -- "show buttons on Alt" is on). The owner's: bank, swap layout and sort shown; customise,
    -- all characters and bag slots hidden. The other four are Baganator's defaults; the table
    -- has to be whole. With customise hidden, Baganator's settings open with /bgr.
    buttons = {
        allCharacters = "hide",
        bagSlots = "hide",
        bank = "show",
        customise = "hide",
        guild = "hide",
        lockItems = "hide",
        sort = "show",
        swap = "show",
        toggleGrouping = "hide",
        transfer = "default",
    },
    -- Theme "Blizzard Black", which comes with Baganator.
    current_skin = "blizzard_black",
    -- "Grey out junk items" and "Mark unusable items in red".
    icon_grey_junk = true,
    icon_mark_unusable = true,
    -- "Sort on open", with the game's own sort ("Sort method": Blizzard).
    auto_sort_on_open = true,
    sort_method = "blizzard",
    -- Baganator's mark that the sort method was moved to its newer setting. Without it a new
    -- profile is migrated once more.
    migrated_sort_method = true,

    -- The welcome window counts as seen. Without this it opens at the next login on this
    -- profile, and opening it sets the bag view back to one grid.
    seen_welcome = 1,

    -- The category list, in order: Baganator's default for this game without the automatic
    -- "Recent" category and the divider after it. "_1" opens the section whose name is in
    -- category_sections under "1", "__end" closes a section, "----" is a divider.
    category_display_order = {
        "default_hearthstone",
        "default_consumable",
        "default_questitem",
        "_1",
        "default_auto_equipment_sets",
        "default_weapon",
        "default_armor",
        "default_spell_reagent",
        "__end",
        "_2",
        "default_reagent",
        "default_tradegoods",
        "default_recipe",
        "__end",
        "default_projectile",
        "default_container",
        "default_quiver",
        "default_key",
        "default_miscellaneous",
        "_3",
        "default_keyring",
        "__end",
        "default_other",
        "----",
        "default_junk",
        "default_special_empty",
    },
    -- What has to travel with the list. category_migration says which of Baganator's category
    -- formats the profile is in (5 in 871): a profile without it is taken for an old one, and
    -- the section names are replaced by their numbers. category_default_import says which of
    -- its default lists the profile has had (3 on this game): below that, a list it takes for
    -- untouched is replaced by the default, "Recent" included. automatic_categories_added is
    -- its note of the automatic categories the list has been given; 871 only writes it.
    category_sections = {
        ["1"] = { name = "EQUIPMENT" },
        ["2"] = { name = "CRAFTING" },
        ["3"] = { name = "KEYRING" },
    },
    category_migration = 5,
    category_default_import = 3,
    category_hidden = { default_auto_inventory_slots = false, default_hearthstone = false },
    category_modifications = {
        default_auto_inventory_slots = { priority = -1, showGroupPrefix = true },
        default_hearthstone = { priority = -1, showGroupPrefix = true },
    },
    automatic_categories_added = {
        default_armor = true,
        default_auto_equipment_sets = true,
        default_auto_recents = true,
        default_consumable = true,
        default_container = true,
        default_hearthstone = true,
        default_junk = true,
        default_key = true,
        default_keyring = true,
        default_miscellaneous = true,
        default_other = true,
        default_projectile = true,
        default_questitem = true,
        default_quiver = true,
        default_reagent = true,
        default_recipe = true,
        default_special_empty = true,
        default_spell_reagent = true,
        default_tradegoods = true,
        default_weapon = true,
    },

    -- OneForAll's part in Baganator: its junk list decides which items get the coin, and its
    -- upgrade arrow sits in the top left corner of an item. OneForAll registers both at login;
    -- Baganator puts them into the profile in use at that moment only, so a profile made later
    -- has to name them. "bag_type" and the rest are Baganator's own corner marks.
    junk_plugin = "oneforall_junk",
    junk_plugin_ignored = { none = true },
    icon_top_left_corner_array = { "oneforall_upgrade", "junk", "item_level" },
    icon_bottom_left_corner_array = { "bag_type", "equipment_set" },
    icon_corners_auto_insert_applied = { bag_type = true, oneforall_upgrade = true },

    -- When the bags open by themselves. Baganator's defaults for this game, all of them: it
    -- fills this table in only when it builds a bag window.
    auto_open = {
        auction_house = false,
        bank = true,
        character_panel = false,
        forge_of_bonds = false,
        guild_bank = false,
        item_interaction = true,
        item_upgrade = true,
        mail = false,
        merchant = true,
        scrapping_machine = true,
        sockets = false,
        trade_partner = false,
        tradeskill = false,
    },
}

-- Left out on purpose, and never to be added:
--   where the windows are (every *_position* key), which tab was open (*_current_tab)
--   currencies_tracked, currencies_tracked_imported, currency_headers_collapsed, saved_searches
--   the debug_* switches
--   everything under CharacterSpecific, which is kept by character name
-- Left out because Baganator's default is what the owner has: the window widths, the icon size,
-- the text size, the other icon corners, the themes' own options, and the rest.
