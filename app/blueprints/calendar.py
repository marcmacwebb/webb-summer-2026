"""Calendar view, ported from MCOT (jddjensen/Marketing-Calendar-of-Things) per REPLICATE.md.

Follows the Golden Rule: only colors (in style.css) and event data change vs the template.
This Python module is the Flask analog of:
  - src/main.ts         (render orchestration)
  - src/calendar.ts     (renderMonth: dots + bar overlays + duration chips + per-week overflow)
  - src/countdown.ts    (urgencyOf + formatCountdown + buildCountdowns)
  - src/data.ts         (bucketFor)
  - src/calendar-data.ts (HOLIDAYS dataset, helpers: dated/range/yearly/yearlyRange/yearlyMonthSpan)

The seven bucket slots stay fixed:
  mission, community, action, federal, holy, utah, cultural
"""
import calendar as cal
from collections import defaultdict
from datetime import date, timedelta
from flask import Blueprint, render_template, request
from ..models import Event, CATEGORIES, CATEGORY_LABELS
from .auth import login_required

bp = Blueprint("calendar", __name__)

SUMMER_START = date(2026, 5, 24)
SUMMER_END = date(2026, 8, 16)

# ─── MCOT-replicated constants ──────────────────────────────────────
GRID_DAYS = 42
MAX_VISIBLE_TRACKS = 2          # src/calendar.ts
LONG_SPAN_MIN_DAYS = 14         # src/calendar.ts
MAX_DURATION_CHIPS = 3          # src/calendar.ts
COUNTDOWN_WINDOW_DAYS = 60      # src/main.ts
COUNTDOWN_LIMIT = 3             # src/main.ts


# ════════════════════════════════════════════════════════════════════
# src/data.ts → bucketFor()
# Maps event category strings to one of the 7 fixed bucket slots.
# ════════════════════════════════════════════════════════════════════
def bucket_for(category):
    """src/data.ts bucketFor() — extended for Webb's event categories.

    The 7 buckets stay fixed (REPLICATE.md Step 5). Webb's category strings map
    into them so the same CSS color tokens drive everything.
    """
    # MCOT original mappings (kept for the HOLIDAYS dataset + parity):
    if category in ("Conservation", "Sustainability", "Habitat", "Species Day"):
        return "mission"
    if category in ("Education", "Heritage"):
        return "community"
    if category in ("Awareness", "Giving"):
        return "action"
    if category == "Federal Holiday":
        return "federal"
    if category == "Holy Day":
        return "holy"
    if category == "Utah Holiday":
        return "utah"
    if category == "Cultural":
        return "cultural"

    # Webb event categories → 7-bucket mapping:
    webb = {
        "theme":     "community",   # themed family weeks (rose tint)
        "festival":  "utah",        # Utah County festivals (gold)
        "rodeo":     "utah",        # Utah rodeos (gold)
        "fireworks": "federal",     # 4th of July, etc. (red)
        "adventure": "mission",     # big family experiences (coral)
        "food":      "action",      # to-do / outing (water blue)
        "water":     "mission",     # big water outings (coral, mission-grade)
        "nature":    "mission",     # big outdoor outings (coral)
        "crafts":    "community",   # social/family (rose)
        "hockey":    "action",      # sport / to-do (water blue)
        "space":     "cultural",    # space / awareness (sage)
        "movie":     "cultural",    # cultural (sage)
        "music":     "cultural",    # cultural (sage)
        "animal":    "cultural",    # cultural (sage)
        "family":    "community",   # social (rose)
        "birthday":  "community",   # social (rose)
        "travel":    "mission",     # mission-grade trip (coral)
        "church":    "holy",        # religious (lavender)
        "work":      "action",      # action items (water blue)
        "date":      "community",   # social (rose)
        "kids":      "community",   # social (rose)
        "other":     "community",   # fallback (rose)
    }
    return webb.get(category, "community")


def kind_for(category):
    """src/main.ts splits the bottom panel into Events vs Holidays.
    For Webb: bucket-based — holiday-bucket categories get the diamond / festive treatment.
    """
    return "holiday" if bucket_for(category) in ("federal", "holy", "utah", "cultural") else "event"


# ════════════════════════════════════════════════════════════════════
# src/countdown.ts → urgencyOf, formatCountdown, daysBetween
# Sentence-case wording matches the template exactly.
# ════════════════════════════════════════════════════════════════════
def urgency_of(days):
    if days <= 0:
        return "today"
    if days == 1:
        return "tomorrow"
    if days <= 7:
        return "thisWeek"
    if days <= 21:
        return "soon"
    return "later"


