# Watcom 9.5 function ledger

SETTLED freezes a public within the tested catalogue. PROVISIONAL sites are pinned by the tested spellings. FREE sites kept all measured public bytes and fixups equal. STRICT-SHARED includes explicit coverage holds where the SETTLED criteria fail and the matrix gives no observed NEAR edge.

| Unit | SETTLED | STRICT-SHARED | OPEN | Matrix alternatives | Groups / state |
| --- | --- | --- | --- | --- | --- |
| engine | 22 | 75 | 6 | 91477 | 6 |
| game_actors | 0 | 15 | 3 | 4394 | 1 |
| game_game | 1 | 36 | 12 | 11401 | 2 |
| game_gamedef | 3 | 9 | 2 | 1666 | 1 |
| game_menues | 1 | 10 | 0 | 2078 | 0 |
| game_player | 0 | 5 | 3 | 5558 | 2 |
| game_premap | 0 | 10 | 2 | 4291 | 1 |
| game_sector | 0 | 13 | 5 | 3784 | 1 |
| game_sounds | 4 | 9 | 0 | 813 | 0 |
| multi | 2 | 20 | 3 | 3923 | 3 |

## engine

Matrix build/workers/reach/live/engine. 90,818 successful and 659 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| keyhandler | 29/29 | 0 / 9 | — |
| spritewallfront | 348/348 | 0 / 3 | — |
| transmaskwallscan | 256/256 | 0 / 31 | — |
| setgamemode | 183/183 | 0 / 34 | — |
| hline | 804/804 | 0 / 48 | — |
| initcache | 16/16 | 0 / 5 | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (790), addboxlinum (498), wallscan (1200), loadboard (29), loadpalette (62), hline (364), transmaskvline (307), initengine (56), nextpage (84), printext16 (29), ceilscan (345), florscan (383), maskwallscan (1536), transmaskwallscan (83), saveboard (33), drawmasks (36), scansector (260), raytrace (203), loadtables (1), uninitengine (12), setgamemode (34), overwritesprite (40), makeradarang (1) |
| allocache | 114/114 | 0 / 19 | ceilscan (18), florscan (18), transmaskvline (7), nextpage (2), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (48), drawalls (10), hline (2), allocatepermanenttile (91), ksqrt (1), getangle (26), makepalookup (90) |
| printext | 571/571 | 0 / 64 | — |
| initspritelists | 76/76 | 0 / 12 | transmaskvline (7), copytilepiece (39), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), printext16 (25), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), loadpics (8), raytrace (39) |
| dragpoint | 58/58 | 0 / 12 | — |
| addclipline | 21/21 | 4 / 1 | — |
| keepaway | 244/244 | 0 / 9 | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (360), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), printext16 (25), makeradarang (31), scansector (256), setgamemode (84), grouvline (1566), movesprite (89), addclipline (1), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), allocache (34), uninitengine (12), changespritesect (6), makepalookup (90), raytrace (39) |
| updatesector | 151/151 | 0 / 15 | — |
| rotatepoint | 41/41 | 0 / 5 | ceilscan (18), florscan (18), transmaskvline (7), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), printext16 (29), makeradarang (32), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), ksqrt (1), getangle (26), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (90) |
| getmousevalues | 1/1 | 0 / 1 | — |
| printscreeninterrupt | 1/1 | 0 / 1 | — |
| drawline16 | 1405/1405 | 0 / 96 | transmaskvline (7), copytilepiece (65), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), rotatepoint (15), printext16 (29), makeradarang (32), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (16) |
| qsetmode640480 | 78/78 | 0 / 16 | initcache (1) |
| draw2dgrid | 536/536 | 0 / 57 | transmaskvline (7), initcache (1), copytilepiece (65), printext (34), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), rotatepoint (15), clear2dscreen (7), printext16 (29), makeradarang (32), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), drawline16 (909), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (74) |
| getzrange | 6940/6940 | 0 / 218 | initcache (1), printext (34), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (213), getspritescreencoord (5), printext256 (68), addclipline (1), printmessage16 (1), krand (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), makepalookup (90), overwritesprite (40) |
| makepalookup | 665/666 | 0 / 41 | transmaskvline (7), initcache (1), copytilepiece (65), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (214), getspritescreencoord (5), printext256 (68), getzrange (5061), makeradarang (53), setview (38), precache (56), wallmost (755), rotatesprite (5178), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), krand (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8) |
| stereoinit | 19/19 | 0 / 9 | — |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| drawrooms | 520/527 | 1 | — | — | CONDITIONAL reach sites |
| bunchfront | 299/312 | 4 | — | — | CONDITIONAL reach sites |
| calcwalls | 4004/4023 | 9 | — | — | CONDITIONAL reach sites |
| drawalls | 1597/1608 | 1 | — | — | engine/scansector |
| addboxlinum | 1113/1139 | 13 | — | — | engine/wallfront |
| ceilscan | 759/768 | 5 | — | — | CONDITIONAL reach sites |
| florscan | 819/828 | 5 | — | — | CONDITIONAL reach sites |
| wallscan | 2397/2397 | 0 | — | — | engine/raytrace |
| maskwallscan | 2365/2365 | 0 | — | — | engine/raytrace |
| loadboard | 108/118 | 4 | — | — | CONDITIONAL reach sites |
| saveboard | 148/154 | 3 | — | — | engine/raytrace |
| loadtables | 53/53 | 2 | — | — | CONDITIONAL reach sites |
| loadpalette | 187/187 | 0 | — | — | engine/scansector |
| transmaskvline | 610/610 | 0 | — | — | engine/scansector |
| initengine | 315/323 | 4 | — | — | CONDITIONAL reach sites |
| uninitengine | 42/46 | 8 | — | — | CONDITIONAL reach sites |
| nextpage | 219/220 | 1 | — | — | engine/scansector |
| allocatepermanenttile | 431/444 | 2 | — | — | CONDITIONAL reach sites |
| loadtile | 97/100 | 5 | — | — | CONDITIONAL reach sites |
| loadpics | 353/368 | 3 | scansector 7 / 0 | — | engine/scansector |
| showengineinfo | 23/23 | 2 | — | — | CONDITIONAL reach sites |
| resettiming | 0/0 | 0 | — | — | no compiled body alternatives |
| clipinsidebox | 893/912 | 9 | — | — | CONDITIONAL reach sites |
| clipinsideboxline | 773/787 | 9 | — | — | CONDITIONAL reach sites |
| getpixel16 | 106/108 | 1 | — | — | CONDITIONAL reach sites |
| screencapture | 1717/1736 | 9 | drawmaskwall 83 / 0 | — | engine/drawmaskwall |
| inside | 350/360 | 2 | — | — | CONDITIONAL reach sites |
| getangle | 103/108 | 5 | — | — | CONDITIONAL reach sites |
| ksqrt | 3/4 | 1 | — | — | CONDITIONAL reach sites |
| calcksqrt | 39/42 | 7 | — | — | CONDITIONAL reach sites |
| copytilepiece | 469/469 | 10 | — | — | CONDITIONAL reach sites |
| drawmasks | 390/390 | 0 | — | — | engine/scansector |
| drawsprite | 15152/15157 | 1 | — | — | CONDITIONAL reach sites |
| ceilspritescan | 544/555 | 7 | — | — | CONDITIONAL reach sites |
| ceilspritehline | 655/655 | 17 | — | — | CONDITIONAL reach sites |
| overwritesprite | 1757/1758 | 1 | — | — | engine/raytrace |
| permanentwritesprite | 1522/1522 | 48 | — | — | CONDITIONAL reach sites |
| setsprite | 59/66 | 8 | — | — | CONDITIONAL reach sites |
| movesprite | 182/202 | 10 | — | — | CONDITIONAL reach sites |
| animateoffs | 130/135 | 8 | — | — | CONDITIONAL reach sites |
| insertsprite | 4/5 | 1 | — | — | CONDITIONAL reach sites |
| insertspritesect | 47/49 | 1 | — | — | CONDITIONAL reach sites |
| insertspritestat | 47/49 | 1 | — | — | CONDITIONAL reach sites |
| deletesprite | 3/4 | 1 | — | — | CONDITIONAL reach sites |
| deletespritesect | 54/56 | 1 | — | — | CONDITIONAL reach sites |
| deletespritestat | 54/56 | 1 | — | — | CONDITIONAL reach sites |
| changespritesect | 28/30 | 2 | — | — | CONDITIONAL reach sites |
| changespritestat | 28/30 | 2 | — | — | CONDITIONAL reach sites |
| nextsectorneighborz | 325/332 | 17 | — | — | CONDITIONAL reach sites |
| zerohandler | 15/17 | 2 | — | — | CONDITIONAL reach sites |
| cansee | 814/839 | 22 | — | — | CONDITIONAL reach sites |
| hitscan | 2727/2758 | 36 | — | — | CONDITIONAL reach sites |
| neartag | 3632/3668 | 4 | — | — | CONDITIONAL reach sites |
| lintersect | 886/901 | 9 | — | — | CONDITIONAL reach sites |
| lastwall | 30/33 | 6 | — | — | CONDITIONAL reach sites |
| clipmove | 1047/1086 | 5 | — | — | CONDITIONAL reach sites |
| getcliplines | 6290/6359 | 1 | — | — | CONDITIONAL reach sites |
| qsetmode640350 | 29/29 | 2 | — | — | CONDITIONAL reach sites |
| clear2dscreen | 26/27 | 3 | — | — | CONDITIONAL reach sites |
| draw2dscreen | 1428/1430 | 2 | — | — | CONDITIONAL reach sites |
| printext16 | 501/501 | 0 | raytrace 4 / 0 | — | engine/raytrace |
| printmessage16 | 16/16 | 1 | — | — | CONDITIONAL reach sites |
| getspritescreencoord | 19/19 | 1 | — | — | CONDITIONAL reach sites |
| printext256 | 222/222 | 0 | — | — | engine/raytrace |
| krand | 13/15 | 2 | — | — | CONDITIONAL reach sites |
| makeradarang | 134/134 | 0 | scansector 31 / 0 | — | engine/scansector |
| setview | 139/143 | 14 | — | — | CONDITIONAL reach sites |
| precache | 130/130 | 4 | — | — | CONDITIONAL reach sites |
| wallmost | 1169/1186 | 8 | — | — | CONDITIONAL reach sites |
| setvesamode | 86/105 | 6 | — | — | CONDITIONAL reach sites |
| setverts | 134/134 | 0 | — | — | engine/raytrace |
| stereoblit | 44/44 | 2 | — | — | CONDITIONAL reach sites |
| stereoredblueblit | 19/19 | 2 | — | — | CONDITIONAL reach sites |
| setredbluepalette | 164/164 | 0 | — | — | engine/scansector |
| setbrightness | 30/30 | 3 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **engine/scansector**. OPEN scansector. STRICT constraints drawalls, drawmasks, loadpalette, loadpics, makeradarang, nextpage, setredbluepalette, transmaskvline.
- **engine/wallfront**. OPEN wallfront. STRICT constraints addboxlinum.
- **engine/raytrace**. OPEN raytrace. STRICT constraints maskwallscan, overwritesprite, printext16, printext256, saveboard, setverts, wallscan.
- **engine/drawmaskwall**. OPEN drawmaskwall. STRICT constraints screencapture.
- **engine/grouvline**. OPEN grouvline. STRICT constraints none.
- **engine/rotatesprite**. OPEN rotatesprite. STRICT constraints none.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| drawrooms | scansector (299), wallfront (725), spritewallfront (127), bunchfront (177), calcwalls (2481), drawalls (1106), addboxlinum (619), ceilscan (488), florscan (498), wallscan (1853), maskwallscan (294), printext16 (29), makeradarang (31), raytrace (203), saveboard (2), loadpics (7), overwritesprite (40) |
| scansector | keyhandler (4), drawrooms (139), wallfront (621), spritewallfront (121), calcwalls (2235), drawalls (930), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (90), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), bunchfront (120), getangle (26), allocache (34), uninitengine (12), makepalookup (90), makeradarang (1) |
| calcwalls | keyhandler (4), drawrooms (139), wallfront (591), spritewallfront (79), bunchfront (126), drawalls (930), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (256), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), allocache (34), uninitengine (12), makepalookup (90) |
| drawalls | keyhandler (4), drawrooms (139), wallfront (591), spritewallfront (79), bunchfront (126), calcwalls (1962), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (256), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), allocache (34), uninitengine (12), makepalookup (90) |
| addboxlinum | spritewallfront (127), bunchfront (177), calcwalls (2481), drawalls (1106) |
| maskwallscan | printext16 (29), raytrace (203), saveboard (2), overwritesprite (40) |
| loadboard | maskwallscan (1881), transmaskwallscan (99), printext16 (29), wallscan (302), raytrace (203), saveboard (2), overwritesprite (40) |
| saveboard | maskwallscan (1881), transmaskwallscan (99), loadboard (30), printext16 (29), wallscan (302), raytrace (203), overwritesprite (40) |
| loadpalette | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1200), loadboard (29), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), printext16 (29), makeradarang (32), scansector (256), maskwallscan (1536), transmaskwallscan (83), saveboard (33), setgamemode (84), allocatepermanenttile (91), ksqrt (1), getangle (26), raytrace (203), allocache (34), loadtables (1), uninitengine (12), makepalookup (90), overwritesprite (40) |
| transmaskvline | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (788), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1200), loadboard (29), loadpalette (62), hline (291), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), printext16 (29), makeradarang (32), scansector (255), maskwallscan (1536), transmaskwallscan (83), saveboard (33), allocatepermanenttile (91), ksqrt (1), getangle (26), raytrace (203), allocache (34), loadtables (1), uninitengine (12), makepalookup (90), setgamemode (34), overwritesprite (40) |
| initengine | keyhandler (8), scansector (276), wallfront (621), spritewallfront (121), calcwalls (2235), drawalls (930), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), nextpage (84), initcache (3), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), bunchfront (120), getangle (26), allocache (34), uninitengine (12), makepalookup (90), drawrooms (128) |
| uninitengine | ceilscan (18), florscan (18), transmaskvline (7), initengine (70), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (11), drawalls (10), hline (2), allocatepermanenttile (91), ksqrt (1), getangle (26), allocache (34), loadpalette (2), makepalookup (90), setgamemode (4) |
| nextpage | keyhandler (8), scansector (247), wallfront (621), spritewallfront (121), calcwalls (2235), drawalls (930), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (58), hline (364), transmaskvline (307), initengine (56), initcache (3), loadtile (26), loadpics (97), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (153), makeradarang (31), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), bunchfront (120), getangle (26), allocache (34), uninitengine (12), makepalookup (90), drawrooms (128) |
| loadpics | initcache (3), loadtile (26), drawmasks (36), allocatepermanenttile (91), allocache (34), setgamemode (4), makeradarang (1) |
| getpixel16 | ceilscan (18), florscan (18), transmaskvline (7), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (11), drawalls (10), ksqrt (1), getangle (26), loadpics (8), makepalookup (90) |
| screencapture | ceilscan (18), florscan (18), transmaskvline (7), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), makeradarang (32), scansector (11), drawalls (10), ksqrt (1), getangle (26), makepalookup (90) |
| drawmaskwall | transmaskvline (7), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), loadpics (8) |
| drawsprite | transmaskvline (7), drawmasks (189), drawmaskwall (2310), makeradarang (32), scansector (11), drawalls (10), loadpics (8), makepalookup (90) |
| ceilspritescan | keyhandler (4), drawrooms (139), wallfront (591), spritewallfront (121), calcwalls (2235), drawalls (930), addboxlinum (575), ceilscan (442), florscan (352), wallscan (1794), maskwallscan (1750), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), makeradarang (31), scansector (256), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), bunchfront (120), getangle (26), allocache (34), uninitengine (12), makepalookup (90) |
| overwritesprite | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1270), maskwallscan (1779), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), makeradarang (31), scansector (256), setgamemode (84), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), raytrace (164), allocache (34), uninitengine (12), makepalookup (90), printext16 (4) |
| permanentwritesprite | transmaskvline (7), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), printext16 (25), makeradarang (32), scansector (11), drawalls (10), loadpics (8), makepalookup (90), raytrace (39) |
| insertspritesect | transmaskvline (7), copytilepiece (39), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), printext16 (25), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), loadpics (8), raytrace (39) |
| insertspritestat | transmaskvline (7), copytilepiece (39), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), printext16 (25), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), insertspritesect (3), loadpics (8), raytrace (39) |
| deletespritesect | transmaskvline (7), copytilepiece (39), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), printext16 (25), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), loadpics (8), raytrace (39) |
| deletespritestat | transmaskvline (7), copytilepiece (39), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (8), printext16 (25), makeradarang (32), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), loadpics (8), raytrace (39) |
| cansee | transmaskvline (7), copytilepiece (39), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), printext16 (25), makeradarang (32), scansector (11), drawalls (10), grouvline (1566), movesprite (89), changespritesect (6), loadpics (8), makepalookup (90), raytrace (39) |
| clipmove | lintersect (735), dragpoint (25), lastwall (8), getzrange (422), allocatepermanenttile (9) |
| getcliplines | lintersect (735), dragpoint (25), lastwall (8), clipmove (517), allocatepermanenttile (9) |
| raytrace | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1270), maskwallscan (1779), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), printext16 (25), makeradarang (31), scansector (256), setgamemode (84), grouvline (1566), movesprite (89), addclipline (1), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), allocache (34), uninitengine (12), changespritesect (6), makepalookup (90) |
| draw2dscreen | transmaskvline (7), initcache (1), copytilepiece (65), printext (34), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), printext16 (29), makeradarang (32), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (90) |
| printext16 | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1270), maskwallscan (1779), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1193), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (571), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), makeradarang (31), scansector (256), setgamemode (84), grouvline (1566), movesprite (89), addclipline (1), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), qsetmode640350 (13), allocache (34), qsetmode640480 (15), uninitengine (12), changespritesect (6) |
| printext256 | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (1270), maskwallscan (1779), transmaskwallscan (77), loadboard (25), saveboard (35), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1229), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (215), getspritescreencoord (5), makeradarang (31), scansector (256), setgamemode (84), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), loadtables (5), allocatepermanenttile (91), ksqrt (1), getangle (26), qsetmode640350 (13), allocache (34), qsetmode640480 (15), uninitengine (12), changespritesect (6) |
| makeradarang | transmaskvline (7), initcache (1), copytilepiece (65), printext (34), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (214), getspritescreencoord (5), printext256 (68), getzrange (5061), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), krand (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (90) |
| rotatesprite | transmaskvline (7), initcache (1), copytilepiece (65), printext (34), drawmasks (189), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (214), getspritescreencoord (5), printext256 (68), getzrange (5061), makeradarang (53), setview (38), precache (56), wallmost (755), scansector (11), drawalls (10), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), krand (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8), makepalookup (90) |
| setvesamode | transmaskvline (7), initcache (1), copytilepiece (65), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (214), getspritescreencoord (5), printext256 (68), getzrange (5061), makeradarang (53), setview (38), precache (56), wallmost (755), rotatesprite (5178), makepalookup (362), scansector (11), drawalls (10), drawmasks (36), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), krand (1), qsetmode640350 (13), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), loadpics (8), printext (1) |
| setverts | keyhandler (4), drawrooms (139), wallfront (558), spritewallfront (79), bunchfront (126), calcwalls (1962), drawalls (794), addboxlinum (498), ceilscan (353), florscan (391), wallscan (968), transmaskwallscan (77), loadboard (25), saveboard (33), loadpalette (60), hline (364), transmaskvline (307), initengine (56), nextpage (84), initcache (3), loadtile (26), loadpics (101), showengineinfo (7), clipinsidebox (701), clipinsideboxline (545), getpixel16 (20), screencapture (918), inside (208), calcksqrt (14), copytilepiece (334), printext (289), drawmasks (188), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (735), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (215), getspritescreencoord (5), printext256 (68), getzrange (5061), makeradarang (53), setview (38), precache (56), wallmost (755), rotatesprite (5178), makepalookup (362), setvesamode (21), scansector (249), maskwallscan (1485), setgamemode (84), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), loadtables (5), allocatepermanenttile (91), ksqrt (1), krand (1), getangle (26), qsetmode640350 (13), allocache (34), qsetmode640480 (15), uninitengine (12), changespritesect (6) |
| setredbluepalette | maskwallscan (294), transmaskvline (7), initcache (1), copytilepiece (65), drawmaskwall (2310), drawsprite (12263), ceilspritescan (123), ceilspritehline (344), overwritesprite (1231), permanentwritesprite (988), setsprite (20), animateoffs (65), initspritelists (19), insertspritesect (25), insertspritestat (25), deletespritesect (31), deletespritestat (31), changespritestat (6), nextsectorneighborz (225), cansee (453), hitscan (1237), neartag (1422), lintersect (735), dragpoint (25), lastwall (8), clipmove (517), getcliplines (4352), keepaway (160), raytrace (731), updatesector (54), rotatepoint (15), drawline16 (939), clear2dscreen (7), draw2dgrid (243), draw2dscreen (795), printext16 (214), getspritescreencoord (5), printext256 (68), getzrange (5061), makeradarang (53), setview (38), precache (56), wallmost (755), rotatesprite (5178), makepalookup (362), setvesamode (21), setverts (53), scansector (11), drawalls (10), wallscan (302), drawmasks (36), grouvline (1566), movesprite (89), addclipline (1), printmessage16 (1), stereoredblueblit (5), krand (1), qsetmode640350 (13), stereoblit (15), qsetmode640480 (15), allocatepermanenttile (9), changespritesect (6), saveboard (2), printext (1) |

