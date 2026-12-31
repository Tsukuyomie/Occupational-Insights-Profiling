# Data

**Source:** Data Professional Survey by Alex Freberg (Alex The Analyst), June 2022. [Original file](https://github.com/AlexTheAnalyst/Power-BI/blob/main/Power%20BI%20-%20Final%20Project.xlsx).

- `survey_raw.csv`: the answers as stored in the original Power BI report. Ethnicity is left out because the analysis doesn't use it and small groups could make people recognisable.
- `survey_clean.csv`: one row per person, made by `python analysis/clean.py`.

## What cleaning does

| Problem | Fix |
|---|---|
| Day and month were swapped, and 126 dates after the 12th were lost | Rebuilt from the creation time inside each response ID |
| Pay is a range, such as "41k-65k" | Kept the range, its limits and its order, and added its middle as an estimate |
| Students and job seekers have pay ranges too | Marked with `is_working`, and left out of pay figures |
| Countries typed by hand ("Kenua", "Portugsl", "UAE") | Corrected to one spelling |
| Industries typed by hand (over 100 versions) | Grouped into 19 industries |
| Education left blank by 52 people | "Not stated" instead of an empty label |

## Columns in `survey_clean.csv`

| Column | Meaning |
|---|---|
| response_id, survey_date | ID and date (New York time) |
| role, is_working | Job title, and whether the person has a job |
| switched_career | Moved into data from another career |
| pay_band, pay_band_order | Yearly pay range in US dollars, and its position from 1 to 8 |
| pay_low_usd, pay_high_usd, pay_usd | Limits of the range and the value used for averages. "Over $225k" has no upper limit and counts as $225,000 |
| industry, favourite_language | Industry and favourite programming language |
| sat_* | Happiness with each part of the job, 0 to 10. Blank if not answered |
| pay_happiness, pay_happiness_order | `sat_salary` in three groups |
| difficulty, difficulty_order | How hard it was to get into data, 1 (very easy) to 5 (very difficult) |
| top_priority | What matters most in a new job |
| gender, age, age_group, age_group_order | About the person |
| country, country_group | Corrected country, and the survey's own five groups |
| education | Highest level of education |
