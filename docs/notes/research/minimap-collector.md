# Minimap button collector (research, 2026-12-01)

Owner: "we definitely also need a minimap addon button collector, we can just build that one by
hand unless you can use oneforalls and use our turtle icon". From OneForAll 6.5.0/6.7.0/6.7.1
source (collector files byte-identical); nothing run in game.

Answer: reuse OneForAll's collector; icon swap from outside is feasible (about 40 lines).

- Settings in `OneForAllDB.qol` (carried by a profile): `mmCollect` (bundled profile and v2
  baseline have false), `mmDir` (auto/top/bottom/left/right), `mmAutoClose` (0/5/10/15 s),
  `mmCollectPos` ({point, relPoint, x, y, 0.9}), `mmHide` (excluded by mmCollect), `logoColor`,
  `logoSize`.
- Collector: bar `OneForAllMinimapCollectorBar`, 8 per row, opened by clicking the button
  `OneForAllMinimapCollector` (on UIParent, free-floating, default TOPRIGHT -232,-36, 34x42 at
  scale 0.9, draggable). Left-click bar; right-click OneForAll's window; tooltip "OneForAll".
  While on, OneForAll hides its own rim button. Gathers named children of Minimap,
  MinimapBackdrop, MinimapCluster: LibDBIcon buttons always, other square 18-48 px Buttons;
  skips Blizzard parts and pins. `/ofa buttons` lists what it holds.
- Catches: Questie, Spoken, Forever Fishing (LibDBIcon), OpenMap (`OpenMapMinimapButton`),
  LittleTurtle's own `LittleTurtleMinimapButton` (clicks keep working in the bar). Shortest Path
  and Baganator are addon-compartment only. Blizzard's own minimap parts stay.
- Icon swap: textures `OneForAll.collectorIcon` and `OneForAll.collectorHi`. OneForAll re-applies
  its art only in `OneForAll.ApplyLogoColor` and `OneForAll.ApplyLogoSize` (the latter also at
  creation). At LittleTurtle's load: `hooksecurefunc(OneForAll, "ApplyLogoSize", apply)` and the
  same for "ApplyLogoColor". apply: save GetTexCoord once; on both textures set our texture,
  SetTexCoord(0,1,0,1), SetDesaturated(false), SetVertexColor(1,1,1); make the button square.
  Switch-off: put tex coords back, call OneForAll.ApplyLogoColor() and ApplyLogoSize().
  Do not hook MinimapCollectorRefresh (listener captured before LittleTurtle loads).
  Art: `Media/Logo.tga` (128x128, gold frame, transparent corners) fits as-is;
  `Media/LogoRound.tga` is opaque full-bleed and needs a ring or mask.
- Options: (a) collector wears the turtle, party-quest button sits inside the bar (default
  result; one visible turtle; tooltip line can be added with HookScript OnEnter); (b) our own
  button as opener: hack only, not recommended; (c) leave both.
- Overrides the 2026-11-30 rule "OneForAll's look is left alone" for this one button.
- Unverified: default place vs our layout, Logo.tga at 34 px, v2 takeover of changed mmCollect.
