from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, session, current_app, flash

bp = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("authed"):
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        pin = (request.form.get("pin") or "").strip()
        if pin == current_app.config["FAMILY_PIN"]:
            session["authed"] = True
            session.permanent = True
            nxt = request.args.get("next") or url_for("calendar.dashboard_view")
            return redirect(nxt)
        flash("Wrong PIN. Try again, love.", "error")
    return render_template("auth/login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))
