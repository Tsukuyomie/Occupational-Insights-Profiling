"""Puts the data and the calculated figures into the page:  python dashboard/build.py

Writes docs/index.html, a single file that needs no server.
"""
import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "analysis"))
import findings as f  # noqa: E402
from clean import AGE_GROUPS, BANDS, DIFFICULTY  # noqa: E402

COLUMNS = {"country": "country_group", "role": "role", "band": "pay_band", "education": "education",
           "age": "age_group", "switched": "switched_career", "language": "favourite_language",
           "gender": "gender", "difficulty": "difficulty", "priority": "top_priority",
           "happiness": "pay_happiness"}
ORDER = {"country": ["United States", "Canada", "United Kingdom", "India", "Other countries"],
         "band": [b[0] for b in BANDS.values()], "age": AGE_GROUPS[1], "difficulty": DIFFICULTY,
         "happiness": ["Unhappy (0-3)", "In between (4-6)", "Happy (7-10)"]}


def effect(value: float) -> str:
    """1.146 -> '+15%'."""
    change = round((value - 1) * 100)
    return f"+{change}%" if change > 0 else f"−{-change}%" if change < 0 else "0%"


def build() -> str:
    survey = f.load()
    jobs = f.working(survey)
    levels = {k: ORDER.get(k) or survey[c].value_counts().index.tolist() for k, c in COLUMNS.items()}
    table = pd.DataFrame({k: survey[c].map({v: i for i, v in enumerate(levels[k])}) for k, c in COLUMNS.items()})
    table["working"] = (survey["is_working"] == "Yes").astype(int)
    table["pay"] = survey["pay_usd"]
    for column in f.SATISFACTION:
        table[column] = survey[column]
    rows = [[None if pd.isna(v) else int(v) for v in r] for r in table.itertuples(index=False)]
    # Rounded, because the last digits differ between computers.
    explained = sorted(((k, round(v, 4)) for k, v in f.variation_explained(jobs).items()), key=lambda x: -x[1])
    data = {"columns": list(table.columns), "levels": levels, "rows": rows,
            "satisfaction": f.SATISFACTION, "explained": explained}

    model, pay = f.pay_model(jobs), f.pay_by(jobs, "country_group")
    scientist, switch, masters = (model.loc[next(i for i in model.index if i.endswith(e))] for e in
                                  ("[T.Data Scientist]", "switched_career[T.Yes]", "[T.Masters]"))
    values = {
        "us_pay": f"${pay.loc['United States', 'mean'] / 1000:.0f},000",
        "india_pay": f"${pay.loc['India', 'mean'] / 1000:.0f},000", "working": str(len(jobs)),
        "r2_role": f"{dict(explained)['Job title']:.0%}", "ds_people": str((jobs["role"] == "Data Scientist").sum()),
    }
    for name, row in (("switch", switch), ("ds", scientist), ("masters", masters)):
        values[f"{name}_effect"] = effect(row["multiple"])
        values[f"{name}_range"] = f"{effect(row['low'])} to {effect(row['high'])}"
    page = (HERE / "template.html").read_text(encoding="utf-8")
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], page)
    return page.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"), ensure_ascii=False))


if __name__ == "__main__":
    target = HERE.parent / "docs" / "index.html"
    target.write_text(build(), encoding="utf-8", newline="\n")
    print(f"Saved {target} ({target.stat().st_size / 1024:.0f} KB)")
