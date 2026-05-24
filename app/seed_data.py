from datetime import date
from .models import db, Event

# ---------------------------------------------------------------------------
# Week themes — long-running bars across each week of Becky's plan
# ---------------------------------------------------------------------------
THEMES = [
    {"title": "Relax Week",     "start": (2026, 5, 24), "end": (2026, 5, 30), "wk": "#1"},
    {"title": "Animal Week",    "start": (2026, 5, 31), "end": (2026, 6, 6),  "wk": "#2"},
    {"title": "Music Week",     "start": (2026, 6, 7),  "end": (2026, 6, 13), "wk": "#3"},
    {"title": "Nature Week",    "start": (2026, 6, 14), "end": (2026, 6, 20), "wk": "#4"},
    {"title": "Yeti Week (Father's Day)", "start": (2026, 6, 21), "end": (2026, 6, 27), "wk": "#5"},
    {"title": "Freedom Week",   "start": (2026, 6, 28), "end": (2026, 7, 4),  "wk": "#6"},
    {"title": "Water Week",     "start": (2026, 7, 5),  "end": (2026, 7, 11), "wk": "#7"},
    {"title": "St George Trip", "start": (2026, 7, 12), "end": (2026, 7, 18), "wk": "#8"},
    {"title": "Game Week",      "start": (2026, 7, 19), "end": (2026, 7, 25), "wk": "#9"},
    {"title": "Space Week",     "start": (2026, 7, 26), "end": (2026, 8, 1),  "wk": "#10"},
    {"title": "Movie Week",     "start": (2026, 8, 2),  "end": (2026, 8, 8),  "wk": "#11"},
    {"title": "Art Week",       "start": (2026, 8, 9),  "end": (2026, 8, 14), "wk": "#12"},
    {"title": "Last Weekend of Summer!", "start": (2026, 8, 15), "end": (2026, 8, 16), "wk": "#13"},
]

# ---------------------------------------------------------------------------
# Utah County festivals/carnivals/rodeos (planned dates)
# ---------------------------------------------------------------------------
FESTIVALS = [
    {"title": "Eagle Mountain Pony Express Days (kickoff week)", "start": (2026, 5, 25), "end": (2026, 5, 30), "city": "Eagle Mountain", "cat": "festival"},
    {"title": "Cedar Hills Family Festival", "start": (2026, 5, 30), "end": (2026, 6, 6), "city": "Cedar Hills", "cat": "festival"},
    {"title": "Vineyard Days", "start": (2026, 6, 2), "end": (2026, 6, 6), "city": "Vineyard", "cat": "festival"},
    {"title": "Springville Art City Days", "start": (2026, 6, 6), "end": (2026, 6, 13), "city": "Springville", "cat": "festival", "notes": "Carnival, parade, balloon fest, rodeo"},
    {"title": "Pony Express Demolition Derby", "start": (2026, 6, 6), "city": "Eagle Mountain", "cat": "rodeo"},
    {"title": "Oremfest", "start": (2026, 6, 8), "end": (2026, 6, 13), "city": "Orem", "cat": "festival", "notes": "Concerts, carnival, parade, fireworks"},
    {"title": "Saratoga Splash", "start": (2026, 6, 10), "end": (2026, 6, 13), "city": "Saratoga Springs", "cat": "festival"},
    {"title": "Pony Express PRCA Rodeo", "start": (2026, 6, 11), "end": (2026, 6, 13), "city": "Eagle Mountain", "cat": "rodeo"},
    {"title": "Fork Fest (Neon Trees)", "start": (2026, 6, 12), "end": (2026, 6, 13), "city": "American Fork — Mary & Art Dye Park", "cat": "music", "notes": "32 bands, 3 stages, food trucks"},
    {"title": "Pleasant Grove Strawberry Days + Rodeo", "start": (2026, 6, 12), "end": (2026, 6, 20), "city": "Pleasant Grove", "cat": "festival"},
    {"title": "Provo Freedom Festival (run-up)", "start": (2026, 6, 15), "end": (2026, 7, 4), "city": "Provo", "cat": "festival"},
    {"title": "Lehi Round-Up + PRCA Rodeo", "start": (2026, 6, 24), "end": (2026, 6, 27), "city": "Lehi", "cat": "rodeo"},
    {"title": "Provo Balloon Fest", "start": (2026, 7, 2), "end": (2026, 7, 4), "city": "Provo Bicentennial Park", "cat": "festival", "notes": "Sunrise balloon launches"},
    {"title": "Colonial Fest", "start": (2026, 7, 2), "end": (2026, 7, 4), "city": "Provo", "cat": "festival"},
    {"title": "Stadium of Fire + Grand Parade", "start": (2026, 7, 4), "city": "Provo", "cat": "fireworks", "notes": "Book tickets early"},
    {"title": "Mapleton Pioneer Days", "start": (2026, 7, 10), "end": (2026, 7, 18), "city": "Mapleton", "cat": "festival", "notes": "Parade, 5K, helicopter ping-pong drop, fireworks"},
    {"title": "American Fork Steel Days", "start": (2026, 7, 18), "end": (2026, 7, 25), "city": "American Fork", "cat": "festival"},
    {"title": "Spanish Fork Fiesta Days + Rodeo", "start": (2026, 7, 22), "end": (2026, 7, 25), "city": "Spanish Fork", "cat": "rodeo"},
    {"title": "Santaquin Orchard Days", "start": (2026, 7, 26), "end": (2026, 8, 2), "city": "Santaquin", "cat": "festival", "notes": "Little Buck-a-Roo + main rodeo, fireworks"},
    {"title": "Utah County Fair", "start": (2026, 7, 29), "end": (2026, 8, 1), "city": "Spanish Fork Fairgrounds", "cat": "festival", "notes": "Livestock, bull riding, demo derby, carnival"},
    {"title": "World Folk Festival", "start": (2026, 7, 30), "end": (2026, 8, 1), "city": "Springville", "cat": "festival"},
    {"title": "Highland Fling", "start": (2026, 7, 30), "end": (2026, 8, 1), "city": "Highland", "cat": "festival", "notes": "Art show, hot-air balloons"},
    {"title": "Salem Days", "start": (2026, 8, 1), "end": (2026, 8, 9), "city": "Salem", "cat": "festival"},
    {"title": "Lindon Days", "start": (2026, 8, 3), "end": (2026, 8, 10), "city": "Lindon", "cat": "festival", "notes": "Parade, Jr rodeo, car show Aug 8, candy scramble, chess tourney, 5K"},
    {"title": "Alpine Days", "start": (2026, 8, 8), "end": (2026, 8, 15), "city": "Alpine", "cat": "festival"},
    {"title": "Payson Golden Onion Days", "start": (2026, 8, 28), "end": (2026, 9, 7), "city": "Payson", "cat": "festival", "notes": "Carnival, parade, fireworks, 5K/10K, car show"},
]