def format_countdown(days):
    if days < 0:
        return "Past"
    if days == 0:
        return "Today"
    if days == 1:
        return "Tomorrow"
    if days < 7:
        return f"in {days} days"
    if days == 7:
        return "in 1 week"
    if days < 14:
        return f"in {days} days"
    if days < 21:
        return "in 2 weeks"
    if days < 28:
        return "in 3 weeks"
    if days < 60:
        return f"in {round(days / 7)} weeks"
    return f"in {round(days / 30)} months"


# ════════════════════════════════════════════════════════════════════
# src/calendar-data.ts → HOLIDAYS dataset + helpers
# Universal US federal + Utah + holy + cultural dates, 2026–2030.
# REPLICATE.md Step 7: KEEP this dataset; only EVENTS gets replaced.
# ════════════════════════════════════════════════════════════════════
class HolidayEvent:
    """Quacks like Event for rendering. Read-only — no id, no edit URL."""
    def __init__(self, start_date, title, category, end_date=None):
        self.id = None
        self.start_date = start_date
        self.end_date = end_date
        self.title = title
        self.category = category
        self.is_planned = True
        self.is_suggestion = False
        self.start_time = None
        self.location = None
        self.notes = None
        self.who = None
        self.url = None

    def to_dict(self):
        return {
            "id": None,
            "title": self.title,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "category": self.category,
            "category_label": self.category,
        }


def _build_holidays():
    items = []

    def yearly(month, day, title, category, y1=2026, y2=2030):
        for y in range(y1, y2 + 1):
            items.append(HolidayEvent(date(y, month, day), title, category))

    def yearly_range(m1, d1, m2, d2, title, category, y1=2026, y2=2030):
        for y in range(y1, y2 + 1):
            items.append(HolidayEvent(date(y, m1, d1), title, category, end_date=date(y, m2, d2)))

    def dated(date_str, title, category):
        y, m, d = map(int, date_str.split("-"))
        items.append(HolidayEvent(date(y, m, d), title, category))

    # Single-day, fixed each year
    yearly(1, 1, "New Year's Day", "Federal Holiday")
    yearly(6, 19, "Juneteenth", "Federal Holiday")
    yearly(7, 4, "Independence Day", "Federal Holiday")
    yearly(7, 24, "Pioneer Day", "Utah Holiday")
    yearly(10, 31, "Halloween", "Cultural")
    yearly(11, 11, "Veterans Day", "Federal Holiday")
    yearly(12, 25, "Christmas Day", "Federal Holiday")

    # Multi-day cultural
    yearly_range(11, 1, 11, 2, "Día de los Muertos", "Cultural")

    # MLK Day (3rd Mon of Jan)
    for s in ["2026-01-19", "2027-01-18", "2028-01-17", "2029-01-15", "2030-01-21"]:
        dated(s, "Martin Luther King Jr. Day", "Federal Holiday")
    # Presidents' Day (3rd Mon of Feb)
    for s in ["2026-02-16", "2027-02-15", "2028-02-21", "2029-02-19", "2030-02-18"]:
        dated(s, "Presidents' Day", "Federal Holiday")
    # Good Friday
    for s in ["2026-04-03", "2027-03-26", "2028-04-14", "2029-03-30", "2030-04-19"]:
        dated(s, "Good Friday", "Holy Day")
    # Easter Sunday
    for s in ["2026-04-05", "2027-03-28", "2028-04-16", "2029-04-01", "2030-04-21"]:
        dated(s, "Easter Sunday", "Holy Day")
    # Memorial Day (last Mon of May)
    for s in ["2026-05-25", "2027-05-31", "2028-05-29", "2029-05-28", "2030-05-27"]:
        dated(s, "Memorial Day", "Federal Holiday")
    # Labor Day (1st Mon of Sep)
    for s in ["2026-09-07", "2027-09-06", "2028-09-04", "2029-09-03", "2030-09-02"]:
        dated(s, "Labor Day", "Federal Holiday")
    # Thanksgiving (4th Thu of Nov)
    for s in ["2026-11-26", "2027-11-25", "2028-11-23", "2029-11-22", "2030-11-28"]:
        dated(s, "Thanksgiving Day", "Federal Holiday")

    # Lunar New Year window
    yearly_range_explicit = [
        ("2026-02-17", "2026-03-03"),
        ("2027-02-06", "2027-02-20"),
        ("2028-01-26", "2028-02-09"),
        ("2029-02-13", "2029-02-27"),
        ("2030-02-03", "2030-02-17"),
    ]
    for s, e in yearly_range_explicit:
        ys, ms, ds = map(int, s.split("-"))
        ye, me, de = map(int, e.split("-"))
        items.append(HolidayEvent(date(ys, ms, ds), "Lunar New Year window", "Holy Day", end_date=date(ye, me, de)))

    return items


