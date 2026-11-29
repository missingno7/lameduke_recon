FIELDS = {
    "ps": [
        (0x00, "i", "h"), (0x0a, "posx", "i"), (0x0e, "posy", "i"), (0x12, "posz", "i"),
        (0x16, "horiz", "i"), (0x1a, "oposx", "i"), (0x1e, "oposy", "i"), (0x22, "oposz", "i"),
        (0x26, "poszv", "i"), (0x36, "score", "I"), (0x3a, "bobcounter", "i"),
        (0x3e, "ang", "h"), (0x44, "cursectnum", "h"), (0x54, "health", "h"),
        (0x56, "newowner", "h"), (0x60, "fta", "26s"), (0x7a, "ftq", "h"),
        (0x86, "music", "I"), (0x8a, "gm", "B"), (0x8b, "weapon_clock", "B"),
        (0x8c, "skill", "B"), (0x8d, "level", "B"), (0x8e, "volume", "B"),
        (0x8f, "on_ground", "B"), (0xa3, "knuckle_incs", "B"),
        (0xa5, "walking_snd_toggle", "B"), (0xaf, "actors_killed", "B"),
    ],
    "sprite": [
        (0, "x", "i"), (4, "y", "i"), (8, "z", "i"), (12, "cstat", "B"),
        (13, "shade", "b"), (14, "xrepeat", "B"), (15, "yrepeat", "B"),
        (16, "picnum", "h"), (18, "ang", "h"), (20, "xvel", "h"), (22, "yvel", "h"),
        (24, "zvel", "h"), (26, "owner", "h"), (28, "sectnum", "h"), (30, "statnum", "h"),
        (32, "lotag", "h"), (34, "hitag", "h"), (36, "extra", "h"),
    ],
    "sector": [
        (0, "wallptr", "H"), (2, "wallnum", "H"), (4, "ceilingpicnum", "h"), (6, "floorpicnum", "h"),
        (8, "ceilingheinum", "h"), (10, "floorheinum", "h"), (12, "ceilingz", "i"), (16, "floorz", "i"),
        (20, "ceilingshade", "b"), (21, "floorshade", "b"), (22, "ceilingxpanning", "B"),
        (23, "floorxpanning", "B"), (24, "ceilingypanning", "B"), (25, "floorypanning", "B"),
        (26, "ceilingstat", "B"), (27, "floorstat", "B"), (28, "ceilingpal", "B"), (29, "floorpal", "B"),
        (30, "visibility", "B"), (31, "lotag", "h"), (33, "hitag", "h"), (35, "extra", "h"),
    ],
    "wall": [
        (0, "x", "i"), (4, "y", "i"), (8, "point2", "h"), (10, "picnum", "h"), (12, "overpicnum", "h"),
        (14, "shade", "b"), (15, "cstat", "h"), (17, "xrepeat", "B"), (18, "yrepeat", "B"),
        (19, "xpanning", "B"), (20, "ypanning", "B"), (21, "nextsector1", "h"), (23, "nextwall1", "h"),
        (25, "nextsector2", "h"), (27, "nextwall2", "h"), (29, "lotag", "h"), (31, "hitag", "h"),
        (33, "extra", "h"),
    ],
}