## game_actors

Matrix build/workers/ledger/fresh/game_actors. 4,352 successful and 42 failed. Current source/headers/flags fingerprint confirmed.

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| addweapon | 39/39 | 1 | — | — | CONDITIONAL reach sites |
| hitradius | 187/187 | 7 | — | — | CONDITIONAL reach sites |
| spawn_gib | 15/15 | 0 | — | — | game_actors/moveactors |
| ssp | 2/2 | 0 | moveexplosions 8 / 0; movestandables 4 / 0 | — | game_actors/moveactors |
| nuke | 13/13 | 1 | — | — | CONDITIONAL reach sites |
| spawn_blood | 28/28 | 0 | moveexplosions 24 / 0 | — | game_actors/moveactors |
| ms | 232/235 | 8 | — | — | CONDITIONAL reach sites |
| movefta | 75/78 | 4 | — | — | CONDITIONAL reach sites |
| ifsquished | 68/70 | 0 | moveactors 51 / 9 | moveactors #639 ifsquished reuse (actors.c:252:5) (12360/501/7713) | game_actors/moveactors |
| ifhitsectors | 8/8 | 1 | — | — | CONDITIONAL reach sites |
| ifhitbyweapon | 43/43 | 0 | moveactors 31 / 1; movestandables 29 / 0 | moveactors #700 ifhitbyweapon operand-subexpression (actors.c:272:23) (12360/499/5237) | game_actors/moveactors |
| guts | 32/32 | 0 | moveactors 21 / 1 | moveactors #731 guts stage (actors.c:290:2, +296) (12360/501/7717) | game_actors/moveactors |
| moveweapons | 188/192 | 12 | — | — | CONDITIONAL reach sites |
| moveplayers | 150/150 | 11 | — | — | CONDITIONAL reach sites |
| movefx | 100/105 | 10 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **game_actors/moveactors**. OPEN moveactors, moveexplosions, movestandables. STRICT constraints guts, ifhitbyweapon, ifsquished, spawn_blood, spawn_gib, ssp.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| moveactors | addweapon (2), hitradius (15), spawn_gib (8), spawn_blood (17), ms (63), movefta (23), ifhitsectors (2) |
| moveplayers | movefx (1) |
| movefx | addweapon (2), hitradius (15), spawn_gib (8), ssp (2), spawn_blood (20), ms (63), movefta (23), ifsquished (26), ifhitsectors (2), ifhitbyweapon (16), guts (11), moveactors (307), moveweapons (26), moveexplosions (252), moveplayers (61) |

