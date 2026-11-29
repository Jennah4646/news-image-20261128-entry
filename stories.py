"""stories.py — news-image-20261128 v2 "The Saturday Ledger" story data.

Full closed day Saturday 28 November 2026 (build ~22:20 UTC, day complete).
50 stories, 9 regions. Format: 3 VERDICTS (#1-3, full illustrated scenes)
+ LEDGER #4-#50 (one line each, region chip + number + headline).

Verified facts only; every story reported on 28 Nov 2026. Sources named.
Taiwan results are the CEC complete count (16:20 UTC 28 Nov). Moscow's reply
to the Black Sea offer had still not come by day's end — stated as such.
Ledger lines are kept to 34 characters so each fits one line in its column.
No future events, no theme-ban content.
"""

PAPER = "THE SATURDAY LEDGER"
DAY_LINE = "Saturday 28 November 2026"
DATE_SHORT = "28 November 2026"
SUBLINE = ("Seven dead at a school in Kunar \u00b7 1,246 drones claimed \u00b7 "
           "Labor loses Victoria \u00b7 Taiwan ends nuclear-free policy")
COUNTS_LINE = "50 STORIES \u00b7 9 REGIONS \u00b7 ALL FROM SATURDAY"

WHY_IT_MATTERS = ("Seven children died in a school blast in Afghanistan; "
  "Russia claimed a record 1,246 drones downed while Kyiv's Black Sea truce "
  "offer went unanswered; Labor lost Victoria after 12 years; Taiwan voted, "
  "then scrapped its nuclear-free policy.")

NUMBERS = [
    ("1,246", "drones Russia claims downed overnight"),
    ("11\u201310", "KMT\u2013DPP split in Taiwan's local vote"),
    ("12 YRS", "of Labor rule ends in Victoria"),
    ("7.43M", "yes votes end Taiwan's nuclear-free policy"),
    ("+2.3%", "Nasdaq climbs; gold up 3.8%"),
]

UTC_SLOTS = [
    ("05:00", "Kunar school blast"),
    ("07:30", "drones claimed"),
    ("08:30", "Labor concedes"),
    ("10:00", "Taiwan polls open"),
    ("16:20", "Taiwan count done"),
]

REGIONS = [
    ("EUROPE", 15, "eu"),
    ("MIDDLE EAST", 10, "me"),
    ("LATIN AMERICA", 7, "la"),
    ("AFRICA", 6, "af"),
    ("NORTH AMERICA", 4, "na"),
    ("EAST ASIA", 3, "ea"),
    ("SOUTH ASIA", 3, "sa"),
    ("OCEANIA", 1, "oc"),
    ("GLOBAL", 1, "gl"),
]

REGION_COLOURS = {
    "eu": (195, 186, 217), "na": (170, 194, 229),
    "me": (245, 237, 162), "af": (246, 198, 154),
    "ea": (245, 237, 162), "sea": (183, 220, 187),
    "la": (170, 194, 229), "oc": (183, 220, 207),
    "gl": (232, 224, 208), "sa": (245, 237, 162),
}

# VERDICTS (#1-3): each answers the day's biggest question in one word.
# Keys: verdict, question, headline, outcome, why, city, region,
# certainty, source, scene.
VERDICTS = [
    {
        "verdict": "SEVEN DEAD",
        "question": "WHAT HIT THE SCHOOL?",
        "headline": "Seven children killed in blast beside Afghan school",
        "outcome": ("A depot blast beside a middle school in Asadabad killed "
                    "seven students and hurt about 97."),
        "why": ("The day's sharpest loss — a depot, not a bomb."),
        "city": "ASADABAD", "region": "sa", "certainty": "REPORTED",
        "source": "AP / Reuters", "scene": "school-blast",
    },
    {
        "verdict": "WAITING ON MOSCOW",
        "question": "WILL THE BLACK SEA GO QUIET?",
        "headline": "1,246 drones claimed; Kyiv offers a truce at sea",
        "outcome": ("Moscow claims 1,246 drones downed; Kyiv offers a Black "
                    "Sea ceasefire. Moscow has not replied."),
        "why": ("A truce offer sits unanswered while both sides claim "
                "record drone kills."),
        "city": "KYIV", "region": "eu", "certainty": "CLAIM",
        "source": "Reuters", "scene": "drone-night",
    },
    {
        "verdict": "LANDSLIDE",
        "question": "WHO RUNS VICTORIA NOW?",
        "headline": "Labor loses Victoria after 12 years in a landslide",
        "outcome": ("Australia's conservatives swept Victoria, ending 12 "
                    "years of Labor rule. Jess Wilson becomes the first "
                    "popularly elected female premier."),
        "why": ("Twelve years of Labor rule end; a first for a woman "
                "premier."),
        "city": "MELBOURNE", "region": "oc", "certainty": "OFFICIAL",
        "source": "AP", "scene": "victoria-vote",
    },
]

