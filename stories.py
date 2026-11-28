"""stories.py — news-image-20261128 v1 story data (P21).

Saturday 28 November 2026, UTC day in progress at build (~19:30Z).
50 stories, 9 regions. Every fact reported on 28 Nov; nothing dated
29 Nov. UTC times are reported day-parts rounded to the nearest
half-hour; all events occurred before the 19:30Z build time.
One fix vs the prep spec: ALSO #29 shortened to 38 chars
("Kyiv used Israeli satellite for drones") so every ALSO fits the
40-char one-line gate.
"""
WHY_IT_MATTERS = ("A school blast killed seven children in Afghanistan "
  "while Russia claimed a record 1,246 drones downed and Kyiv offered a "
  "Black Sea ceasefire. At the same time, Labor lost Victoria after 12 "
  "years, Taiwan voted under Chinese warplanes, and a court convicted "
  "Kenya's Shakahola cult leader over 123 deaths.")

COUNTS_LINE = "SATURDAY \u00b7 50 STORIES \u00b7 ALL FROM THIS ONE DAY"
DAY_LINE = "Saturday 28 November 2026"
TICKER = "SATURDAY 28 NOVEMBER 2026 - THE WORLD IN ONE DAY"
SUBHEAD = ("School blast kills seven in Kunar \u00b7 Record drone claims "
           "\u00b7 Labor loses Victoria after 12 years")

NUMBERS = [
    ("1,246", "drones Russia claims downed overnight"),
    ("7", "students killed in the Kunar school blast"),
    ("12 YRS", "of Labor rule ends in Victoria"),
    ("33", "Chinese warplanes around Taiwan"),
    ("123", "deaths in the Mackenzie verdict"),
    ("+2.3%", "Nasdaq climbs; gold up 3.8%"),
]