## game_game

Matrix build/workers/ledger/fresh/game_game. 11,055 successful and 346 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| write_userdefs | 15/15 | 0 / 4 | — |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| inittimer | 1/3 | 1 | — | — | CONDITIONAL reach sites |
| uninittimer | 0/2 | 1 | — | — | CONDITIONAL reach sites, no compiled body alternatives |
| keytimerstuff | 258/258 | 13 | — | — | CONDITIONAL reach sites |
| level_load_hook | 0/0 | 0 | — | — | no compiled body alternatives |
| timerhandler | 11/17 | 2 | — | — | CONDITIONAL reach sites |
| gameexit | 40/45 | 2 | — | — | CONDITIONAL reach sites |
| getpackets | 564/565 | 0 | waitforeverybody 391 / 42; sync 362 / 13 | sync #376 getpackets stage (game.c:435:70, +443) (2832/119/1319); waitforeverybody #340 getpackets stage (game.c:430:30, +433) (1952/93/1184) | game_game/displayhighscores |
| next_text_shade | 17/17 | 0 | main 6 / 2; dobonus 12 / 8; update_menu_cursor 6 / 2; displayhighscores 6 / 2 | displayhighscores #1492 next_text_shade stage (game.c:637:2, +641) (1024/48/358); dobonus #1493 next_text_shade stage (game.c:637:2, +641) (3536/157/907); main #1492 next_text_shade stage (game.c:637:2, +641) (7472/302/2782); update_menu_cursor #1492 next_text_shade stage (game.c:637:2, +641) (448/20/33) | game_game/displayhighscores |
| FTA | 21/22 | 0 | moveeffectors 20 / 4 | moveeffectors #1566 FTA save (game.c:666:2, +667, 668, 669) (14016/436/9090) | game_game/lotsofglass |
| myos | 31/31 | 0 | strget 20 / 0; update_menu_cursor 16 / 0 | — | game_game/displayhighscores |
| gametext | 130/131 | 1 | strget 80 / 0; nonsharedkeys 84 / 3; main 83 / 3; dobonus 84 / 3 | dobonus #1614 gametext inline (game.c:723:9, +699, 724) (3536/157/1578); main #1614 gametext inline (game.c:723:9, +699, 724) (7472/301/431); nonsharedkeys #1676 gametext stage (game.c:698:17, +724) (2080/111/18) | game_game/displayhighscores |
| minitext | 92/94 | 2 | operatefta 61 / 8; strget 59 / 7; dobonus 69 / 8; displayhighscores 61 / 6 | displayhighscores #1776 minitext stage (game.c:739:21, +756) (1024/50/231); dobonus #1821 minitext scope (game.c:742:13, +735) (3536/157/908); operatefta #1810 minitext scope (game.c:741:13, +735) (560/28/5); strget #1816 minitext scope (game.c:741:13, +732) (1024/56/518) | game_game/displayhighscores |
| gamenumber | 6/7 | 1 | nonsharedkeys 2 / 0 | — | game_game/displayhighscores |
| LocateTheLocator | 60/60 | 2 | — | — | CONDITIONAL reach sites |
| EGS | 224/228 | 0 | lotsofglass 195 / 30 | lotsofglass #2259 EGS statements (game.c:874:5) (480/7/216) | game_game/lotsofglass |
| cacheit | 1528/1530 | 36 | — | — | CONDITIONAL reach sites |
| genspriteremaps | 66/69 | 4 | — | — | CONDITIONAL reach sites |
| numtext | 4/5 | 1 | dobonus 6 / 0; displayhighscores 2 / 0 | — | game_game/displayhighscores |
| numtext_fixed | 31/31 | 0 | — | — | game_game/displayhighscores |
| scratchmarks | 30/30 | 3 | — | — | CONDITIONAL reach sites |
| animatesprites | 798/799 | 0 | displayrooms 603 / 18 | displayrooms #4387 animatesprites temp (game.c:1250:47, +1252) (3316/120/2271) | game_game/displayhighscores |
| draw_water_distortion | 34/34 | 0 | displayrooms 13 / 0 | — | game_game/displayhighscores |
| comlinehelp | 11/11 | 1 | — | — | CONDITIONAL reach sites |
| checkcommandline | 110/113 | 7 | — | — | CONDITIONAL reach sites |
| wait_for_players | 25/27 | 1 | main 16 / 0 | — | game_game/displayhighscores |
| displaystatus | 169/169 | 0 | main 109 / 0 | — | game_game/displayhighscores |
| playback | 109/122 | 3 | main 69 / 3 | main #6269 playback operand-subexpression (game.c:1859:22) (7472/302/586) | game_game/displayhighscores |
| record | 27/27 | 0 | — | — | game_game/displayhighscores |
| domovethings | 70/84 | 3 | sync 38 / 0; main 40 / 2 | main #6306 domovethings reuse (game.c:1913:5) (7472/297/2296) | game_game/displayhighscores |
| cameratext | 11/11 | 0 | main 8 / 0 | — | game_game/displayhighscores |
| movetransports | 633/633 | 0 | — | — | game_game/displayhighscores |
| read_userdefs | 80/80 | 3 | — | — | CONDITIONAL reach sites |
| saveplayer | 25/37 | 6 | — | — | CONDITIONAL reach sites |
| loadplayer | 35/47 | 4 | — | — | CONDITIONAL reach sites |
| opendemoread | 45/46 | 4 | — | — | CONDITIONAL reach sites |
| closedemowrite | 77/79 | 5 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **game_game/displayhighscores**. OPEN displayhighscores, displayrooms, dobonus, main, nonsharedkeys, operatefta, strget, sync, update_menu_cursor, waitforeverybody. STRICT constraints animatesprites, cameratext, displaystatus, domovethings, draw_water_distortion, gamenumber, gametext, getpackets, minitext, movetransports, myos, next_text_shade, numtext, numtext_fixed, playback, record, wait_for_players.
- **game_game/lotsofglass**. OPEN lotsofglass, moveeffectors. STRICT constraints EGS, FTA.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| gamenumber | minitext (11) |
| scratchmarks | animatesprites (1) |
| animatesprites | keytimerstuff (121), gameexit (9), getpackets (289), waitforeverybody (16), sync (128), operatefta (18), FTA (9), myos (19), gametext (65), minitext (43), strget (103), LocateTheLocator (33), EGS (12), cacheit (247), genspriteremaps (5), numtext_fixed (4), scratchmarks (3), domovethings (25) |
| draw_water_distortion | animatesprites (1) |
| displayrooms | keytimerstuff (121), gameexit (9), getpackets (289), waitforeverybody (16), sync (128), operatefta (18), FTA (9), myos (19), gametext (65), minitext (43), strget (103), LocateTheLocator (33), EGS (12), cacheit (247), genspriteremaps (5), numtext_fixed (4), scratchmarks (2), animatesprites (24), domovethings (25) |
| main | playback (1) |

