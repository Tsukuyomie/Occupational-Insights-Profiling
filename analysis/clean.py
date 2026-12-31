"""Turns the raw survey export into one tidy table:  python analysis/clean.py

Reads data/survey_raw.csv and writes data/survey_clean.csv.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"

# People chose a range. Averages use its middle; the top range has no upper end,
# so its lower end is used.
BANDS = {  # answer: (label, order, lowest, highest, value used)
    "0-40k": ("Under $40k", 1, 0, 40, 20), "41k-65k": ("$41k to $65k", 2, 41, 65, 53),
    "66k-85k": ("$66k to $85k", 3, 66, 85, 75.5), "86k-105k": ("$86k to $105k", 4, 86, 105, 95.5),
    "106k-125k": ("$106k to $125k", 5, 106, 125, 115.5),
    "125k-150k": ("$125k to $150k", 6, 125, 150, 137.5),
    "150k-225k": ("$150k to $225k", 7, 150, 225, 187.5), "225k+": ("Over $225k", 8, 225, None, 225),
}
DIFFICULTY = ["Very Easy", "Easy", "Neither easy nor difficult", "Difficult", "Very Difficult"]
SATISFACTION = {"Salary": "sat_salary", "Work/Life Balance": "sat_work_life",
                "Coworkers": "sat_coworkers", "Management": "sat_management",
                "Upward Mobility": "sat_promotion", "Learning New Things": "sat_learning"}
AGE_GROUPS = ([0, 24, 29, 34, 39, 200], ["Under 25", "25 to 29", "30 to 34", "35 to 39", "40 and over"])

COUNTRY_FIXES = {
    "africa (nigeria)": "Nigeria", "argentine": "Argentina", "austr": None, "brazik": "Brazil",
    "irel": "Ireland", "ire": "Ireland", "kenua": "Kenya", "leba": "Lebanon", "fin": "Finland",
    "perú": "Peru", "portugsl": "Portugal", "sg": "Singapore", "uae": "United Arab Emirates",
    "uzb": "Uzbekistan", "macedonia": "North Macedonia", "aisa": None, "please specify)": None,
    "republic democratic of congo": "DR Congo",
}
# First match wins, so the more specific words come first.
INDUSTRY_WORDS = [
    ("Not working or studying", "student|unemployed|looking for job|not (?:currently )?working|studying|none|home maker|bootcamp"),
    ("Retail and e-commerce", "retail|reta|e-?com|fashion|wholesale|fmcg|cosmetics|home and living"),
    ("Manufacturing", "manuf|semiconductor|chemical|electronics|consumer elec|sensors"),
    ("Automotive and aerospace", "auto|avia|aero|arrosp|space & defense|defense"),
    ("Consulting and services", "consult|consulti|^cons$|cobsuk|audit|professional services|outsourc|staffing|legal"),
    ("Marketing and media", "market|advert|media|digital mar|entertainment|igaming|sports|culture"),
    ("Energy and utilities", "energy|oil|utili|renewable"),
    ("Logistics and transport", "logistic|supply|transp|warehouse|distribution|maritime"),
    ("Government and non-profit", "gover|state|police|law enf|non-? ?profit|ngo|social work|homeless|urban"),
    ("Hospitality and food", "hospital|food|culinary|beverage|poultry"), ("Finance", "insurance"),
    ("Healthcare", "medical|biotech"), ("Tech", "^it$|data insights"),
]


def free_text(series: pd.Series) -> pd.Series:
    """'Please Specify):Nigeria' -> 'Nigeria'."""
    return series.fillna("").str.replace(r"^(Other \()?Please Specify\):?", "", regex=True).str.strip()


def country(choice: str, written: str) -> str:
    if choice != "Other":
        return choice
    fixed = COUNTRY_FIXES.get(written.lower(), written.title())
    return fixed or "Not stated"


def industry(choice: str, written: pd.Series) -> str:
    if choice != "Other":
        return choice
    text = pd.Series([written.lower()])
    return next((name for name, words in INDUSTRY_WORDS if text.str.contains(words).iat[0]), "Other")


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    text = raw.select_dtypes(exclude="number").apply(lambda c: c.str.strip())
    find = {c.split(" - ")[0]: c for c in raw.columns}
    out = pd.DataFrame({"response_id": text["Unique ID"]})
    # The export mixed up day and month and lost dates after the 12th. The first eight
    # characters of each ID are the time it was created, which is still intact.
    made = pd.to_datetime(out["response_id"].str[:8].map(lambda h: int(h, 16)), unit="s", utc=True)
    out["survey_date"] = made.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    role = text["Q1 - Which Title Best Fits your Current Role?.1"]
    out["role"] = role.replace({"Student/Looking/None": "Student or job seeker", "Other": "Other role"})
    out["is_working"] = role.ne("Student/Looking/None").map({True: "Yes", False: "No"})
    out["switched_career"] = text[find["Q2"]]
    band = text["Q3 - Current Yearly Salary (in USD)"].map(BANDS)
    for i, name in enumerate(["pay_band", "pay_band_order", "pay_low_usd", "pay_high_usd", "pay_usd"]):
        values = band.map(lambda b, i=i: b[i])
        out[name] = (values * 1000).astype("Int64") if name.endswith("usd") else values
    out["industry"] = [industry(a, b) for a, b in zip(
        text["Q4 - What Industry do you work in?.1"], free_text(text["Q4 - What Industry do you work in?.2"]))]
    out["favourite_language"] = text["Q5 - Favorite Programming Language.1"]
    for label, name in SATISFACTION.items():
        column = next(c for c in raw.columns if c.startswith("Q6") and c.endswith(f"({label})"))
        out[name] = raw[column].astype("Int64")
    out["pay_happiness"] = pd.cut(out["sat_salary"].astype(float), [-1, 3, 6, 10],
                                  labels=["Unhappy (0-3)", "In between (4-6)", "Happy (7-10)"])
    out["pay_happiness_order"] = pd.cut(out["sat_salary"].astype(float), [-1, 3, 6, 10], labels=False).add(1).astype("Int64")
    out["difficulty"] = text[find["Q7"]]
    out["difficulty_order"] = out["difficulty"].map({d: i + 1 for i, d in enumerate(DIFFICULTY)})
    out["top_priority"] = text[find["Q8"]].str.replace(r"^Other \(Please Specify\).*", "Something else", regex=True)
    out["gender"] = text["Q9 - Male/Female?"]
    out["age"] = raw["Q10 - Current Age"]
    out["age_group"] = pd.cut(out["age"], AGE_GROUPS[0], labels=AGE_GROUPS[1]).astype(str)
    out["age_group_order"] = pd.cut(out["age"], AGE_GROUPS[0], labels=False) + 1
    choice = text["Q11 - Which Country do you live in?.1"]
    out["country"] = [country(a, b) for a, b in zip(
        choice, free_text(text["Q11 - Which Country do you live in?.2"]))]
    out["country_group"] = choice.replace("Other", "Other countries")
    out["education"] = text["Q12 - Highest Level of Education"].fillna("").replace("", "Not stated")
    return out


if __name__ == "__main__":
    result = clean(pd.read_csv(DATA / "survey_raw.csv", keep_default_na=True))
    result.to_csv(DATA / "survey_clean.csv", index=False, lineterminator="\n")
    print(f"Saved {len(result)} responses and {result.shape[1]} columns.")
