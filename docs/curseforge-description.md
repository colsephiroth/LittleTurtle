# LittleTurtle Forever

A better out-of-the-box experience for World of Warcraft: Forever.

Install this one addon with the CurseForge app. It brings a few recommended addons with it and sets up your interface the first time you log in. Everything it changes can be switched back off, and it keeps the standard Blizzard look.

## Before you install

- **This installs other addons too.** The CurseForge app adds the addons LittleTurtle needs. That is expected.
- **It takes a while.** Some of them are large, over 3 GB in total, mostly voice packs.
- **LittleTurtle shows as installed last.** The other addons download first, so give it a few minutes.

## What it sets up

Once per character, on first login:

| Step | What it does |
| --- | --- |
| **Interface layout** | Adds a "LittleTurtle" layout to Edit Mode and switches to it. Loot rolls come up above your player frame, not over the action bars. |
| **Keybindings** | The same twelve keys on every action bar (1 2 3 4, Q E R F, Z X C V), with Ctrl, Shift and Alt for the other bars. Your keybindings are saved first. Keys the game binds by default go back to their defaults; keys you or other addons have bound elsewhere are left alone. |
| **Game settings** | Extra action bars, auto-loot, class-coloured nameplates, health and mana text, power bars on party frames, combined bags, the interact key, relaxed ping and more. |
| **Quest and vendor helpers** | Switches OneForAll to a tuned profile: it accepts and turns in quests, sells junk and repairs. |
| **Map marks** | Each kind of mark from one addon: town marks from Shortest Path Forever, quest marks on the map from Questie, quest progress on nameplates from OneForAll, nothing twice, on OpenMap's seamless map. |
| **Other addons' setup** | Answers the other addons' first-time questions for you, so you are not met by a row of windows, and puts Questie and Baganator on a profile of their own. |

- **Reversible:** each step is a switch in Options > AddOns > LittleTurtle. Switching one off puts back what you had. For keybindings that is every key LittleTurtle changed.
- **Help window:** `/lt help` shows what was applied and what each step does.

## Minimap buttons

The turtle button on the minimap keeps the other addons' minimap buttons out of the way. Left-click it to show them. Right-click it for LittleTurtle's options. Switch it off and every button is back where it was.

## Leveling with friends

Accept a quest in a party and a Share button offers it to your group with one click. The button with the yellow question mark offers your quests for the area you are in, all at once. Right-click it to switch sharing on or off.

## Installed with it

- **OneForAll - Forever:** dungeons, loot, professions, talents and quality-of-life tools.
- **Spoken: English:** voiced quests, gossip, zone lore and books.
- **Auctionator:** a simpler auction house with shopping lists.
- **Questie** (with QuestieDB): quest givers, turn-ins and objectives on the map. LittleTurtle puts it on a profile of its own: Questie's icons beside the game's objective areas and turn-ins, and a quest tracker with text sized like the game's, the quests of your zone, and no play buttons.
- **Baganator:** one bag window with search. LittleTurtle sets it up with categories, sorted when opened.
- **Shortest Path Forever:** plans the trip to a place or quest (walking, flights, boats, portals), shows the way, and marks innkeepers, trainers, banks and other town services.
- **OpenMap:** one seamless world map: every zone joined together, zoom from the whole world down to street level.
- **Forever Fishing:** one-button fishing, lure and gear handling, and a catch journal. It mutes music, ambience and dialogue while you fish. LittleTurtle sets them to 20% instead.
- **Auto Potion:** macros that always use the best healing potion or Healthstone, mana potion, food, drink and bandage in your bags. You find them in your macros (`/macro`): put the ones you want on your bars.
- **GatherMate2:** remembers where you find herbs, ore, fishing pools and chests, and marks them on the world map and the minimap. It starts empty and fills in as you gather.

Use the CurseForge app so these are installed automatically.

## Good to know

- **First-time questions:** the other addons' welcome windows and questions are answered for you. OneForAll's setup window and Spoken's welcome are skipped, Questie uses the LittleTurtle profile, QuestieTrace collects no data, and OpenMap starts with its own map. Baganator's welcome window still opens once: close it.
- **Location sharing:** one of those answers switches OpenMap's sharing on. OpenMap shares your position, class and level with your guild and with friends who use OpenMap. To switch it off: OpenMap's menu > More > Sharing > "Share where you are".
- **Pins shared with your group:** Map marks switches on two of OpenMap's pin settings. A pin you drop on OpenMap's map is sent, with the note you typed, to your party or raid, and the pins they send are added to yours. To switch either off: OpenMap's menu > More > Sharing.
- **Planning a journey:** Alt-click a quest icon or any spot on the map to plan a journey with Shortest Path Forever. On the minimap, Ctrl-click a quest icon.
- **Turn-ins:** Questie's turn-in icons are off, because the game shows its own on the map and the minimap.
- **No coordinates:** the coordinates on the map and the minimap are off, in the game, OpenMap and Questie.
- **Download size:** this is a big install. OpenMap's map art is about 230 MB. Spoken: English brings the English voice packs for quests, places and books: about 3.1 GB, not counting the bosses pack.
- **Tooltip:** at your mouse it goes away as soon as you point elsewhere, where the game would fade it slowly. The health bar under it is hidden. A switch for each in the options.
- **Already use some of these addons?** On the first run you get LittleTurtle's setup, also over settings you had made in them. What you had is saved, and switching the step off gives it back. Location sharing you had declined stays off.
- **Updates:** nothing to do. LittleTurtle brings its setup up to date by itself at your next login and leaves what you changed by hand as it is. If an update has a new value for something you changed, it says so once, and `/lt reconcile` takes it.

## Commands

| Command | What it does |
| --- | --- |
| `/lt` | Open the options |
| `/lt help` | Open the help window |
| `/lt restore all` | Undo everything. Use `layout`, `keybinds`, `settings`, `oneforall`, `mapmarks` or `addons` in place of `all` to undo one step. |
| `/lt layout` | Apply the layout again |
| `/lt keybinds` | Apply the keybindings again |
| `/lt settings` | Apply the game settings again |
| `/lt oneforall` | Apply the OneForAll profile again |
| `/lt mapmarks` | Apply the map marks again |
| `/lt addons` | Answer the other addons' open questions and set their settings again |
| `/lt defaults` | Set everything back to LittleTurtle's setup |
| `/lt reconcile` | Take LittleTurtle's update for something you changed, and nothing else |
| `/lt share` | Offer your quests for this area to the party |
| `/lt buttons` | List the minimap buttons the turtle button holds |
| `/lt list` | Show which parts are switched on |

## About this addon

- I made this with Claude Fable 5.2 for my friends and I. We are new players, and it gives us all the same setup the easy way.
- You are welcome to use it and to suggest changes.
- It is tuned for a good out-of-the-box experience for players who will probably never hit level 60, not for endgame play.