## game_gamedef

Matrix build/workers/reach/live/game_gamedef. 1,572 successful and 94 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| ispecial | 9/9 | 1 / 5 | — |
| isaltok | 1/1 | 1 / 0 | — |
| passone | 1/1 | 0 / 1 | — |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| getincangle | 26/26 | 0 | parse 10 / 2 | parse #22 getincangle save (gamedef.c:44:2, +49, 50) (6600/189/4377) | game_gamedef/execute |
| getlabel | 16/16 | 2 | — | — | CONDITIONAL reach sites |
| keyword | 26/27 | 3 | — | — | CONDITIONAL reach sites |
| transword | 55/55 | 5 | — | — | CONDITIONAL reach sites |
| transnum | 55/55 | 5 | — | — | CONDITIONAL reach sites |
| parsecommand | 554/576 | 45 | — | — | CONDITIONAL reach sites |
| loadefs | 92/98 | 6 | — | — | CONDITIONAL reach sites |
| furthestangle | 234/234 | 7 | — | — | CONDITIONAL reach sites |
| move_actor | 136/136 | 0 | execute 92 / 0 | — | game_gamedef/execute |

### OPEN groups

- **game_gamedef/execute**. OPEN execute, parse. STRICT constraints getincangle, move_actor.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| parsecommand | getincangle (3), ispecial (1), transword (2), transnum (14) |
| loadefs | parsecommand (87) |
| move_actor | parse (1) |
| parse | ispecial (1), isaltok (1), getlabel (4), keyword (5), transword (2), transnum (6), parsecommand (164), loadefs (13), furthestangle (15), move_actor (83), execute (1) |
| execute | getincangle (8), ispecial (1), isaltok (1), getlabel (4), keyword (5), transword (2), transnum (6), parsecommand (164), loadefs (13), furthestangle (15), move_actor (1), parse (1) |

