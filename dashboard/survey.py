"""Load the class export without changing the original responses."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
import unicodedata

import pandas as pd


SOURCE = Path(__file__).resolve().parents[1] / "csv-parser" / "Class survey.csv"
HEADERS = {
    "time": "Timestamp",
    "section": "Section",
    "sleep": "Hours of sleep last night",
    "drink": "Tea, coffee or neither",
    "food": "Biryani, dosa or pizza, if you could only eat one forever?",
    "language": "Favourite programming language",
    "python": "How comfortable are you with python",
    "ai": "Do you already use AI tools for coding?",
    "git": "How familiar are you with Git",
    "screen": "Daily screen time in hours",
    "commute": "Commute to college in minutes",
    "movie": "Favorite movie watched in 2026",
    "team": "Favourite IPL team",
    "music": "How do you listen to music?",
    "singer": "Favourite singer",
    "wrapped": "How many minutes did you listen to music in your most recent Wrapped (Spotify or YouTube Music) - optional",
}
LABELS = {
    "section": "Class section", "sleep": "Sleep last night (hours)",
    "screen": "Daily screen time (hours)", "commute": "Commute (minutes)",
    "ai": "AI tools for coding", "language": "Programming languages",
    "python": "Python comfort", "git": "Git familiarity",
    "music": "Music platforms", "wrapped": "Wrapped listening (minutes)",
    "singer": "Favourite singers", "movie": "Favourite movies",
    "team": "IPL teams", "drink": "Drink preferences", "food": "Food preferences",
}
LIMITS = {"sleep": 24, "screen": 24, "commute": 1440, "wrapped": 527040,
          "python": 5, "git": 5}
MULTI = {"language", "music", "singer", "movie"}

# Field-specific aliases avoid merging different languages, teams or sequels.
ALIASES = {
    "language": {"py": "Python", "python3": "Python", "js": "JavaScript",
                 "cpp": "C++", "c plus plus": "C++", "may be c": "C"},
    "music": {"yt music": "YouTube Music", "youtube": "YouTube Music"},
    "drink": {"tea": "Chai"},
    "movie": {"doomsday": "Avengers: Doomsday", "durandar": "Dhurandhar",
              "spiderman": "Spider-Man", "spiderman:no way home": "Spider-Man: No Way Home",
              "brand new day": "Spider-Man: Brand New Day",
              "spiderman brand newvday": "Spider-Man: Brand New Day",
              "spiderman brand day home": "Spider-Man: Brand New Day",
              "avengers : endgame": "Avengers: Endgame"},
    "singer": {"anirudh": "Anirudh Ravichandran", "tyler swift": "Taylor Swift",
               "shreya": "Shreya Ghoshal", "a r rehman": "A. R. Rahman"},
    "team": {"royal challengers bangalore": "RCB", "royal challengers bengaluru": "RCB",
             "chennai super kings": "CSK", "kolkata knight riders": "KKR",
             "punjab kings": "PBKS", "mi": "Mumbai Indians", "dc": "Delhi Capitals",
             "sunrisers hyderabad": "SRH", "rajasthan royals": "RR",
             "lucknow super giants": "LSG", "gujarat titans": "GT"},
}
for field, choices in {
    "language": ["C", "C++", "C#", "Python", "Java", "JavaScript", "Rust"],
    "music": ["Spotify", "YouTube Music", "Apple Music", "Amazon Music", "Other"],
    "team": ["RCB", "CSK", "PBKS", "KKR", "RR", "GT", "SRH", "LSG"],
    "ai": ["Yes", "Sometimes", "No"],
    "singer": ["KR$NA", "SPB", "KK", "Sushant KC", "Lana Del Rey"],
    "movie": ["KGF", "Ragini MMS", "Spider-Man"],
}.items():
    mapping = ALIASES.setdefault(field, {})
    mapping.update({name.casefold(): name for name in choices + list(mapping.values())})


def tidy(value):
    return " ".join(unicodedata.normalize("NFKC", value).split())


def number(field, value):
    if field in ("python", "git"):
        return int(value[0]) if re.fullmatch(r"[1-5](?:\.0+)?", value) else None
    match = re.fullmatch(
        r"(?:around |about |~\s*)?(\d+(?:\.\d+)?)\s*(h(?:ours?|rs?)?|m(?:in(?:ute)?s?)?)?",
        value.casefold(),
    )
    if not match:
        return None
    amount, unit = match.groups()
    amount = float(amount)
    hours = field in ("screen", "sleep")
    if unit and unit.startswith("h") != hours:
        amount = amount / 60 if hours else amount * 60
    return round(amount, 4) if amount <= LIMITS[field] else None


def categories(field, value):
    if field == "language":
        parts = re.split(r"[,;/&]|\band\b", value, flags=re.I)
    elif field == "movie" and value.casefold() == "ramayana and durandar":
        parts = ["Ramayana", "Dhurandhar"]
    elif field in MULTI:
        parts = re.split(r"[,;]" if field != "movie" else ";", value)
    else:
        parts = [value]
    choices = []
    for item in parts:
        key = item.strip().casefold()
        if not key:
            continue
        if field == "ai" and key not in ALIASES["ai"]:
            continue
        choices.append(ALIASES.get(field, {}).get(key, key.title()))
    return tuple(dict.fromkeys(choices))


@dataclass
class Survey:
    frame: pd.DataFrame
    corrections: list
    duplicates: Counter

    def select(self, section=""):
        if not section:
            return self
        subset = self.frame.loc[self.frame.section == section]
        return Survey(subset, [c for c in self.corrections if c[0] in subset.index],
                      Counter({section: self.duplicates[section]}))

    def counts(self, field):
        series = self.frame[field].dropna()
        counts = series.explode().value_counts()
        if field in LIMITS or field == "section":
            counts = counts.sort_index()
        if field in ("python", "git"):
            counts = counts.reindex(range(1, 6), fill_value=0)
        return counts, len(series)

    def csv(self):
        out = self.frame[list(LABELS)].copy()
        for field in MULTI:
            out[field] = out[field].map("; ".join, na_action="ignore")
        for field in out.select_dtypes(include="object"):
            out[field] = out[field].map(
                lambda v: "'" + v if v.startswith(("=", "+", "-", "@")) else v,
                na_action="ignore",
            )
        return out.rename(columns=LABELS).to_csv(index=False, float_format="%.10g")


def load_survey(path=SOURCE):
    source = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    source.columns = source.columns.str.strip()
    source = source[list(HEADERS.values())].copy()
    source.columns = list(HEADERS)
    # A timestamp alone is not a unique ID. Compare the entire submission.
    duplicate = source.map(tidy).duplicated()
    duplicates = Counter(source.loc[duplicate, "section"].map(tidy))
    frame = source.loc[~duplicate].copy()
    corrections = []
    for field in LABELS:
        values = []
        for index, raw in frame[field].items():
            value = tidy(raw)
            action = "Standardised"
            if not value:
                result = None
            elif field in LIMITS:
                result = number(field, value)
                if result is None:
                    action = "Excluded"
                elif field == "commute" and result > 360:
                    action = "Review · kept"
            else:
                names = categories(field, value)
                result = (names if field in MULTI else names[0]) if names else None
                if not result:
                    action = "Excluded"
                elif len(names) > 1:
                    action = "Split choices"
            display = ("; ".join(result) if isinstance(result, tuple)
                       else f"{result:g}" if isinstance(result, float) else str(result or ""))
            if raw and (raw != display or action != "Standardised"):
                corrections.append((index, field, raw, display, action))
            values.append(result)
        frame[field] = pd.to_numeric(pd.Series(values, index=frame.index)) if field in LIMITS else values
    frame["time"] = pd.to_datetime(frame.time.str.split(" GMT").str[0],
                                    format="%Y/%m/%d %I:%M:%S %p", errors="coerce")
    return Survey(frame, corrections, duplicates)
