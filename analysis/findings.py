"""The statistics behind the findings. The notebook, dashboard and tests all use this file."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import optimize, stats

DATA = Path(__file__).resolve().parent.parent / "data" / "survey_clean.csv"
SATISFACTION = {
    "sat_salary": "Salary", "sat_promotion": "Promotion chances", "sat_management": "Management",
    "sat_learning": "Learning new things", "sat_work_life": "Work-life balance",
    "sat_coworkers": "Coworkers",
}
MODEL = ("log_pay ~ C(role, Treatment('Data Analyst')) + C(country_group, Treatment('United States'))"
         " + C(education, Treatment('Bachelors')) + switched_career + gender + age_decades")


def load() -> pd.DataFrame:
    return pd.read_csv(DATA)


def working(df: pd.DataFrame) -> pd.DataFrame:
    """People with a job. Pay means nothing for students and job seekers."""
    out = df[df["is_working"] == "Yes"].copy()
    out["log_pay"] = np.log(out["pay_usd"])
    out["age_decades"] = out["age"] / 10
    return out


def mean_with_range(values: pd.Series) -> dict:
    """Average and 95% confidence interval."""
    values = values.dropna()
    n, mean = len(values), float(values.mean())
    half = float(stats.t.ppf(0.975, n - 1) * values.std(ddof=1) / np.sqrt(n)) if n > 1 else np.nan
    return {"people": n, "mean": mean, "low": mean - half, "high": mean + half}


def pay_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    return pd.DataFrame({k: mean_with_range(g["pay_usd"]) for k, g in df.groupby(column)}).T


def variation_explained(df: pd.DataFrame) -> dict[str, float]:
    """Share of the variation in log pay that each factor explains on its own (R squared)."""
    names = {"Country": "country_group", "Age": "age_decades", "Education": "education",
             "Job title": "role", "Career switch": "switched_career"}
    return {k: float(smf.ols(f"log_pay ~ {c}", df).fit().rsquared) for k, c in names.items()}


def pay_model(df: pd.DataFrame) -> pd.DataFrame:
    """Pay multiples with everything else held equal. 1.10 means 10% more."""
    # One person gave their age as 92; leave out ages that would distort the slope.
    fit = smf.ols(MODEL, df[df["age"] < 80]).fit(cov_type="HC3")
    interval = np.exp(fit.conf_int())
    return pd.DataFrame({"multiple": np.exp(fit.params), "low": interval[0],
                         "high": interval[1], "p": fit.pvalues})


def range_model(df: pd.DataFrame) -> pd.Series:
    """The same model fitted to the pay ranges themselves, without using their middles."""
    data = df[df["age"] < 80]
    design = smf.ols(MODEL, data)
    x = design.exog
    # Close the gaps between ranges: 40k to 41k belongs to no one.
    with np.errstate(divide="ignore"):
        low = np.log(data["pay_low_usd"].to_numpy(float))
    high = np.log(data["pay_high_usd"].fillna(np.inf).to_numpy(float))

    def loss(params):
        spread = np.exp(params[-1])
        centre = x @ params[:-1]
        a, b = (low - centre) / spread, (high - centre) / spread
        # Subtract in whichever tail keeps precision.
        chance = np.where(a > 0, stats.norm.sf(a) - stats.norm.sf(b), stats.norm.cdf(b) - stats.norm.cdf(a))
        return -np.log(np.maximum(chance, 1e-300)).sum()

    start = np.append(design.fit().params.to_numpy(), np.log(0.5))
    best = optimize.minimize(loss, start, method="BFGS")
    return pd.Series(np.exp(best.x[:-1]), index=design.exog_names)


def hard_to_enter(df: pd.DataFrame) -> dict:
    """Career switchers and others who found it difficult or very difficult to break in."""
    hard = df["difficulty_order"] >= 4
    table = pd.crosstab(df["switched_career"], hard)
    return {"switched": float(hard[df["switched_career"] == "Yes"].mean()),
            "did_not": float(hard[df["switched_career"] == "No"].mean()),
            "p": float(stats.chi2_contingency(table)[1])}


def satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """Average score out of 10, and how closely each score follows pay."""
    out = {}
    for column, label in SATISFACTION.items():
        rho, p = stats.spearmanr(df["pay_usd"], df[column], nan_policy="omit")
        out[label] = mean_with_range(df[column]) | {"link_with_pay": float(rho), "p": float(p)}
    return pd.DataFrame(out).T


def priority_by_pay_satisfaction(df: pd.DataFrame) -> pd.DataFrame:
    """What people want most in a new job, by how happy they are with their pay."""
    return pd.crosstab(df["pay_happiness"], df["top_priority"], normalize="index")