## game_menues

Matrix build/workers/ledger/fresh/game_menues. 2,060 successful and 18 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| resetparallax | 5/5 | 1 / 1 | — |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| initmenus | 261/261 | 9 | — | — | CONDITIONAL reach sites |
| draw_menu_slider | 112/112 | 5 | — | — | CONDITIONAL reach sites |
| menutext | 183/183 | 7 | — | — | CONDITIONAL reach sites |
| probe | 101/101 | 4 | — | — | CONDITIONAL reach sites |
| draw_and_probe | 35/36 | 1 | — | — | CONDITIONAL reach sites |
| menus | 493/510 | 23 | — | — | CONDITIONAL reach sites |
| draw_pause_sign | 33/33 | 1 | — | — | CONDITIONAL reach sites |
| vscrn | 23/23 | 2 | — | — | CONDITIONAL reach sites |
| initlava | 94/94 | 1 | — | — | CONDITIONAL reach sites |
| movelava | 664/664 | 18 | — | — | CONDITIONAL reach sites |

Every public is STRICT. Coverage holds prevent declaring the unit closed.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| draw_and_probe | menus (6) |
| menus | initmenus (17), menutext (34), probe (23) |

## game_player

Matrix build/workers/reach/live/game_player. 5,444 successful and 114 failed. Current source/headers/flags fingerprint confirmed.

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| kickview | 78/78 | 3 | — | — | CONDITIONAL reach sites |
| shoot | 567/581 | 1 | processinput 441 / 57 | processinput #826 shoot stage (player.c:130:43, +131) (15692/376/11361) | game_player/processinput |
| animateknuckles | 64/64 | 3 | — | — | CONDITIONAL reach sites |
| getinput | 330/333 | 9 | — | — | CONDITIONAL reach sites |
| update_air | 101/101 | 0 | processinput 55 / 2 | processinput #3350 update_air stage (player.c:527:2, +528) (15714/388/11564) | game_player/processinput |

