"""Statistics for the class survey, using only the Python standard library."""

import argparse
import csv
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path


DEFAULT_CSV = Path(__file__).with_name("Class survey.csv")
TEA = "Tea, coffee or neither"
FOOD = "Biryani, dosa or pizza, if you could only eat one forever?"
SLEEP = "Hours of sleep last night"
GIT = "How familiar are you with Git"
MUSIC = "How do you listen to music?"
LANGUAGE = "Favourite programming language"
IPL = "Favourite IPL team"
AI = "Do you already use AI tools for coding?"

TEAM_ALIASES = {
    "csk": "chennai super kings",
    "rcb": "royal challengers bengaluru",
    "royal challengers bangalore": "royal challengers bengaluru",
    "mi": "mumbai indians",
    "kkr": "kolkata knight riders",
    "dc": "delhi capitals",
    "pbks": "punjab kings",
    "srh": "sunrisers hyderabad",
    "rr": "rajasthan royals",
    "gt": "gujarat titans",
    "lsg": "lucknow super giants",
}


def read_rows(path, *columns):
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = set(columns) - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")
        return list(reader)


def sorted_counts(counts):
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def print_counts(counts):
    print("Answer\tCount")
    for answer, count in counts.items():
        print(f"{answer}\t{count}")


def tea_coffee_winner(path=DEFAULT_CSV):
    answers = [row[TEA].strip().lower() for row in read_rows(path, TEA)]
    counts = sorted_counts(Counter(answer for answer in answers if answer))
    total = sum(counts.values())
    winner = next(iter(counts), None)
    count = counts[winner] if winner is not None else 0
    print(f"Winner: {winner if winner is not None else 'none'}; count: {count}; valid rows: {total}")
    return winner, count, total


def food_counts(path=DEFAULT_CSV):
    answers = [row[FOOD].strip() for row in read_rows(path, FOOD)]
    counts = sorted_counts(Counter(answer for answer in answers if answer))
    print_counts(counts)
    print(f"Valid rows: {sum(counts.values())}")
    return counts


def sleep_by_section(path=DEFAULT_CSV):
    values = defaultdict(list)
    dropped = 0
    for row in read_rows(path, "Section", SLEEP):
        section = row["Section"].strip()
        try:
            hours = float(row[SLEEP].strip())
        except ValueError:
            dropped += 1
            continue
        if not section or not math.isfinite(hours) or not 0 <= hours <= 24:
            dropped += 1
            continue
        values[section].append(hours)
    averages = {section: statistics.mean(hours) for section, hours in sorted(values.items())}
    for section, average in averages.items():
        print(f"Section {section}: {average:.1f} hours ({len(values[section])} rows)")
    print(f"Valid rows: {sum(map(len, values.values()))}; dropped rows: {dropped}")
    return averages, dropped


def git_comfort(path=DEFAULT_CSV):
    scores = []
    for row in read_rows(path, GIT):
        try:
            score = float(row[GIT].strip())
        except ValueError:
            continue
        if score in range(1, 6):
            scores.append(int(score))
    counts = {score: scores.count(score) for score in range(1, 6)}
    average = statistics.mean(scores) if scores else None
    median = statistics.median(scores) if scores else None
    print(f"Average: {average}; median: {median}; valid rows: {len(scores)}")
    print_counts(counts)
    return average, median, len(scores), counts


def music_app_counts(path=DEFAULT_CSV):
    counts = Counter()
    valid_rows = 0
    for row in read_rows(path, MUSIC):
        apps = {name.strip().lower() for name in re.split(r"[,;]", row[MUSIC]) if name.strip()}
        if apps:
            valid_rows += 1
            counts.update(apps)
    result = sorted_counts(counts)
    print_counts(result)
    print(f"Valid rows: {valid_rows}")
    return result


def favourite_languages(path=DEFAULT_CSV):
    answers = [row[LANGUAGE].strip().lower() for row in read_rows(path, LANGUAGE)]
    counts = Counter("python" if answer == "py" else answer for answer in answers if answer)
    result = dict(list(sorted_counts(counts).items())[:5])
    print_counts(result)
    print(f"Valid rows: {sum(counts.values())}")
    return result


def favourite_ipl_teams(path=DEFAULT_CSV):
    answers = [row[IPL].strip().lower() for row in read_rows(path, IPL)]
    counts = Counter(TEAM_ALIASES.get(answer, answer) for answer in answers if answer)
    result = dict(sorted(counts.items(), key=lambda item: (item[1], item[0]))[:3])
    print_counts(result)
    print(f"Valid rows: {sum(counts.values())}")
    return result


def ai_usage_percentages(path=DEFAULT_CSV):
    options = ("yes", "sometimes", "no")
    answers = [row[AI].strip().lower() for row in read_rows(path, AI)]
    counts = Counter(answer for answer in answers if answer in options)
    total = sum(counts.values())
    percentages = {option: 100 * counts[option] / total if total else 0.0 for option in options}
    for option, percentage in percentages.items():
        print(f"{option.title()}: {percentage:.1f}%")
    print(f"Valid rows: {total}")
    return percentages, total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", type=Path, default=DEFAULT_CSV)
    args = parser.parse_args()
    for title, function in (
        ("Tea, coffee or neither", tea_coffee_winner),
        ("Food", food_counts),
        ("Sleep by section", sleep_by_section),
        ("Git comfort", git_comfort),
        ("Music apps", music_app_counts),
        ("Programming languages", favourite_languages),
        ("IPL teams", favourite_ipl_teams),
        ("AI for coding", ai_usage_percentages),
    ):
        print(f"\n{title}")
        function(args.csv_file)


if __name__ == "__main__":
    main()
