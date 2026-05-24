from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from ..models import db, Event, CATEGORIES
from .auth import login_required

bp = Blueprint("events", __name__)


def _parse_date(s):
    if not s:
        return None
    return datetime.strptime(s, "%Y-%m-%d").date()


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new_event():
    if request.method == "POST":
        ev = Event(
            title=request.form.get("title", "").strip() or "Untitled",
            start_date=_parse_date(request.form.get("start_date")) or date.today(),
            end_date=_parse_date(request.form.get("end_date")),
            start_time=request.form.get("start_time") or None,
            location=request.form.get("location") or None,
            notes=request.form.get("notes") or None,
            category=request.form.get("category") or "family",
            who=request.form.get("who") or None,
            url=request.form.get("url") or None,
            is_suggestion=False,
            is_planned=True,
        )
        db.session.add(ev)
        db.session.commit()
        flash(f"Added: {ev.title}", "ok")
        return redirect(url_for("calendar.agenda_view"))

    prefill_date = request.args.get("d")
    return render_template("events/form.html",
                           event=None,
                           categories=CATEGORIES,
                           prefill_date=prefill_date)


@bp.route("/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
def edit_event(event_id):
    ev = db.session.get(Event, event_id)
    if not ev:
        abort(404)

    if request.method == "POST":
        ev.title = request.form.get("title", "").strip() or "Untitled"
        ev.start_date = _parse_date(request.form.get("start_date")) or ev.start_date
        ev.end_date = _parse_date(request.form.get("end_date"))
        ev.start_time = request.form.get("start_time") or None
        ev.location = request.form.get("location") or None
        ev.notes = request.form.get("notes") or None
        ev.category = request.form.get("category") or ev.category
        ev.who = request.form.get("who") or None
        ev.url = request.form.get("url") or None
        db.session.commit()
        flash(f"Updated: {ev.title}", "ok")
        return redirect(url_for("calendar.agenda_view"))

    return render_template("events/form.html",
                           event=ev,
                           categories=CATEGORIES,
                           prefill_date=None)


@bp.route("/<int:event_id>/delete", methods=["POST"])
@login_required
def delete_event(event_id):
    ev = db.session.get(Event, event_id)
    if not ev:
        abort(404)
    title = ev.title
    db.session.delete(ev)
    db.session.commit()
    flash(f"Deleted: {title}", "ok")
    return redirect(url_for("calendar.agenda_view"))


@bp.route("/<int:event_id>/adopt", methods=["POST"])
@login_required
def adopt_suggestion(event_id):
    ev = db.session.get(Event, event_id)
    if not ev:
        abort(404)
    ev.is_suggestion = False
    ev.is_planned = True
    db.session.commit()
    flash(f"Added to plans: {ev.title}", "ok")
    return redirect(request.referrer or url_for("calendar.agenda_view"))


@bp.route("/<int:event_id>/unadopt", methods=["POST"])
@login_required
def unadopt(event_id):
    ev = db.session.get(Event, event_id)
    if not ev:
        abort(404)
    ev.is_suggestion = True
    ev.is_planned = False
    db.session.commit()
    flash(f"Moved back to suggestions: {ev.title}", "ok")
    return redirect(request.referrer or url_for("calendar.agenda_view"))