### OPEN groups

- **game_player/processinput**. OPEN processinput, spawn_pistol_tracer. STRICT constraints shoot, update_air.
- **game_player/displayweapon**. OPEN displayweapon. STRICT constraints none.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| displayweapon | kickview (43), spawn_pistol_tracer (66), shoot (115), animateknuckles (41), player.h::setsprite (3) |

## game_premap

Matrix build/workers/ledger/fresh/game_premap. 4,179 successful and 112 failed. Current source/headers/flags fingerprint confirmed.

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| render_camera_tile | 7/13 | 6 | — | — | CONDITIONAL reach sites |
| render_sprite_camera | 13/13 | 1 | — | — | CONDITIONAL reach sites |
| render_mirror | 366/366 | 12 | — | — | CONDITIONAL reach sites |
| resetplayer | 216/218 | 1 | — | — | game_premap/prelevel |
| resetprestat | 116/117 | 0 | prelevel 88 / 13 | prelevel #2949 resetprestat stage (premap.c:829:2, +838) (9992/296/6756) | game_premap/prelevel |
| newgame | 342/342 | 16 | — | — | CONDITIONAL reach sites |
| enterlevel | 324/405 | 25 | — | — | CONDITIONAL reach sites |
| check_file_id | 71/75 | 6 | — | — | CONDITIONAL reach sites |
| newscore | 58/58 | 4 | — | — | CONDITIONAL reach sites |
| getscorename | 6/6 | 1 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **game_premap/prelevel**. OPEN prelevel, spawn. STRICT constraints resetplayer, resetprestat.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| prelevel | spawn (19), render_mirror (45), resetplayer (35) |