UTC_SLOTS = [
    ("05:00", "Kunar school blast"),
    ("07:30", "1,246 drones 'downed'"),
    ("08:30", "Labor concedes Victoria"),
    ("10:00", "Taiwan polls open"),
    ("15:00", "Germany passes budget"),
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

# LEADS (#1-#3): (headline, deck, city, region, certainty, source, scene-key)
LEADS = [
    ("Seven children killed in blast beside Afghan school",
     "An explosion at a mining-explosives depot beside a middle school "
     "in Asadabad killed seven students and hurt about 97.",
     "ASADABAD", "sa", "REPORTED", "AP / Reuters", "school-blast"),
    ("Russia claims 1,246 drones downed; Kyiv offers truce at sea",
     "Moscow claims 1,246 drones downed overnight - unverified. Kyiv "
     "says 141 of 162 Russian drones were downed and offers a Black "
     "Sea ceasefire.",
     "KYIV", "eu", "CLAIM", "Reuters", "drone-night"),
    ("Labor loses Victoria after 12 years in a landslide",
     "Conservatives swept Victoria's state election, ending 12 years "
     "of Labor rule. Ben Carroll conceded; Liberal leader Jess Wilson "
     "becomes premier.",
     "MELBOURNE", "oc", "OFFICIAL", "AP", "victoria-vote"),
]

# MEDIUMS (#4-#13): (badge, headline, deck, city, region, certainty,
# source, scene-key)
MEDIUMS = [
    ("TAIWAN VOTES", "Taiwan votes as China sends warplanes",
     "Voters chose mayors in 22 cities and counties, plus a referendum "
     "on the nuclear-free policy, as China sent 33 warplanes.",
     "TAIPEI", "ea", "REPORTED", "Reuters", "taiwan-polls"),
    ("2 MSF DEAD", "Israeli strike kills two MSF staff in Gaza",
     "The army acknowledged the strike outside a clinic in Gaza City. "
     "It brings the medical charity's staff killed in Gaza to 17.",
     "GAZA CITY", "me", "OFFICIAL", "MSF / AP", "gaza-clinic"),
    ("MISSILE DOWN", "Saudi defences down Houthi missile over Riyadh",
     "The coalition says it downed the missile aimed at the capital - "
     "the third weapon type fired at the kingdom in 72 hours.",
     "RIYADH", "me", "REPORTED", "Reuters", "riyadh-sky"),
    ("SNAP VOTE", "Spain votes Sunday in snap election; right leads",
     "Final polls put the conservative People's Party ahead of PM "
     "Sanchez's Socialists, with far-right Vox third.",
     "MADRID", "eu", "REPORTED", "AP", "spain-vote"),
    ("EURO 556BN", "Germany passes record 556bn euro budget",
     "The Bundestag approved it 317-260, with 210.4bn euros in new "
     "borrowing - the second-highest since World War II.",
     "BERLIN", "eu", "OFFICIAL", "Reuters", "berlin-budget"),
    ("123 DEAD", "Kenya cult leader guilty over 123 deaths",
     "A Mombasa court found preacher Paul Mackenzie guilty of "
     "manslaughter after he told followers to fast to death.",
     "MOMBASA", "af", "OFFICIAL", "AP", "kenya-court"),
    ("8 DEAD", "Peru helicopter crashes in VRAEM, killing eight",
     "It went down rescuing a military patrol in the remote valley. "
     "The pilot, the sole survivor, was flown to Lima.",
     "VRAEM", "la", "REPORTED", "AP", "peru-crash"),
    ("SHIP SEIZED", "US disables ship 'breaching' Iran blockade",
     "US forces disabled the Palau-flagged Pacific Archer in the Gulf "
     "of Oman as Iran said blockade-breaking operations had begun.",
     "GULF OF OMAN", "me", "REPORTED", "AP", "gulf-ship"),
    ("MONEY BAN", "Argentina bars its central bank from printing money",
     "Congress voted to bar the central bank from printing money to pay "
     "government bills, a pillar of Milei's inflation fight.",
     "BUENOS AIRES", "la", "OFFICIAL", "AP", "argentina-vote"),
    ("MARKETS", "Stocks jump and gold climbs as oil slides",
     "The S and P 500 rose 1.6% and the Nasdaq 2.3%; gold rose 3.8% "
     "to $3,668.50; Brent fell 4% to $90.84.",
     "NEW YORK", "na", "REPORTED", "Markets", "markets-board"),
]

# PINS 1-13 (lon, lat) — match LEADS + MEDIUMS cities in order.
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

# ALSO #14-#50: (number, text, source, region). Each text <= 40 chars.
ALSO = [
    (14, "S. Sudan voter sign-up ends tonight", "UN", "af"),
    (15, "UN peacekeepers to leave S. Lebanon", "AP", "me"),
    (16, "UN: hunger to deepen in Middle East", "UN", "me"),
    (17, "S&P cuts France's outlook", "S&P", "eu"),
    (18, "Brazil names new finance minister", "Reuters", "la"),
    (19, "Mexico complains to US over tip line", "AP", "na"),
    (20, "Italy plans biggest hunt expansion", "Reuters", "eu"),
    (21, "Chile unions call countrywide rallies", "AP", "la"),
    (22, "Venezuela to lift bans on dissenters", "Reuters", "la"),
    (23, "Turkiye summons Georgian envoy", "AP", "eu"),
    (24, "S. Korea returns six North Koreans", "AP", "ea"),
    (25, "Japan holds missile drill in India", "Reuters", "sa"),
    (26, "Hungary lifts drone chief entry ban", "AP", "eu"),
    (27, "Yandex to launch robot deliveries", "Reuters", "eu"),
    (28, "Gulf, Baghdad, Iran eye security talks", "Reuters", "me"),
    (29, "Kyiv used Israeli satellite for drones", "Reuters", "eu"),
    (30, "El Nino floods hit Peru and Ecuador", "AP", "la"),
    (31, "Two jets clip wingtips in Washington", "AP", "na"),
    (32, "Sudan: 383,000 displaced in Kordofan", "UN", "af"),
    (33, "Mecca pact defence talks, round two", "AP", "me"),
    (34, "Kazakh blogger jailed for a decade", "Reuters", "ea"),
    (35, "Zelenskyy: Putin can't be near Trump", "Reuters", "eu"),
    (36, "Pentagon denies air force cloud hack", "AP", "na"),
    (37, "Hamas: al-Hayya's son survived strike", "Reuters", "me"),
    (38, "Ukraine drones hit Tula plant, refinery", "Reuters", "eu"),
    (39, "Iran vows to break the port blockade", "Reuters", "me"),
    (40, "Eight bodies found on Canaries boat", "AP", "af"),
    (41, "Brazilians lured to Russia's war, robbed", "AP", "la"),
    (42, "Eisenkot seals coalition deal", "AP", "me"),
    (43, "Uganda starts first mRNA Ebola trial", "Reuters", "af"),
    (44, "Measles deaths at historic low", "WHO", "gl"),
    (45, "Kyiv offers Black Sea ceasefire", "Reuters", "eu"),
    (46, "NATO lines up $700M air defence aid", "Reuters", "eu"),
    (47, "Turkish, Pakistani FMs meet in Islamabad", "AP", "sa"),
    (48, "Ukraine: no wider war with Libya", "Reuters", "eu"),
    (49, "Russian flotilla turns back off Benghazi", "Reuters", "af"),
    (50, "Ukraine braces for punishing winter", "AP", "eu"),
]

DATE_CHECK_LEFT_OUT = ("Left out, before Saturday: the Cairo fuel-truck "
    "fire that killed 30 (Fri 27 Nov); Mount Mayon's eruption (Fri); the "
    "Eagles' 39-38 win over the Cowboys (Fri); 2,000 refugees reaching "
    "Spain's Canaries in one day (Fri).")
DATE_CHECK_BACKGROUND = ("Shown only as background: the wider Russia-"
    "Ukraine war; the Gaza war; the Shakahola cult's earlier convictions.")
DATE_CHECK_NOT_YET = ("Not yet: Spain's snap election result (votes Sun "
    "29 Nov); Taiwan local election results (counting ongoing); South "
    "Sudan's final registration tally; Moscow's reply to Kyiv's Black "
    "Sea ceasefire offer.")

HOW_SURE = ("HOW SURE: CONFIRMED = 2+ outlets \u00b7 OFFICIAL = the "
    "authority's own word \u00b7 CLAIM = one side's account \u00b7 "
    "REPORTED = carried by the wires \u00b7 ONGOING = still unfolding.")
SOURCES_LINE = ("Sources: AP, Reuters, AFP, Al Jazeera, The Guardian, "
    "UN, WHO, S&P, Markets. Times in UTC as reported.")
