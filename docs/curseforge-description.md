<!-- Text for the CurseForge project page. Summary goes in the short "Summary" field. -->

**Summary:** A better out-of-the-box setup for WoW: Forever. One install brings recommended addons and sets up layout, keybindings and settings on first login, with a switch to undo each.

# LittleTurtle Forever

A better out-of-the-box experience for World of Warcraft: Forever.

Install this one addon with the CurseForge app. It brings a few recommended addons with it and sets up your interface the first time you log in. Everything it changes can be switched back off, and it keeps the standard Blizzard look.

## What it sets up

Once per character, on first login:

| Step | What it does |
| --- | --- |
| **Interface layout** | Adds a "LittleTurtle" layout to Edit Mode and switches to it. |
| **Keybindings** | The same twelve keys on every action bar (1 2 3 4, Q E R F, Z X C V), with Ctrl, Shift and Alt for the other bars. Your keybindings are saved first. Keys the game binds by default go back to their defaults; keys you or other addons have bound elsewhere are left alone. |
| **Game settings** | Extra action bars, auto-loot, class-coloured nameplates, health and mana text, combined bags and more. |
| **OneForAll settings** | Switches OneForAll to a tuned profile. |
| **Map marks** | Each kind of map and minimap mark from one addon: town marks from Shortest Path Forever, quest marks from Questie, nothing twice, on OpenMap's seamless map. |

- **Reversible:** each step is a switch in Options > AddOns > LittleTurtle. Switching one off puts back what you had. For keybindings that is every key LittleTurtle changed.
- **Help window:** `/lt help` shows what was applied and what each step does.

## Leveling with friends

Accept a quest in a party and a Share button offers it to your group with one click. The minimap button offers all your quests at once.

## Installed with it

- **OneForAll - Forever:** dungeons, loot, professions, talents and quality-of-life tools.
- **Spoken: English:** voiced quests, gossip, zone lore and books.
- **Auctionator:** a simpler auction house with shopping lists.
- **Questie** (with QuestieDB): quest givers, turn-ins and objectives on the map.
- **Baganator:** one bag window with search and an optional category view.
- **Shortest Path Forever:** plans the trip to a place or quest (walking, flights, boats, portals), shows the way, and marks innkeepers, trainers, banks and other town services.
- **OpenMap:** one seamless world map: every zone joined together, zoom from the whole world down to street level.

Use the CurseForge app so these are installed automatically.

## Good to know

- **OpenMap's first question:** the first time you open the map, OpenMap asks you to choose your map. Pick **OpenMap**. "Classic" hides the dungeon entrances; `/lt mapmarks` brings them back.
- **Download size:** this is a big install. OpenMap's map art is about 230 MB, and Spoken: English brings the English voice packs for quests, places, books and bosses, which are large too.
- **Updating from an earlier version:** run `/lt mapmarks` once on each character to pick up the OpenMap settings.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options |
| `/lt help` | Open the help window |
| `/lt restore all` | Undo everything. Use `layout`, `keybinds`, `settings`, `oneforall` or `mapmarks` in place of `all` to undo one step. |
| `/lt layout` | Apply the layout again |
| `/lt keybinds` | Apply the keybindings again |
| `/lt settings` | Apply the game settings again |
| `/lt oneforall` | Apply the OneForAll profile again |
| `/lt mapmarks` | Apply the map marks again |
| `/lt share` | Offer all your quests to the party |
| `/lt list` | Show which parts are switched on |