## game_sector

Matrix build/workers/reach/live/game_sector. 3,704 successful and 80 failed. Current source/headers/flags fingerprint confirmed.

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| checkcursectnums | 11/11 | 0 | operatesectors 5 / 3 | operatesectors #1 checkcursectnums reuse (sector.c:36:5) (10312/383/7391) | game_sector/cheatkeys |
| findplayer | 85/85 | 6 | — | — | CONDITIONAL reach sites |
| doanimations | 191/193 | 8 | — | — | CONDITIONAL reach sites |
| getanimationgoal | 3/3 | 0 | operatesectors 4 / 0 | — | game_sector/cheatkeys |
| setanimation | 41/41 | 0 | operatesectors 52 / 11 | operatesectors #310 setanimation loops (sector.c:126:5) (10316/383/7381) | game_sector/cheatkeys |
| animatecamsprite | 85/85 | 5 | — | — | CONDITIONAL reach sites |
| animatewalls | 282/283 | 8 | — | — | CONDITIONAL reach sites |
| activatewarpelevators | 66/66 | 0 | operatesectors 47 / 6 | operatesectors #722 activatewarpelevators loops (sector.c:244:5) (10316/383/7366) | game_sector/cheatkeys |
| operatemasterswitches | 9/11 | 2 | checkhitswitch 3 / 0 | — | game_sector/cheatkeys |
| operateforcefields | 34/34 | 0 | cheatkeys 26 / 4; checkhitswitch 25 / 1 | cheatkeys #2073 operateforcefields decl (sector.c:648:5) (7616/264/3317); checkhitswitch #2077 operateforcefields save (sector.c:647:2, +652) (1744/78/907) | game_sector/cheatkeys |
| checkhitwall | 403/408 | 11 | — | — | CONDITIONAL reach sites |
| checkhitceiling | 288/288 | 10 | — | — | CONDITIONAL reach sites |
| allignwarpelevators | 30/30 | 2 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **game_sector/cheatkeys**. OPEN cheatkeys, checkhitswitch, checksectors, operateactivators, operatesectors. STRICT constraints activatewarpelevators, checkcursectnums, getanimationgoal, operateforcefields, operatemasterswitches, setanimation.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| operatesectors | findplayer (7), doanimations (48), animatecamsprite (29), animatewalls (88) |
| operateactivators | checkcursectnums (4), findplayer (7), doanimations (48), setanimation (27), animatecamsprite (29), animatewalls (88), activatewarpelevators (37), operatesectors (21) |
| cheatkeys | checkcursectnums (3), findplayer (7), doanimations (48), setanimation (25), animatecamsprite (29), animatewalls (88), activatewarpelevators (35), operatesectors (15), operateactivators (8), checkhitswitch (1) |
| checkhitswitch | checkcursectnums (3), findplayer (7), doanimations (48), setanimation (25), animatecamsprite (29), animatewalls (88), activatewarpelevators (35), operatesectors (887), operateactivators (2), operateforcefields (3), cheatkeys (251) |
| checkhitceiling | checkhitswitch (1) |
| checksectors | checkcursectnums (3), findplayer (7), doanimations (48), setanimation (25), animatecamsprite (29), animatewalls (88), activatewarpelevators (35), operatesectors (7), operateactivators (13), operateforcefields (21), cheatkeys (232), checkhitwall (179), checkhitceiling (95) |

## game_sounds

Matrix build/workers/reach/live/game_sounds. 803 successful and 10 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| bootleg_cache_reset | 5/5 | 0 / 3 | — |
| init_bootleg_cache | 1/1 | 0 / 1 | — |
| USRHOOKS_GetMem | 2/2 | 0 / 2 | — |
| TestCallBack | 11/11 | 1 / 2 | — |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| bootleg_cache_alloc | 20/20 | 1 | — | — | CONDITIONAL reach sites |
| bootleg_cache_pop | 11/11 | 2 | — | — | CONDITIONAL reach sites |
| USRHOOKS_FreeMem | 11/11 | 2 | — | — | CONDITIONAL reach sites |
| loadsounds | 45/46 | 3 | — | — | CONDITIONAL reach sites |
| playmusic | 12/15 | 3 | — | — | CONDITIONAL reach sites |
| xyzsound | 389/395 | 17 | — | — | CONDITIONAL reach sites |
| spritesound | 8/8 | 1 | — | — | CONDITIONAL reach sites |
| stopsound | 8/8 | 1 | — | — | CONDITIONAL reach sites |
| pan3dsound | 247/247 | 12 | — | — | CONDITIONAL reach sites |

