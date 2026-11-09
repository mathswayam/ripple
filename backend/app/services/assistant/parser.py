"""Understand a student's description of their event.

`PlanDraft` is the only thing the assistant may produce: plan facts. It has no
fields for approvals, evidence, or policy, so neither the local parser nor an LLM
can grant anything. The local parser is deterministic and needs no network.
"""

import re
from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas import Activity

MONTHS = {
    m: i + 1
    for i, names in enumerate(
        [
            ("jan", "january"),
            ("feb", "february"),
            ("mar", "march"),
            ("apr", "april"),
            ("may",),
            ("jun", "june"),
            ("jul", "july"),
            ("aug", "august"),
            ("sep", "sept", "september"),
            ("oct", "october"),
            ("nov", "november"),
            ("dec", "december"),
        ]
    )
    for m in names
}


class PlanDraft(BaseModel):
    """What the student told us. Every field is optional; unknown stays null."""

    model_config = ConfigDict(extra="ignore")
    event_name: str | None = Field(None, max_length=120, description="Short event name")
    event_date: date | None = Field(None, description="ISO date of the event")
    location: Literal["on_campus", "off_campus"] | None = None
    venue: Literal["union_complex", "outdoor_space", "residence_hall", "campus_building"] | None = (
        Field(None, description="Only if the student said where on campus")
    )
    scale: Literal["small", "large"] | None = Field(
        None, description="Only if the student called it small/smaller or large/larger"
    )
    attendee_count: int | None = Field(None, ge=1, le=100000)
    outside_guests: bool | None = Field(
        None, description="True if open to the public, families, kids, or non-students"
    )
    funding_source: Literal["university", "org_account"] | None = Field(
        None, description="university = SGA or department funds; org_account = dues/fundraising"
    )
    activities: list[Activity] = Field(default_factory=list)
    removed_activities: list[Activity] = Field(
        default_factory=list, description="Activities the student said they no longer want"
    )
    vendor_name: str | None = Field(None, max_length=160)


# Whole-word patterns, so "committee" isn't a tee and "content" isn't a tent.
KEYWORDS: dict[str, str] = {
    "food": r"\b(food|pizza|cater(ing|er|ed)?|snacks?|breakfast|lunch|dinner|bbq|cookies?|"
    r"drinks|tacos?|meals?)\b",
    "giveaway_apparel": r"\b(t-?shirts?|shirts?|tees|hoodies?|merch|apparel)\b",
    "gift_cards": r"\bgift[- ]?cards?\b",
    "inflatable": r"\b(bounce house|bouncy|inflatables?|moonwalk|obstacle course)\b",
    "tent_or_stage": r"\b(tents?|stage|canopy|canopies)\b",
    "performer": r"\b(dj|band|speakers?|performers?|comedian|magician|photographer)\b",
    "printing": r"\b(flyers?|posters?|banners?|printed|printing)\b",
}
VENUES = [
    ("union_complex", r"\b(student union|union|thad cochran|the hub|trent lott)\b"),
    ("residence_hall", r"\b(residence hall|res hall|dorms?|rha center)\b"),
    ("outdoor_space", r"\b(lawn|outdoors?|outside|field|park|plaza|quad)\b"),
    ("campus_building", r"\b(classroom|auditorium|library|lecture hall)\b"),
]


# Words that end a leading event name ("Mugs and Movies inside the RHA center…").
NAME_STOP = re.compile(
    r"\b(on|in|at|inside|outside|near|for|with|this|next|tomorrow|tonight|today|from|during|"
    r"after|before|around|about|is|are|will|was|by)\b|\d",
    re.I,
)
NOT_A_NAME = re.compile(
    r"^(we|i|our|us|it|its|there|this|that|the|a|an|my|your|you|they|he|she|planning|hosting|"
    r"having|doing|can|could|should|would|how|what|when|where|actually|also|yes|no|ok|okay|"
    r"hi|hello|hey|so|and|but|please|need|want|let|not|add|remove|drop|skip|cancel|change|"
    r"make|move|switch|update|use|maybe|just|only|now|instead|still)\b",
    re.I,
)
# "no bounce house", "without gift cards", "not doing the DJ" — but not "not sure about the DJ".
NEGATION = re.compile(
    r"\b(no|not|without|skip(?:ping)?|drop(?:ping)?|remove|cancel(?:l?ing)?|instead of)\b"
    r"(?:\s+\S+){0,3}\s*$"
)
UNSURE = re.compile(r"\bnot\s+(sure|certain|decided|yet)\b")


def _name(text: str) -> str | None:
    """A short leading event name, or None when the description doesn't start with one."""
    first = re.split(r"[.,;:!?\n(]|\s[—–-]\s", text.strip(), maxsplit=1)[0]
    stop = NAME_STOP.search(first)
    phrase = (first[: stop.start()] if stop else first).strip(" '\"“”‘’")
    words = phrase.split()
    if (
        not 1 <= len(words) <= 6
        or NOT_A_NAME.match(phrase)
        or not re.search(r"[A-Za-z]{3}", phrase)
    ):
        return None
    # A lone activity word ("Pizza", "Catered") describes the event rather than naming it.
    if len(words) == 1 and any(re.search(p, phrase.lower()) for p in KEYWORDS.values()):
        return None
    return phrase[0].upper() + phrase[1:]