HOLIDAYS = _build_holidays()


# ════════════════════════════════════════════════════════════════════
# Data plumbing — DB query + holiday merge
# ════════════════════════════════════════════════════════════════════
def _db_events_in_range(start, end, include_suggestions=True):
    q = Event.query.filter(
        Event.start_date <= end,
        ((Event.end_date == None) & (Event.start_date >= start))  # noqa: E711
        | ((Event.end_date != None) & (Event.end_date >= start)),  # noqa: E711
    )
    if not include_suggestions:
        q = q.filter(Event.is_suggestion == False)  # noqa: E712
    return q.order_by(Event.start_date.asc()).all()


def _holidays_in_range(start, end):
    items = []
    for h in HOLIDAYS:
        h_end = h.end_date or h.start_date
        if h_end < start or h.start_date > end:
            continue
        items.append(h)
    return items


# ════════════════════════════════════════════════════════════════════
# src/calendar.ts → renderMonth
# ════════════════════════════════════════════════════════════════════
def _inclusive_days(start_d, end_d):
    return (end_d - start_d).days + 1


def _build_month(year, month, events):
    """Python port of src/calendar.ts renderMonth.

    Output is consumed by dashboard.html (which mirrors main.ts DOM):
      - cells: 42 day cells
      - long_chips + long_overflow: spans ≥ LONG_SPAN_MIN_DAYS shown as legend chips above grid
      - overlays: compact spans (< 14 days) as bar segments
      - week_overflow: per-week "+N" when bars exceed MAX_VISIBLE_TRACKS
    """
    today = date.today()

    # 42-cell Sun-first grid
    first_of_month = date(year, month, 1)
    sun_first_dow = (first_of_month.weekday() + 1) % 7
    grid_start = first_of_month - timedelta(days=sun_first_dow)
    last_day = cal.monthrange(year, month)[1]
    last_of_month = date(year, month, last_day)

    cells = []
    for i in range(GRID_DAYS):
        d = grid_start + timedelta(days=i)
        cells.append({
            "date": d,
            "in_month": d.month == month,
            "today": d == today,
            "dow": i % 7,
            "week": i // 7,
            "dots": [],
        })
    cell_isos = [c["date"].isoformat() for c in cells]
    cell_by_iso = {c["date"].isoformat(): c for c in cells}

    # Single-day items → dots (deduped per kind+bucket per day, matching MCOT)
    for ev in events:
        ev_end = ev.end_date or ev.start_date
        if ev_end != ev.start_date:
            continue
        cell = cell_by_iso.get(ev.start_date.isoformat())
        if cell is None:
            continue
        bucket = bucket_for(ev.category)
        kind = kind_for(ev.category)
        key = f"{kind}:{bucket}"
        seen = {f"{d['kind']}:{d['bucket']}" for d in cell["dots"]}
        if key in seen:
            continue
        cell["dots"].append({"bucket": bucket, "kind": kind})

    # Multi-day spans clipped to month bounds
    visible_spans = []
    for ev in events:
        ev_end = ev.end_date or ev.start_date
        if ev_end == ev.start_date:
            continue
        if ev_end < first_of_month or ev.start_date > last_of_month:
            continue
        v_start = max(ev.start_date, first_of_month)
        v_end = min(ev_end, last_of_month)
        visible_spans.append({
            "ev": ev,
            "start": ev.start_date,
            "end": ev_end,
            "visible_start": v_start,
            "visible_end": v_end,
            "total_days": _inclusive_days(ev.start_date, ev_end),
            "bucket": bucket_for(ev.category),
            "kind": kind_for(ev.category),
            "title": ev.title,
        })
    # MCOT sort: visible_start asc, then visible_end desc
    visible_spans.sort(key=lambda s: (s["visible_start"], -s["visible_end"].toordinal()))

    long_spans = [s for s in visible_spans if s["total_days"] >= LONG_SPAN_MIN_DAYS]
    compact_spans = [s for s in visible_spans if s["total_days"] < LONG_SPAN_MIN_DAYS]

    long_chips = [
        {"title": s["title"], "bucket": s["bucket"], "kind": s["kind"], "ev": s["ev"]}
        for s in long_spans[:MAX_DURATION_CHIPS]
    ]
    long_overflow = max(0, len(long_spans) - MAX_DURATION_CHIPS)

    # Greedy track assignment
    def overlaps(a, b):
        return not (a["visible_end"] < b["visible_start"] or b["visible_end"] < a["visible_start"])

    track_of = {}
    for s in compact_spans:
        track = 0
        while any(
            track_of.get(id(other)) == track and overlaps(s, other)
            for other in compact_spans if other is not s
        ):
            track += 1
        track_of[id(s)] = track

    # Per-week overflow (compact spans whose track ≥ MAX_VISIBLE_TRACKS)
    week_overflow = defaultdict(int)
    for s in compact_spans:
        if track_of[id(s)] < MAX_VISIBLE_TRACKS:
            continue
        for w in range(6):
            w_start = max(cells[w * 7]["date"], first_of_month)
            w_end = min(cells[w * 7 + 6]["date"], last_of_month)
            if s["visible_end"] < w_start or s["visible_start"] > w_end:
                continue
            week_overflow[w] += 1

    # Visible compact spans → segments
    overlays = []
    for s in compact_spans:
        track = track_of[id(s)]
        if track >= MAX_VISIBLE_TRACKS:
            continue
        label_cell = -1
        for i, iso in enumerate(cell_isos):
            if s["visible_start"].isoformat() <= iso <= s["visible_end"].isoformat():
                label_cell = i
                break
        for w in range(6):
            seg_start = -1
            seg_end = -1
            for col in range(7):
                i = w * 7 + col
                iso = cell_isos[i]
                if s["visible_start"].isoformat() <= iso <= s["visible_end"].isoformat():
                    if seg_start == -1:
                        seg_start = i
                    seg_end = i
            if seg_start == -1:
                continue
            overlays.append({
                "title": s["title"],
                "bucket": s["bucket"],
                "kind": s["kind"],
                "ev": s["ev"],
                "col_start": (seg_start % 7) + 1,
                "col_end_excl": (seg_end % 7) + 2,
                "week": w,
                "track": track,
                "is_start": cells[seg_start]["date"] == s["start"],
                "is_end": cells[seg_end]["date"] == s["end"],
                "show_title": seg_start == label_cell,
            })

    return {
        "year": year,
        "month": month,
        "name": f"{cal.month_name[month]} {year}",
        "cells": cells,
        "long_chips": long_chips,
        "long_overflow": long_overflow,
        "overlays": overlays,
        "week_overflow": dict(week_overflow),
        "max_visible_tracks": MAX_VISIBLE_TRACKS,
    }


