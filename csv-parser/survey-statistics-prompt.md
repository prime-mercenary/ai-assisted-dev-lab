# Prompts

## Survey statistics

Each prompt asks the AI to write a Python function that answers one prediction question from the class survey CSV. Replace `[COLUMN NAME]` with the exact header from your exported file, and check the header row first. Students should run the function, then compare the output with the Google Form's Responses tab.

Shared rule for every prompt: ask for a function, not a one-off script, and ask it to print the answer and the number of rows it used.

### 1. Tea, coffee or neither: who wins?

```
Write a Python function that reads survey.csv using the csv module and returns
the most common answer in the column "[COLUMN NAME]". Clean the values first:
strip spaces and compare in lowercase, and skip blank cells. Return the winner,
its count, and the total number of valid answers. Print all three.
```

### 2. Biryani, dosa or pizza?

```
Write a Python function that reads survey.csv and counts each answer in
"[COLUMN NAME]", ignoring blank cells and extra spaces. Return a dictionary of
answer to count, sorted from most to least common. Print the result as a table.
```

### 3. Which section sleeps the most?

```
Write a Python function that reads survey.csv and calculates the average value
of "[COLUMN NAME]" (hours of sleep) for each section. Before averaging, convert
the value to a number, skip blank cells, and drop any value below 0 or above 24.
Print each section's average to one decimal place and report how many rows were
dropped.
```

### 4. How comfortable is the class with Git?

```
Write a Python function that reads survey.csv and returns the average, median
and count of answers in "[COLUMN NAME]" (a 1 to 5 scale). Skip blank cells and
any value outside 1 to 5. Also return how many students chose each score from
1 to 5. Print all of it.
```

### 5. Which music app wins?

```
Write a Python function that reads survey.csv. The column "[COLUMN NAME]" holds
comma-separated answers, for example "Spotify, YouTube Music". Split each cell
on commas, strip spaces, lowercase the names, and count how many students chose
each app. Return the counts sorted from highest to lowest and print them.
```

### 6. Which programming language is the class favourite?

```
Write a Python function that reads survey.csv and counts answers in
"[COLUMN NAME]" (free text). Normalise the values before counting: strip spaces,
lowercase, and treat "py" as "python". Skip blank cells. Return the top 5 answers
with their counts and print them.
```

### 7. Which IPL team has the most fans?

```
Write a Python function that reads survey.csv and counts the answers in
"[COLUMN NAME]". Normalise the values before counting: strip spaces, lowercase,
and treat common short names as the same team (for example "csk" and
"chennai super kings"). Skip blank cells. Return the top 3 teams with their
counts and print them.
```

### 8. What share of the class already uses AI for coding?

```
Write a Python function that reads survey.csv and calculates the percentage of
students who answered each option in "[COLUMN NAME]" (Yes, Sometimes, No).
Ignore blank cells and use only the valid answers as the denominator. Print each
option's percentage to one decimal place, and print the total number of valid
answers.
```