# LEDGER #4-#50: (num, text, source, region). One line each (<=34 chars).
LEDGER = [
    (4, "KMT keeps Taipei; DPP doubles", "CNA", "ea"),
    (5, "Two MSF staff killed in Gaza", "MSF / AP", "me"),
    (6, "Saudi downs missile over Riyadh", "Reuters", "me"),
    (7, "Spain votes Sunday; right leads", "AP", "eu"),
    (8, "Germany passes \u20ac556bn budget", "Reuters", "eu"),
    (9, "Cult leader guilty: 123 deaths", "AP", "af"),
    (10, "Peru helicopter crash kills eight", "AP", "la"),
    (11, "US disables ship in Gulf of Oman", "AP", "me"),
    (12, "Argentina bars money-printing", "AP", "la"),
    (13, "Stocks jump, gold up, oil down", "Markets", "na"),
    (14, "S. Sudan voter sign-up ends", "UN", "af"),
    (15, "UN troops to leave S. Lebanon", "AP", "me"),
    (16, "UN: hunger to deepen in Mideast", "UN", "me"),
    (17, "S&P cuts France's outlook", "S&P", "eu"),
    (18, "Brazil names new finance minister", "Reuters", "la"),
    (19, "Mexico protests US tip line", "AP", "na"),
    (20, "Italy plans biggest hunt expansion", "Reuters", "eu"),
    (21, "Chile unions call country rallies", "AP", "la"),
    (22, "Venezuela to lift dissenter bans", "Reuters", "la"),
    (23, "Turkiye summons Georgian envoy", "AP", "eu"),
    (24, "S. Korea returns six North Koreans", "AP", "ea"),
    (25, "Japan holds missile drill in India", "Reuters", "sa"),
    (26, "Hungary lifts drone chief ban", "AP", "eu"),
    (27, "Seven killed in Nizhin strike", "RFE/RL", "eu"),
    (28, "Gulf, Baghdad, Iran weigh talks", "Reuters", "me"),
    (29, "Ukraine used Israeli satellite", "Reuters", "eu"),
    (30, "El Nino floods hit Peru, Ecuador", "AP", "la"),
    (31, "Two jets clip wingtips in D.C.", "AP", "na"),
    (32, "Sudan: 383,000 displaced", "UN", "af"),
    (33, "Mecca pact defence talks again", "AP", "me"),
    (34, "Kazakh blogger jailed for a decade", "Reuters", "ea"),
    (35, "Zelenskyy: Putin is no friend", "Reuters", "eu"),
    (36, "Pentagon denies cloud hack", "AP", "na"),
    (37, "Hamas: al-Hayya's son survived", "Reuters", "me"),
    (38, "Ukraine drones hit Tula plant", "Reuters", "eu"),
    (39, "Iran vows to break port blockade", "Reuters", "me"),
    (40, "Eight dead found on Canaries boat", "AP", "af"),
    (41, "Brazilians lured to Russia's war", "AP", "la"),
    (42, "Eisenkot seals coalition deal", "AP", "me"),
    (43, "Uganda starts mRNA Ebola trial", "Reuters", "af"),
    (44, "Measles deaths at historic low", "WHO", "gl"),
    (45, "Kyiv waits for Moscow's reply", "RFE/RL", "eu"),
    (46, "NATO lines up $700M air aid", "Reuters", "eu"),
    (47, "Turkish, Pakistani FMs meet", "AP", "sa"),
    (48, "Ukraine: no wider war with Libya", "Reuters", "eu"),
    (49, "Russian flotilla turns back", "Reuters", "af"),
    (50, "Ukraine braces for hard winter", "AP", "eu"),
]

# LEDGER as dicts (what render.py consumes).
LEDGER_DICTS = [
    {"num": n, "text": t, "source": s, "region": r}
    for (n, t, s, r) in LEDGER
]

# PINS 1-13 (lon, lat) — verdicts 1-3 + ledger #4-#13, in story order.
# Pin 11 is a SEA pin (Gulf of Oman) — the event is at sea; documented.
PINS = [
    (71.15, 34.87),    # 1 Asadabad
    (30.52, 50.45),    # 2 Kyiv
    (144.96, -37.81),  # 3 Melbourne
    (121.56, 25.03),   # 4 Taipei
    (34.47, 31.50),    # 5 Gaza City
    (46.67, 24.71),    # 6 Riyadh
    (-3.70, 40.42),    # 7 Madrid
    (13.40, 52.52),    # 8 Berlin
    (39.67, -4.05),    # 9 Mombasa
    (-73.80, -12.50),  # 10 VRAEM
    (59.00, 24.50),    # 11 Gulf of Oman (SEA)
    (-58.38, -34.60),  # 12 Buenos Aires
    (-74.01, 40.71),   # 13 New York
]

DATE_CHECK_LEFT_OUT = ("Left out, before Saturday: the Cairo fuel-truck "
    "fire that killed 30 (Fri 27 Nov); Mount Mayon's eruption (Fri); the "
    "Eagles' 39-38 win over the Cowboys (Fri); 2,000 refugees reaching "
    "Spain's Canaries in one day (Fri).")
DATE_CHECK_BACKGROUND = ("Shown only as background: the wider Russia-"
    "Ukraine war; the Gaza war; the Shakahola cult's earlier convictions.")
DATE_CHECK_NOT_YET = ("Not yet: Spain's snap election result (votes Sun "
    "29 Nov); South Sudan's final registration tally (sign-up ended Sat "
    "night); Moscow's reply to Kyiv's Black Sea ceasefire offer (still "
    "none at day's end).")

HOW_SURE = ("HOW SURE: CONFIRMED = 2+ outlets \u00b7 OFFICIAL = the "
    "authority's own word \u00b7 CLAIM = one side's account \u00b7 "
    "REPORTED = carried by the wires \u00b7 ONGOING = still unfolding.")
SOURCES_LINE = ("Sources: AP, Reuters, AFP, Al Jazeera, The Guardian, UN, "
    "WHO, S&P, Markets, CNA, RFE/RL, CEC. Times in UTC as reported. "
    "Scenes are drawn illustrations, not photographs.")
