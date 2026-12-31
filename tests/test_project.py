import json
import re
from pathlib import Path

import pandas as pd
import pytest

import build
import clean
import expected_values
import findings as f
from run_sql import run_all

ROOT = Path(__file__).resolve().parent.parent
RAW = pd.read_csv(ROOT / "data" / "survey_raw.csv")
SURVEY = f.load()
JOBS = f.working(SURVEY)
SQL = run_all()


def test_saved_files_are_up_to_date():
    fresh = clean.clean(RAW).to_csv(index=False, lineterminator="\n")
    assert fresh == (ROOT / "data" / "survey_clean.csv").read_text(encoding="utf-8")
    assert expected_values.lines() == (ROOT / "powerbi" / "EXPECTED_VALUES.md").read_text(encoding="utf-8").splitlines()


def test_nobody_is_lost_or_counted_twice():
    assert len(SURVEY) == len(RAW) == 630
    assert SURVEY["response_id"].is_unique


def test_recovered_dates_agree_with_the_ones_that_survived():
    """The export swapped day and month: 2022-10-06 was really 10 June."""
    old = pd.to_datetime(RAW["Date Taken (America/New_York)"])
    new = pd.to_datetime(SURVEY["survey_date"])
    known = old.notna()
    assert known.sum() == 504
    assert (old[known].dt.month == new[known].dt.day).all() and (new.dt.month == 6).all()


def test_pay_uses_the_middle_of_the_range():
    pay = SURVEY.drop_duplicates("pay_band").set_index("pay_band")["pay_usd"]
    assert pay["Under $40k"] == 20_000 and pay["$41k to $65k"] == 53_000 and pay["Over $225k"] == 225_000


@pytest.mark.parametrize("choice, typed, expected", [
    ("Other", "Kenua", "Kenya"), ("Other", "TUNISIA", "Tunisia"), ("Other", "UAE", "United Arab Emirates"),
    ("Other", "", "Not stated"), ("India", "", "India")])
def test_countries(choice, typed, expected):
    if typed == "":
        typed = "Please Specify)" if choice == "Other" else ""
    assert clean.country(choice, typed) == expected


def test_sql_and_python_agree():
    by_role = next(t for n, t in SQL.items() if n.startswith("3."))
    us = JOBS[JOBS["country"] == "United States"].groupby("role")["pay_usd"].mean()
    for _, row in by_role.iterrows():
        assert row["average_pay"] == pytest.approx(us[row["role"]], abs=1)
    hard = next(t for n, t in SQL.items() if n.startswith("6.")).set_index("switched_career")
    assert hard.loc["Yes", "percent_found_it_hard"] == pytest.approx(f.hard_to_enter(SURVEY)["switched"] * 100, abs=0.06)
    scores = next(t for n, t in SQL.items() if n.startswith("7.")).set_index("topic")["average_out_of_10"]
    for topic, row in f.satisfaction(JOBS).iterrows():
        assert scores[topic] == pytest.approx(row["mean"], abs=0.006)


def test_both_pay_models_tell_the_same_story():
    middles, ranges = f.pay_model(JOBS)["multiple"], f.range_model(JOBS)
    for ending in ("[T.India]", "[T.Data Scientist]", "[T.Masters]"):
        name = next(i for i in middles.index if i.endswith(ending))
        assert (middles[name] > 1) == (ranges[name] > 1)
    assert ranges["switched_career[T.Yes]"] == pytest.approx(1, abs=0.05)


def test_dashboard_is_current_and_complete():
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    assert page == build.build()
    assert "{{" not in page
    data = json.loads(re.search(r"const D = (\{.*\});\n", page)[1])
    at = {c: i for i, c in enumerate(data["columns"])}
    pay = [r[at["pay"]] for r in data["rows"] if r[at["working"]]]
    assert len(pay) == 540 and sum(pay) == JOBS["pay_usd"].sum()


def test_readme_quotes_the_right_figures():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    explained, hard = f.variation_explained(JOBS), f.hard_to_enter(SURVEY)
    model, wish = f.pay_model(JOBS), f.priority_by_pay_satisfaction(JOBS)["Better Salary"]
    scientist = model.loc[next(i for i in model.index if i.endswith("[T.Data Scientist]"))]
    for quote in (f"explains {explained['Country']:.0%}", f"explains {explained['Job title']:.0%}",
                  f"{hard['switched']:.0%} of switchers", f"against {hard['did_not']:.0%} of others",
                  f"about {scientist['multiple'] - 1:.0%} more", f"from {scientist['low'] - 1:.0%} to {scientist['high'] - 1:.0%}",
                  f"only {wish['Happy (7-10)']:.0%} put", f"against {wish['Unhappy (0-3)']:.0%} of those"):
        assert quote in text, quote
