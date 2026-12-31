"""Writes the figures the Power BI report should show:  python powerbi/expected_values.py"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "analysis"))
import findings as f  # noqa: E402


def lines() -> list[str]:
    survey = f.load()
    jobs = f.working(survey)
    us = jobs[jobs["country_group"] == "United States"]
    usd = "${:,.0f}".format
    out = ["# Figures to check your report against", "",
           "Set the slicers as shown and compare. A difference usually means a filter is set or a column has the wrong type.",
           "", "| Slicers | Measure | Should show |", "|---|---|---|"]

    def add(slicer, measure, value):
        out.append(f"| {slicer} | {measure} | {value} |")
    add("None", "People", len(survey))
    add("None", "Working people", len(jobs))
    add("None", "Average pay", usd(jobs["pay_usd"].mean()))
    add("None", "Switched career %", f"{(survey['switched_career'] == 'Yes').mean():.1%}")
    add("None", "Found it hard %", f"{(survey['difficulty_order'] >= 4).mean():.1%}")
    hard = f.hard_to_enter(survey)
    add("Career switch: Yes", "Found it hard %", f"{hard['switched']:.1%}")
    add("Career switch: No", "Found it hard %", f"{hard['did_not']:.1%}")
    for country, row in f.pay_by(jobs, "country_group").iterrows():
        add(f"Country: {country}", "Average pay", usd(row["mean"]))
    india = jobs[jobs["country_group"] == "India"]["pay_usd"].mean()
    add("Country: India", "Pay compared with US", f"{india / us['pay_usd'].mean():.1%}")
    bands = jobs.drop_duplicates("pay_band_order").set_index("pay_band_order")["pay_band"]
    for name, group in (("United States", us), ("India", jobs[jobs["country_group"] == "India"])):
        add(f"Country: {name}", "Middle pay range", bands[int(group["pay_band_order"].median())])
    for role, row in f.pay_by(us, "role").iterrows():
        enough = row["people"] >= 10
        add(f"United States, {role}", "Average pay", usd(row["mean"]) if enough else "(blank)")
        if enough:
            add(f"United States, {role}", "Pay low to Pay high", f"{usd(row['low'])} to {usd(row['high'])}")
    for topic, row in f.satisfaction(jobs).sort_values("mean").iterrows():
        add(f"Topic: {topic}", "Average score", f"{row['mean']:.2f}")
    for group, row in f.priority_by_pay_satisfaction(jobs).iterrows():
        add(f"Happy with pay: {group}", "Priority % for Better Salary", f"{row['Better Salary']:.1%}")
    return out


if __name__ == "__main__":
    (HERE / "EXPECTED_VALUES.md").write_text("\n".join(lines()) + "\n", encoding="utf-8", newline="\n")
