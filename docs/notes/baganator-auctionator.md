# Baganator and Auctionator

- What is here: why each was added, and that LittleTurtle sets nothing in either.
- Moved here from `CLAUDE.md` on 2026-12-01. The wording is the old file's.
- Baganator's welcome window, left alone on purpose: `first-run-windows.md`.
- A bundled Baganator configuration is open item 7 in `open-items.md`.

- **Baganator** (CurseForge project 914482, slug `baganator`; 46 release files tagged 1.60.x on
  2026-11-30).
  - Added 2026-11-30 as a CurseForge dependency only, not in the `.toc`.
  - It replaces the stock bag window when installed; OneForAll lists it as its one optional
    dependency and draws its upgrade arrows and junk coins on its item buttons.
  - The owner likes its category view.
  - LittleTurtle sets nothing in it (same decision as for Questie), and its settings have not been
    researched.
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


## LittleTurtle's Baganator profile

Other addons' setup creates the LittleTurtle profile through Baganator's import API when it
is missing. It switches the first character live and points later characters at the same
profile, with a reload for Baganator to pick it up. A profile already named LittleTurtle
is reused. The prior selection is saved per character and restored if the character is
still on LittleTurtle. The bundled values omit saved positions and character data. Check
the welcome window, the first import and the later-character reload with the game client.