Every public is STRICT. Coverage holds prevent declaring the unit closed.

## multi

Matrix build/workers/reach/live/multi. 3,848 successful and 75 failed. Current source/headers/flags fingerprint confirmed.

### SETTLED

| Public | Compiled / attempted | Pinned / free sites | Layout-only donors (alternatives) |
| --- | --- | --- | --- |
| netinitconnection | 240/240 | 0 / 40 | — |
| processreservedmessage | 523/525 | 0 / 37 | netuninitconnection (20), simulateint (13), sendpacket (126), getpacket (494), initcrc (41), getcrc (5), installbicomhandlers (4), uninstallbicomhandlers (1), allocbicom (5) |

### STRICT-SHARED and coverage holds

| Public | Compiled / attempted | Conditional sites | Direct NEAR witnesses / protected edits | Best protected single by target (extent / shapes / byte differences) | Group or hold |
| --- | --- | --- | --- | --- | --- |
| initmultiplayers | 116/119 | 4 | — | — | CONDITIONAL reach sites |
| uninitmultiplayers | 48/48 | 2 | — | — | CONDITIONAL reach sites |
| netoff | 0/2 | 1 | — | — | CONDITIONAL reach sites, no compiled body alternatives |
| comon | 271/280 | 23 | — | — | CONDITIONAL reach sites |
| comoff | 57/60 | 4 | — | — | CONDITIONAL reach sites |
| netsend | 120/126 | 5 | — | — | CONDITIONAL reach sites |
| comsend | 79/79 | 1 | — | — | CONDITIONAL reach sites |
| nethandler | 28/28 | 2 | — | — | CONDITIONAL reach sites |
| comhandler | 84/84 | 5 | — | — | CONDITIONAL reach sites |
| netuninitconnection | 55/55 | 5 | — | — | CONDITIONAL reach sites |
| convalloc32 | 16/18 | 1 | — | — | CONDITIONAL reach sites |
| simulateint | 49/53 | 2 | — | — | CONDITIONAL reach sites |
| initcrc | 346/346 | 6 | — | — | CONDITIONAL reach sites |
| getcrc | 24/24 | 3 | — | — | CONDITIONAL reach sites |
| installbicomhandlers | 26/44 | 6 | — | — | CONDITIONAL reach sites |
| uninstallbicomhandlers | 4/9 | 1 | — | — | CONDITIONAL reach sites |
| allocbicom | 55/55 | 1 | — | — | CONDITIONAL reach sites |
| sendlogon | 55/55 | 4 | — | — | CONDITIONAL reach sites |
| sendlogoff | 27/27 | 1 | — | — | CONDITIONAL reach sites |
| getoutputcirclesize | 17/17 | 1 | — | — | CONDITIONAL reach sites |

### OPEN groups

- **multi/neton**. OPEN neton. STRICT constraints none.
- **multi/sendpacket**. OPEN sendpacket. STRICT constraints none.
- **multi/getpacket**. OPEN getpacket. STRICT constraints none.

### Layout-only measurements

| Public | Edited neighbours and counts |
| --- | --- |
| uninitmultiplayers | initmultiplayers (18) |
| getpacket | netinitconnection (7), netuninitconnection (20), simulateint (13), sendpacket (126) |
| installbicomhandlers | initcrc (20), getcrc (5) |

## Out of scope

### Original assembly

STRICT 20.

| Unit | Count | STRICT | Other publics |
| --- | --- | --- | --- |
| a_asm | 20 | 20 | — |
| multi_data | 0 | 0 | — |
| global | 0 | 0 | — |
### Watcom 10 Sound System

CODE_BYTES_MATCH 14, STRICT 360, NEAR_MATCH 1.

| Unit | Count | STRICT | Other publics |
| --- | --- | --- | --- |
| ass_adlibfx | 13 | 12 | ADLIBFX_ErrorString (CODE_BYTES_MATCH) |
| ass_al_midi | 26 | 25 | AL_SetVoiceTimbre (NEAR_MATCH) |
| ass_awe32 | 13 | 13 | — |
| ass_blastold | 51 | 49 | BLASTER_ErrorString (CODE_BYTES_MATCH), BLASTER_GetEnv (CODE_BYTES_MATCH) |
| ass_dma | 7 | 7 | — |
| ass_dpmi | 7 | 7 | — |
| ass_fx_man | 15 | 14 | FX_ErrorString (CODE_BYTES_MATCH) |
| ass_gmtimbre | 0 | 0 | — |
| ass_gus | 4 | 4 | — |
| ass_gusmidi | 14 | 11 | GUS_ErrorString (CODE_BYTES_MATCH), GUS_GetPatchMap (CODE_BYTES_MATCH), GUSMIDI_LoadPatch (CODE_BYTES_MATCH) |
| ass_guswave | 18 | 17 | GUSWAVE_ErrorString (CODE_BYTES_MATCH) |
| ass_irq | 5 | 5 | — |
| ass_ll_man | 5 | 5 | — |
| ass_midi | 26 | 26 | — |
| ass_mpu401 | 15 | 15 | — |
| ass_multivoc | 36 | 36 | — |
| ass_music | 22 | 21 | MUSIC_ErrorString (CODE_BYTES_MATCH) |
| ass_pas16 | 42 | 41 | PAS_ErrorString (CODE_BYTES_MATCH) |
| ass_pcfx | 14 | 13 | PCFX_ErrorString (CODE_BYTES_MATCH) |
| ass_pitch | 5 | 5 | — |
| ass_sndsrc | 17 | 14 | SS_ErrorString (CODE_BYTES_MATCH), SS_DetectSoundSource (CODE_BYTES_MATCH), SS_Init (CODE_BYTES_MATCH) |
| ass_task_man | 18 | 18 | — |
| ass_user | 2 | 2 | — |