# ════════════════════════════════════════════════════════════════════
# Route — dashboard view (src/main.ts render orchestration)
# ════════════════════════════════════════════════════════════════════
@bp.route("/")
@login_required
def dashboard_view():
    today = date.today()
    if today < SUMMER_START:
        anchor = SUMMER_START
    elif today > SUMMER_END:
        anchor = SUMMER_END
    else:
        anchor = today

    show_suggestions = request.args.get("suggestions", "1") == "1"

    # Two-month window
    m1_y, m1_m = anchor.year, anchor.month
    m2_m = (m1_m % 12) + 1
    m2_y = m1_y + 1 if m1_m == 12 else m1_y

    win_start = date(m1_y, m1_m, 1) - timedelta(days=7)
    last_day_m2 = cal.monthrange(m2_y, m2_m)[1]
    win_end = date(m2_y, m2_m, last_day_m2) + timedelta(days=7)

    # Merge Webb events (from DB) + MCOT holidays (constant) for grid rendering
    db_events = _db_events_in_range(win_start, win_end, include_suggestions=show_suggestions)
    holidays_window = _holidays_in_range(win_start, win_end)
    grid_events = db_events + holidays_window

    # Full-summer pool for ribbons + panels
    db_all = _db_events_in_range(SUMMER_START, SUMMER_END, include_suggestions=show_suggestions)
    holidays_all = _holidays_in_range(SUMMER_START, SUMMER_END)
    all_events = db_all + holidays_all

    month1 = _build_month(m1_y, m1_m, grid_events)
    month2 = _build_month(m2_y, m2_m, grid_events)

    # Active Now — multi-day spans covering today
    active_now = []
    for ev in all_events:
        ev_end = ev.end_date or ev.start_date
        if ev_end > ev.start_date and ev.start_date <= today <= ev_end:
            day_n = (today - ev.start_date).days + 1
            total = (ev_end - ev.start_date).days + 1
            active_now.append({
                "ev": ev,
                "day_n": day_n,
                "total": total,
                "bucket": bucket_for(ev.category),
                "kind": kind_for(ev.category),
            })
    active_now.sort(key=lambda a: (a["ev"].category != "theme", a["ev"].start_date))

    # Coming Up — next single-day items in COUNTDOWN_WINDOW_DAYS, hero + 3 chips
    upcoming = []
    for ev in all_events:
        if not getattr(ev, "is_planned", True):
            continue
        ev_end = ev.end_date or ev.start_date
        if ev_end != ev.start_date:
            continue  # multi-day shown via active-now / bars
        if ev.start_date < today:
            continue
        days = (ev.start_date - today).days
        if days > COUNTDOWN_WINDOW_DAYS:
            continue
        upcoming.append({
            "ev": ev,
            "days": days,
            "bucket": bucket_for(ev.category),
            "kind": kind_for(ev.category),
            "rel": format_countdown(days),
            "urgency": urgency_of(days),
        })
    upcoming.sort(key=lambda u: u["ev"].start_date)
    hero = upcoming[0] if upcoming else None
    upnext_cards = upcoming[1:1 + COUNTDOWN_LIMIT]

    # Bottom panels — Events (event-kind, single-day) + Holidays (holiday-kind, single-day)
    today_iso = today.isoformat()

    def upcoming_for(kind_filter, limit):
        items = []
        for ev in all_events:
            if not getattr(ev, "is_planned", True):
                continue
            if kind_for(ev.category) != kind_filter:
                continue
            ev_end = ev.end_date or ev.start_date
            # MCOT: only single-day items in the bottom panels.
            # Webb's data is multi-day-heavy, so we relax to include multi-day items
            # whose start date is in the future (not currently active).
            if ev_end != ev.start_date and ev.start_date <= today <= ev_end:
                continue  # active-now ribbon handles these
            if ev_end.isoformat() < today_iso:
                continue
            days = (ev.start_date - today).days
            items.append({
                "ev": ev,
                "bucket": bucket_for(ev.category),
                "kind": kind_filter,
                "rel": format_countdown(days) if days >= 0 else "Active now",
                "urgency": urgency_of(days),
            })
            if len(items) >= limit:
                break
        return items

    events_panel_items = upcoming_for("event", 12)
    holidays_panel_items = upcoming_for("holiday", 6)

    days_until_summer = (SUMMER_START - today).days if today < SUMMER_START else 0
    days_of_summer_left = (SUMMER_END - today).days if SUMMER_START <= today <= SUMMER_END else 0

    return render_template(
        "calendar/dashboard.html",
        today=today,
        month1=month1,
        month2=month2,
        active_now=active_now,
        hero=hero,
        upnext_cards=upnext_cards,
        events_panel_items=events_panel_items,
        holidays_panel_items=holidays_panel_items,
        show_suggestions=show_suggestions,
        days_until_summer=days_until_summer,
        days_of_summer_left=days_of_summer_left,
        category_labels=CATEGORY_LABELS,
    )


