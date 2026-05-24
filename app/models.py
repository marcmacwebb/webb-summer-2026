from datetime import datetime, date
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


CATEGORIES = [
    ("theme", "Week Theme"),
    ("festival", "Festival"),
    ("rodeo", "Rodeo"),
    ("fireworks", "Fireworks"),
    ("adventure", "Big Adventure"),
    ("food", "Food"),
    ("water", "Water"),
    ("nature", "Nature"),
    ("crafts", "Crafts / Art"),
    ("hockey", "Hockey / Skating"),
    ("space", "Space"),
    ("movie", "Movie"),
    ("music", "Music"),
    ("animal", "Animals"),
    ("family", "Family"),
    ("birthday", "Birthday"),
    ("travel", "Travel"),
    ("church", "Church"),
    ("work", "Work"),
    ("date", "Date Night"),
    ("kids", "Kids"),
    ("other", "Other"),
]

CATEGORY_LABELS = dict(CATEGORIES)


class Event(db.Model):
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.Date, nullable=False, index=True)
    end_date = db.Column(db.Date, nullable=True)
    start_time = db.Column(db.String(20), nullable=True)
    location = db.Column(db.String(200), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(40), nullable=False, default="family")
    who = db.Column(db.String(200), nullable=True)
    url = db.Column(db.String(400), nullable=True)
    is_suggestion = db.Column(db.Boolean, nullable=False, default=False, index=True)
    is_planned = db.Column(db.Boolean, nullable=False, default=True, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "start_time": self.start_time,
            "location": self.location,
            "notes": self.notes,
            "category": self.category,
            "category_label": CATEGORY_LABELS.get(self.category, self.category.title()),
            "who": self.who,
            "url": self.url,
            "is_suggestion": self.is_suggestion,
            "is_planned": self.is_planned,
        }

    @property
    def date_range_label(self):
        if self.end_date and self.end_date != self.start_date:
            same_month = self.start_date.month == self.end_date.month
            if same_month:
                return f"{self.start_date.strftime('%b %-d')}–{self.end_date.strftime('%-d')}"
            return f"{self.start_date.strftime('%b %-d')} – {self.end_date.strftime('%b %-d')}"
        return self.start_date.strftime("%b %-d")
