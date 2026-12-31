# What does it take to build a career in data?

An analysis of 630 data professionals: what is linked to higher pay, whether switching careers costs you, and what people are unhappy with. Built with Python, SQL and an interactive web dashboard, plus a kit for building the Power BI report.

![Dashboard: each dot is one person, placed by country and pay range](docs/dashboard.png)

**To explore the dashboard,** download [`docs/index.html`](docs/index.html) and open it in a browser. It's a single file that needs no installation.

## Findings

1. **Where you live matters far more than your job title.** Country alone explains 48% of the variation in pay. Job title explains 2%. A worldwide "average salary by role" therefore says very little.
2. **Switching into data is harder, with no sign of lower pay.** 37% of switchers found it hard to get in, against 25% of others. With country, role, education, gender and age held equal, their pay differs by −1% (95% interval: −9% to +8%).
3. **Data scientists earn about 49% more than data analysts, all else equal.** Only 25 answered, so the real gap could be anywhere from 13% to 96%.
4. **Pay is the biggest complaint, but not the only wish.** Salary scores lowest (4.5 out of 10) and coworkers highest (6.1). Among people happy with their pay, only 35% put better pay first in a new job, against 60% of those who are unhappy with it.

**What I'd recommend**
- *To job seekers:* compare salaries within your country, and don't let the difficulty of switching put you off on pay grounds.
- *To employers:* fix pay first where it's low. Where it's already good, remote work, balance and culture matter more.

## How it was done

| Step | Where |
|---|---|
| Clean the data: recover lost dates, unify hand-typed countries and industries | [`analysis/clean.py`](analysis/clean.py), [`data/README.md`](data/README.md) |
| Answer 8 business questions in SQL (CTEs, window functions) | [`analysis/queries.sql`](analysis/queries.sql) |
| Test the findings: regression, confidence intervals, chi-squared, rank correlation | [`analysis/analysis.ipynb`](analysis/analysis.ipynb) |
| Interactive dashboard in plain HTML and JavaScript | [`dashboard/`](dashboard) |
| Power BI: data queries, DAX measures, theme, page-by-page guide | [`powerbi/`](powerbi) |

**The original report.** This project began as a one-page Power BI report, kept in [`powerbi/original_report.pbix`](powerbi/original_report.pbix). It compared average salaries by role across all countries and gave students a salary. The new version compares like with like, shows how many people are behind each figure, and hides averages of fewer than 10 people.

## Limits

- The survey was run by a data analytics YouTuber and people chose to take part, so it doesn't represent all data professionals.
- People picked pay ranges, so averages are estimates. A second model fitted to the ranges themselves gives the same main findings.
- Pay isn't adjusted for the cost of living, and years of experience weren't asked.
- These are links between answers, not proof that one thing causes another.

## Run it yourself

Needs Python 3.11 or newer.

```bash
pip install -r requirements.txt
python analysis/clean.py              # makes data/survey_clean.csv
python analysis/run_sql.py            # prints the answer to each SQL query
python dashboard/build.py             # makes docs/index.html
python powerbi/expected_values.py     # makes the figures to check Power BI against
pytest                                # checks that everything agrees
```

## Credit

Survey data by [Alex Freberg (Alex The Analyst)](https://github.com/AlexTheAnalyst/Power-BI). His Power BI tutorial was the starting point for the original report. The questions, cleaning, statistics, SQL and dashboard in this version go beyond it.