# ════════════════════════════════════════════════════════════════════
# Agenda view (Webb-specific, unchanged)
# ════════════════════════════════════════════════════════════════════
@bp.route("/agenda")
@login_required
def agenda_view():
    show_suggestions = request.args.get("suggestions", "1") == "1"
    cat = request.args.get("cat")
    who = request.args.get("who")

    events = _db_events_in_range(SUMMER_START, SUMMER_END, include_suggestions=show_suggestions)
    if cat:
        events = [e for e in events if e.category == cat]
    if who:
        events = [e for e in events if e.who and who.lower() in e.who.lower()]

    by_month = defaultdict(list)
    for ev in events:
        key = (ev.start_date.year, ev.start_date.month)
        by_month[key].append(ev)

    sorted_months = sorted(by_month.keys())
    grouped = [
        {"label": f"{cal.month_name[m]} {y}", "events": by_month[(y, m)]}
        for (y, m) in sorted_months
    ]

    kid_filters = ["Joseph", "Heather", "Emma", "Marc", "Becky", "Everyone"]

    return render_template(
        "calendar/agenda.html",
        grouped=grouped,
        show_suggestions=show_suggestions,
        active_cat=cat,
        active_who=who,
        categories=CATEGORIES,
        kid_filters=kid_filters,
    )