# ---------------------------------------------------------------------------
# Activity ideas seeded as Suggestions (Becky/Marc can adopt with one tap)
# Tagged by week and kid (who).
# ---------------------------------------------------------------------------
IDEAS = [
    # Week 1 — Relax Week
    {"title": "Backyard cookout + cemetery flag visit", "start": (2026, 5, 25), "cat": "family", "who": "Everyone", "notes": "Memorial Day — teach the boys"},
    {"title": "Family movie + popcorn night", "start": (2026, 5, 26), "cat": "movie", "who": "Everyone"},
    {"title": "Pajama-day morning", "start": (2026, 5, 30), "cat": "family", "who": "Everyone", "notes": "Late breakfast + board games"},
    {"title": "Murdock Canal Trail bike ride", "start": (2026, 5, 27), "cat": "family", "who": "Everyone", "notes": "Flat, kid-friendly — Emma in trailer"},
    {"title": "Walkie-talkie hike (Stranger Things kickoff)", "start": (2026, 5, 28), "cat": "nature", "who": "Heather"},
    {"title": "Donut tour: Beyond Glaze + Provo Bakery", "start": (2026, 5, 30), "cat": "food", "who": "Joseph", "notes": "Joseph's Food Scout report #1"},
    {"title": "Read-aloud chapter book on porch", "start": (2026, 5, 29), "cat": "family", "who": "Everyone"},

    # Week 2 — Animal Week
    {"title": "Hogle Zoo ★", "start": (2026, 6, 1), "cat": "animal", "who": "Everyone", "notes": "★ Get Out Pass — full day in SLC"},
    {"title": "Loveland Living Planet Aquarium ★", "start": (2026, 6, 3), "cat": "animal", "who": "Everyone", "notes": "★ Get Out Pass — touch pools for Emma"},
    {"title": "Bean Life Science Museum", "start": (2026, 6, 5), "cat": "animal", "who": "Everyone", "notes": "BYU, free"},
    {"title": "Tracy Aviary (feed lorikeets)", "start": (2026, 6, 6), "cat": "animal", "who": "Everyone", "city": "Liberty Park SLC"},

    # Week 3 — Music Week
    {"title": "Lagoon ★ (with Marc's work day?)", "start": (2026, 6, 8), "cat": "festival", "who": "Everyone", "notes": "★ Get Out Pass — pair with Marc's Lagoog day"},
    {"title": "SCERA Shell kids concert night", "start": (2026, 6, 10), "cat": "music", "who": "Everyone", "city": "Orem"},
    {"title": "Family Spotify summer playlist build", "start": (2026, 6, 7), "cat": "music", "who": "Everyone", "notes": "Each kid picks 3 songs"},

    # Week 4 — Nature Week
    {"title": "Joseph campout (BEFORE YM camp)", "start": (2026, 6, 14), "end": (2026, 6, 15), "cat": "nature", "who": "Marc + Joseph", "notes": "Joseph leaves for YM Camp Wed Jun 17"},
    {"title": "Stewart Falls hike", "start": (2026, 6, 16), "cat": "nature", "who": "Everyone", "city": "Sundance", "notes": "Easy 4 mi to waterfall"},
    {"title": "Bridal Veil Falls walk", "start": (2026, 6, 18), "cat": "nature", "who": "Everyone", "city": "Provo Canyon", "notes": "Paved — even Emma can do it"},
    {"title": "Timpanogos Cave tour", "start": (2026, 6, 19), "cat": "nature", "who": "Everyone", "notes": "Book ahead — 1.5 mi up"},
    {"title": "Tibble Fork fishing + s'mores", "start": (2026, 6, 20), "cat": "nature", "who": "Everyone"},
    {"title": "Emma's backyard tent night", "start": (2026, 6, 18), "cat": "kids", "who": "Emma", "notes": "Her own adventure while Joseph's at YM camp"},

    # Week 5 — Yeti Week / Father's Day
    {"title": "Father's Day — Marc picks", "start": (2026, 6, 21), "cat": "family", "who": "Marc", "notes": "Hike with the boys + family dinner"},
    {"title": "Utah Mammoth practice facility visit (Sandy)", "start": (2026, 6, 23), "cat": "hockey", "who": "Heather", "notes": "New facility — open practices for fans"},
    {"title": "Snowbird Aerial Tram", "start": (2026, 6, 25), "cat": "adventure", "who": "Everyone", "notes": "Still snow up top — very yeti"},
    {"title": "FrostFang Yeti coloring afternoon", "start": (2026, 6, 22), "cat": "crafts", "who": "Everyone", "notes": "Use Marc's own coloring game"},
    {"title": "Yeti scavenger hunt in the yard", "start": (2026, 6, 24), "cat": "kids", "who": "Everyone", "notes": "Hide yeti PNG print-outs"},
    {"title": "Hawaiian shave ice afternoon", "start": (2026, 6, 26), "cat": "food", "who": "Everyone", "notes": "Family polar plunge"},
    {"title": "FatCats with kids (Becky at Marta pool party)", "start": (2026, 6, 27), "cat": "kids", "who": "Marc + kids", "notes": "★ Get Out Pass"},

    # Week 6 — Freedom Week
    {"title": "Bike parade in cul-de-sac", "start": (2026, 7, 3), "cat": "family", "who": "Everyone", "notes": "Streamers, red/white/blue"},
    {"title": "Red/white/blue sundae bar", "start": (2026, 7, 4), "cat": "food", "who": "Joseph", "notes": "Joseph builds the menu"},
    {"title": "80s patriotic craft (denim jacket pins)", "start": (2026, 7, 2), "cat": "crafts", "who": "Heather"},

    # Week 7 — Water Week
    {"title": "Pool tour with scorecards (4 pools)", "start": (2026, 7, 6), "end": (2026, 7, 11), "cat": "water", "who": "Everyone", "notes": "Orem, Provo, Lindon, Fletcher's — kids rate"},
    {"title": "Splash Summit Waterpark ★", "start": (2026, 7, 7), "cat": "water", "who": "Everyone", "notes": "★ Get Out Pass — full day"},
    {"title": "Boondocks Lindon", "start": (2026, 7, 10), "cat": "water", "who": "Everyone", "notes": "Water features + arcade + food"},
    {"title": "Cascade Splash Pad", "start": (2026, 7, 8), "cat": "water", "who": "Emma", "city": "Pleasant Grove", "notes": "Free, half-day"},
    {"title": "Provo River tubing (Vivian Park)", "start": (2026, 7, 11), "cat": "water", "who": "Everyone", "notes": "Kid-friendly stretch"},
    {"title": "Bear Lake day trip", "start": (2026, 7, 5), "cat": "adventure", "who": "Everyone", "notes": "Raspberry shakes for Joseph"},
    {"title": "Backyard slip-n-slide obstacle course", "start": (2026, 7, 9), "cat": "kids", "who": "Everyone"},

    # Week 8 — St George Trip
    {"title": "Zion National Park", "start": (2026, 7, 13), "cat": "nature", "who": "Everyone", "notes": "Emerald Pools easy, Narrows wading"},
    {"title": "Snow Canyon State Park", "start": (2026, 7, 14), "cat": "nature", "who": "Everyone", "notes": "Petroglyphs, lava tubes, sand dunes"},
    {"title": "Sand Hollow State Park", "start": (2026, 7, 15), "cat": "water", "who": "Everyone", "notes": "Red rock + reservoir + ATVs"},
    {"title": "Tuacahn show (BOOK NOW)", "start": (2026, 7, 16), "cat": "music", "who": "Everyone", "notes": "Outdoor red-rock Disney shows"},
    {"title": "Coral Pink Sand Dunes", "start": (2026, 7, 17), "cat": "adventure", "who": "Everyone", "notes": "Sand sledding"},
    {"title": "St George Children's Museum", "start": (2026, 7, 14), "cat": "kids", "who": "Emma", "notes": "Hot/rainy day backup"},
    {"title": "St George food tour: Irmita's, Croshaw's, Swig HQ", "start": (2026, 7, 18), "cat": "food", "who": "Joseph"},

    # Week 9 — Game Week
    {"title": "Salt Lake Bees game ★ (Fri Jul 24)", "start": (2026, 7, 24), "cat": "kids", "who": "Everyone", "notes": "★ Get Out Pass — ballpark food for Joseph"},
    {"title": "Quarters Arcade SLC (Stranger Things vibe)", "start": (2026, 7, 23), "cat": "hockey", "who": "Heather", "notes": "Vintage 80s arcade"},
    {"title": "Classic Skating Orem ★", "start": (2026, 7, 22), "cat": "hockey", "who": "Heather", "notes": "★ Get Out Pass — disco lights, roller rink"},
    {"title": "Trafalga / FatCats mini golf + arcade ★", "start": (2026, 7, 20), "cat": "kids", "who": "Everyone", "notes": "★ Get Out Pass"},
    {"title": "Backyard Family Olympics", "start": (2026, 7, 25), "cat": "kids", "who": "Everyone", "notes": "Sack race, water balloon toss, ladder ball"},
    {"title": "Board game tournament with bracket", "start": (2026, 7, 21), "cat": "kids", "who": "Everyone", "notes": "Prizes"},

    # Week 10 — Space Week
    {"title": "Clark Planetarium (SLC)", "start": (2026, 7, 27), "cat": "space", "who": "Everyone", "notes": "Free admission, paid IMAX"},
    {"title": "Hill Aerospace Museum (Ogden)", "start": (2026, 7, 29), "cat": "space", "who": "Everyone", "notes": "Free, real aircraft"},
    {"title": "Backyard telescope + SkyView app night", "start": (2026, 7, 31), "cat": "space", "who": "Everyone"},
    {"title": "Model rocket build + launch", "start": (2026, 7, 28), "cat": "space", "who": "Everyone", "notes": "Hobby Lobby kit + park"},
    {"title": "Glow-stick galaxy living room", "start": (2026, 8, 1), "cat": "kids", "who": "Emma", "notes": "Black lights + glow stuff"},

    # Week 11 — Movie Week
    {"title": "Megaplex midday matinee ★", "start": (2026, 8, 4), "cat": "movie", "who": "Everyone", "notes": "★ Get Out Pass — Geneva Pointe or Thanksgiving Point"},
    {"title": "Redwood Drive-In night", "start": (2026, 8, 7), "cat": "movie", "who": "Everyone", "city": "West Valley", "notes": "Snack haul for Joseph"},
    {"title": "Backyard projector movie night", "start": (2026, 8, 5), "cat": "movie", "who": "Everyone"},
    {"title": "SCERA outdoor summer movies", "start": (2026, 8, 6), "cat": "movie", "who": "Everyone", "city": "Orem"},
    {"title": "Family Oscars night", "start": (2026, 8, 8), "cat": "movie", "who": "Everyone", "notes": "Paper ballots, dress up"},
    {"title": "Heather's Stranger Things watch party", "start": (2026, 8, 2), "cat": "movie", "who": "Heather", "notes": "Era-appropriate snacks"},

    # Week 12 — Art Week
    {"title": "Color Me Mine Provo (pottery painting)", "start": (2026, 8, 11), "cat": "crafts", "who": "Heather"},
    {"title": "BYU Museum of Art", "start": (2026, 8, 10), "cat": "crafts", "who": "Everyone", "notes": "Free, 1–2 hrs"},
    {"title": "Springville Museum of Art", "start": (2026, 8, 12), "cat": "crafts", "who": "Everyone", "notes": "Free, kid tours"},
    {"title": "Plein air painting at Hobble Creek", "start": (2026, 8, 13), "cat": "crafts", "who": "Everyone", "notes": "Picnic + paint"},
    {"title": "Tie-dye day in the yard", "start": (2026, 8, 9), "cat": "crafts", "who": "Everyone", "notes": "Cheap Walmart kit"},
    {"title": "Sidewalk chalk driveway mural", "start": (2026, 8, 14), "cat": "crafts", "who": "Everyone"},
    {"title": "Heather's friendship bracelet kits", "start": (2026, 8, 12), "cat": "crafts", "who": "Heather", "notes": "Gifts for friends before school"},

    # Last Weekend
    {"title": "Yellowstone Bear World ★ (overnight)", "start": (2026, 8, 15), "end": (2026, 8, 16), "cat": "adventure", "who": "Everyone", "notes": "★ Get Out Pass — Idaho Falls + Yellowstone gate"},
    {"title": "Bear Lake overnighter", "start": (2026, 8, 15), "end": (2026, 8, 16), "cat": "adventure", "who": "Everyone", "notes": "Raspberry shakes, blue water"},
    {"title": "Park City Alpine Slide + Coaster", "start": (2026, 8, 16), "cat": "adventure", "who": "Everyone"},
    {"title": "Hot air balloon ride (Park City or Heber)", "start": (2026, 8, 15), "cat": "adventure", "who": "Everyone", "notes": "Splurge memory"},
    {"title": "Antelope Island bison + Spiral Jetty", "start": (2026, 8, 16), "cat": "adventure", "who": "Everyone", "notes": "One big weird amazing day"},
    {"title": "Surprise destination day", "start": (2026, 8, 15), "cat": "adventure", "who": "Everyone", "notes": "Pack the van — don't tell the kids"},
    {"title": "Payson Lakes campout", "start": (2026, 8, 15), "end": (2026, 8, 16), "cat": "nature", "who": "Everyone"},
]


