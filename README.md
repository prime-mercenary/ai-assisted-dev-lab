# AI-Assisted Software Development Lab

Resources for a 2-day skill lab (18-19 December 2026) for 3rd-semester B.Tech Computer Science students.

## Layout

```
docs/
  session-plan.md           Two-day plan, timings, changes from the syllabus
  hallucination-types.md    Hallucination categories for the game
survey/
  questions.md              Class survey (Google Form) and level plan
day1/
  01-copy-paste-relay/      Chatbot vs in-editor assistant opening demo
    FACILITATOR.md          Facilitation notes
    project/                Starter project
    solution/               Completed solution
```

## Requirements
Python 3.9 or newer. No extra packages for the relay project.

## ClassPulse survey dashboard

Run these commands from the repository root in PowerShell with Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r dashboard\requirements.txt
.\.venv\Scripts\python.exe dashboard\app.py
```

Open [ClassPulse](http://127.0.0.1:5050). For subsequent runs, only the last command is needed.
Flask serves the dashboard locally. pandas reads `csv-parser/Class survey.csv` on each request.
Matplotlib generates the distribution, section comparisons, AI usage chart and small trend charts.

- **Overview** compares sleep, screen time, commute, AI use, languages and music platforms.
- **Data explorer** lists counts and shares for every question. Each answer uses the number
  of valid submissions for that question as its denominator. Each distinct choice in a
  multi-answer cell counts once, so shares for a question may sum to more than 100%.
- **Data cleaning** shows the transformations, exclusions and review flags. The source file
  stays intact. Change the field-specific alias lists in `dashboard/survey.py` to revise
  inferred matches, then restart the server. A timestamp alone cannot identify a student.
- **Export CSV** downloads the cleaned responses for the selected sections, excluding timestamps.

Run the dashboard tests with `.\.venv\Scripts\python.exe -m unittest discover -s dashboard`.