def _activities(t: str) -> tuple[list[str], list[str]]:
    """Activities mentioned, split into wanted and no-longer-wanted by the words just before."""
    last: dict[str, bool] = {}
    for activity, pattern in KEYWORDS.items():
        for m in re.finditer(pattern, t):
            clause = re.split(
                r"[.,;!?]|\b(?:and|but|plus|also)\b", t[max(0, m.start() - 48) : m.start()]
            )[-1]
            if UNSURE.search(clause):
                continue
            last[activity] = not NEGATION.search(clause)
    wanted = [a for a in KEYWORDS if last.get(a) is True]
    removed = [a for a in KEYWORDS if last.get(a) is False]
    return wanted, removed


def _date(text: str, today: date) -> date | None:
    t = text.lower()
    m = re.search(r"\bin (\d{1,3}) (day|week)s?\b", t)
    if m:
        n = int(m[1]) * (7 if m[2] == "week" else 1)
        return today + timedelta(days=n)
    m = re.search(
        r"\b("
        + "|".join(sorted(MONTHS, key=len, reverse=True))
        + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?"
        r"(?:,?\s+(\d{4}))?\b",
        t,
    )
    parts = (MONTHS[m[1]], int(m[2]), m[3]) if m else None
    if not parts:
        m = re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", t)
        parts = (int(m[1]), int(m[2]), m[3]) if m else None
    if not parts:
        return None
    month, day, year = parts
    year = int(year) + (2000 if year and len(year) == 2 else 0) if year else today.year
    try:
        found = date(year, month, day)
    except ValueError:
        return None
    if not parts[2] and found < today:
        found = found.replace(year=found.year + 1)
    return found


def local_parse(text: str, today: date) -> PlanDraft:
    t = " " + text.lower() + " "
    draft = PlanDraft(event_date=_date(text, today))
    m = re.search(
        r"(\d{2,5})\s*(?:\+\s*)?(?:people|students|attendees|guests|residents|members|folks)", t
    )
    if m:
        draft.attendee_count = int(m[1])
    draft.venue = next((v for v, pattern in VENUES if re.search(pattern, t)), None)
    if re.search(r"off[- ]campus|downtown|restaurant|hotel|bowling", t):
        draft.location = "off_campus"
        draft.venue = None
    elif draft.venue:
        draft.location = "on_campus"
    if re.search(r"\b(large|larger|big|huge)\b", t):
        draft.scale = "large"
    elif re.search(r"\b(small|smaller|little)\b", t):
        draft.scale = "small"
    if re.search(r"\b(public|community|families|kids|children|alumni|non-students)\b", t):
        draft.outside_guests = True
    if re.search(r"\bsga\b|student government|university fund|department|allocation", t):
        draft.funding_source = "university"
    elif re.search(r"our own|\bdues\b|fundrais|our account|org account|bank account", t):
        draft.funding_source = "org_account"
    draft.activities, draft.removed_activities = _activities(t)
    draft.event_name = _name(text)
    if re.search(r"\b(eagle dining|aramark)\b", t):
        # Campus dining in any capitalization ("Food from Eagle dining").
        draft.vendor_name = "Eagle Dining"
    else:
        m = re.search(
            r"\b(?:from|by|with|catered by)\s+([A-Z][\w'.]*(?:\s+(?:&|and|[A-Z][\w'.]*)){0,4})",
            text,
        )
        if m and m[1].split()[0].lower() not in MONTHS:
            draft.vendor_name = m[1].strip()
    return draft


QUESTIONS = {
    "event_date": "When is it?",
    "scale": "Is it a smaller or larger event?",
    "venue": "Where on campus?",
    "funding_source": "Who's paying: university funds or your own account?",
    "attendee_count": "About how many people?",
}


def missing(facts: dict) -> list[dict]:
    gaps = [k for k in ("event_date", "scale", "attendee_count") if facts.get(k) is None]
    if facts.get("location") != "off_campus" and not facts.get("venue"):
        gaps.insert(1, "venue")
    if facts.get("funding_source") in (None, "unknown"):
        gaps.append("funding_source")
    return [{"field": k, "question": QUESTIONS[k]} for k in gaps]


def merge(facts: dict, draft: PlanDraft) -> dict:
    """What the student just said wins; anything they didn't mention is kept."""
    merged = dict(facts)
    values = draft.model_dump(
        mode="json", exclude={"event_name", "vendor_name", "activities", "removed_activities"}
    )
    merged.update({k: v for k, v in values.items() if v is not None})
    # Follow-ups add to the plan; "no …" takes an activity out. Nothing else is dropped.
    removed = set(draft.removed_activities)
    kept = [a for a in facts.get("activities", []) if a not in removed]
    merged["activities"] = list(
        dict.fromkeys([*kept, *(a for a in draft.activities if a not in removed)])
    )
    if draft.vendor_name and not (facts.get("vendor") or {}).get("name"):
        merged["vendor"] = {**(facts.get("vendor") or {}), "name": draft.vendor_name}
    return merged