def _exists(title, start_date):
    return Event.query.filter_by(title=title, start_date=start_date).first() is not None


def seed_suggestions():
    """Idempotent — inserts each row only if not already in DB."""
    added = 0

    # Week themes — planned, displayed as multi-day bars
    for t in THEMES:
        start = date(*t["start"]); end = date(*t["end"])
        title = f"{t['wk']} {t['title']}"
        if _exists(title, start):
            continue
        db.session.add(Event(
            title=title, start_date=start, end_date=end,
            category="theme", is_suggestion=False, is_planned=True,
            notes="Becky's themed week",
        ))
        added += 1

    # Festivals — added as PLANNED (they're locked dates)
    for f in FESTIVALS:
        start = date(*f["start"])
        end = date(*f["end"]) if "end" in f else None
        if _exists(f["title"], start):
            continue
        db.session.add(Event(
            title=f["title"], start_date=start, end_date=end,
            location=f.get("city"), notes=f.get("notes"),
            category=f.get("cat", "festival"),
            is_suggestion=False, is_planned=True,
        ))
        added += 1

    # Activity ideas — SUGGESTIONS (adopt with one tap)
    for i in IDEAS:
        start = date(*i["start"])
        end = date(*i["end"]) if "end" in i else None
        if _exists(i["title"], start):
            continue
        db.session.add(Event(
            title=i["title"], start_date=start, end_date=end,
            location=i.get("city"), notes=i.get("notes"),
            category=i.get("cat", "family"), who=i.get("who"),
            is_suggestion=True, is_planned=False,
        ))
        added += 1

    if added:
        db.session.commit()
    return added
