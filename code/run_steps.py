"""Runs every project step for real and saves each output to ../outputs/.
Python 3.13.5, pandas 3.1.x. Run from this folder: python run_steps.py
"""
import io
import contextlib
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE.parent / "data", HERE.parent / "outputs"
OUT.mkdir(exist_ok=True)
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)

log = {}


def step(name):
    """Capture whatever a step prints, save it to outputs/<name>.txt."""
    class Ctx:
        def __enter__(self):
            self.buf = io.StringIO()
            self.cm = contextlib.redirect_stdout(self.buf)
            self.cm.__enter__()
        def __exit__(self, *a):
            self.cm.__exit__(*a)
            txt = self.buf.getvalue()
            (OUT / f"{name}.txt").write_text(txt, encoding="utf-8")
            log[name] = txt
            print(f"--- {name}\n{txt}")
    return Ctx()


import sys
(OUT / "environment.txt").write_text(f"Python {sys.version.split()[0]}, pandas {pd.__version__}, numpy {np.__version__}\n")

# =========== 1. QUESTION: define "late" ======================================
LATE_GRACE_MIN = 10

# =========== 2. LOAD =========================================================
with step("c2_01_load"):
    df = pd.read_csv(DATA / "deliveries_raw.csv")
    zones = pd.read_csv(DATA / "zones.csv")
    print(df.shape, zones.shape)
    print(df.head(3).to_string())

with step("c2_02_info"):
    df.info()

# ---- mistake: mixed date formats ------------------------------------------
with step("c2_03_dates_error"):
    print("first value:", df["Ordered At"].iloc[0], "| second value:", df["Ordered At"].iloc[1])
    try:
        pd.to_datetime(df["Ordered At"])
    except ValueError as e:  # real error text from this run
        lines = str(e).splitlines()
        print("ValueError:", lines[0])
    s = df["Ordered At"]
    n_us = int(s.str.contains("M$").sum())
    print("rows in ISO style:", len(s) - n_us, "| rows in US style with AM/PM:", n_us)

with step("c2_03b_dates_two_ways"):
    s = df["Ordered At"]
    explicit = pd.to_datetime(s, format="%Y-%m-%d %H:%M", errors="coerce").fillna(
        pd.to_datetime(s, format="%m/%d/%Y %I:%M %p", errors="coerce")
    )
    mixed = pd.to_datetime(s, format="mixed")  # guesses each value on its own
    print("explicit parse, values left unparsed:", int(explicit.isna().sum()))
    print("format='mixed' differs from the explicit parse in", int((mixed != explicit).sum()), "rows")

# clean column names
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# ---- text fixes ------------------------------------------------------------
with step("c2_04a_merge_before_text"):
    # mistake: merging before the zone spellings are fixed
    tmp = df.merge(zones[["zone_name", "distance_km"]], left_on="zone", right_on="zone_name", how="left")
    print("rows before and after the merge:", len(df), len(tmp))
    print("deliveries with no distance:", int(tmp["distance_km"].isna().sum()))

with step("c2_04_text_before"):
    print(sorted(df["zone"].unique().tolist()))
    print(sorted(df["driver"].unique().tolist()))

df["zone"] = df["zone"].str.strip().str.lower().str.replace(" ", "")
zone_map = {"central": "Central", "riverside": "Riverside", "hillcrest": "Hillcrest", "eastgate": "Eastgate"}
df["zone"] = df["zone"].map(zone_map)
df["driver"] = df["driver"].str.strip().str.title()

with step("c2_05_text_after"):
    print(sorted(df["zone"].unique().tolist()))
    print(sorted(df["driver"].unique().tolist()))

# ---- duplicates + test orders ----------------------------------------------
with step("c2_06_dups_tests"):
    before = len(df)
    print("exact duplicate rows:", df.duplicated().sum())
    df = df.drop_duplicates()
    print("rows after drop_duplicates:", len(df))
    print("test orders (driver TEST):", (df["driver"] == "Test").sum())
    df = df[df["driver"] != "Test"].reset_index(drop=True)
    print("rows:", before, "->", len(df))

# ---- types -----------------------------------------------------------------
def parse_times(s):
    iso = pd.to_datetime(s, format="%Y-%m-%d %H:%M", errors="coerce")
    us = pd.to_datetime(s, format="%m/%d/%Y %I:%M %p", errors="coerce")
    return iso.fillna(us)

with step("c2_07_dates_fix"):
    for c in ["ordered_at", "promised_by", "delivered_at"]:
        df[c] = parse_times(df[c])
    print(df[["ordered_at", "promised_by", "delivered_at"]].dtypes.to_string())
    print("unparsed ordered_at:", df["ordered_at"].isna().sum())
    print("unparsed promised_by:", df["promised_by"].isna().sum())
    print("missing delivered_at:", df["delivered_at"].isna().sum())
    print(df["status"].value_counts().to_string())
    print(df.loc[df["status"].eq("Cancelled"), "delivered_at"].isna().sum(), "of the cancelled have no time (expected)")

with step("c2_08_total"):
    df["order_total"] = df["order_total"].astype("string").str.replace("[$,]", "", regex=True)
    df["order_total"] = pd.to_numeric(df["order_total"], errors="coerce")
    print("missing order_total:", df["order_total"].isna().sum())
    print(df["order_total"].describe().round(2).to_string())

with step("c2_09_impossible"):
    bad = df[(df["delivered_at"] < df["ordered_at"])]
    print("delivered before ordered:", len(bad))
    print(bad[["delivery_id", "ordered_at", "delivered_at"]].head(3).to_string())
    df = df[~(df["delivered_at"] < df["ordered_at"])].reset_index(drop=True)
    print("rows now:", len(df))

# ---- merge zones -----------------------------------------------------------
with step("c2_10_merge"):
    n0 = len(df)
    df = df.merge(zones[["zone_name", "distance_km"]], left_on="zone", right_on="zone_name", how="left").drop(columns="zone_name")
    print("rows before/after merge:", n0, len(df), "| zones unmatched:", df["distance_km"].isna().sum())

# ---- core fields -----------------------------------------------------------
df["minutes_late"] = (df["delivered_at"] - df["promised_by"]).dt.total_seconds() / 60
df["late"] = df["minutes_late"] > LATE_GRACE_MIN
df["week"] = df["ordered_at"].dt.to_period("W-SUN").dt.start_time
df["hour"] = df["ordered_at"].dt.hour

done = df[df["status"] != "Cancelled"].copy()   # we only measure deliveries that happened

with step("c2_11_final_clean"):
    print("clean rows:", len(df), "| measured (not cancelled):", len(done))
    df.to_csv(OUT / "deliveries_clean.csv", index=False)

# =========== 3. ANALYSIS ======================================================
with step("c3_01_overall"):
    print("late rate:", round(done["late"].mean() * 100, 1), "%")
    print("median minutes late:", round(done["minutes_late"].median(), 1))
    print("refunded:", (done["status"] == "Refunded").sum(), "of", len(done))

with step("c3_01b_cancelled_left_in"):
    # mistake: taking the mean over every row, cancelled orders included
    print("all rows:", len(df), "| late rate:", round(df["late"].mean() * 100, 1), "%")
    print("measured deliveries:", len(done), "| late rate:", round(done["late"].mean() * 100, 1), "%")
    print("cancelled orders counted as on time:", int(df["delivered_at"].isna().sum()))

with step("c3_02_weekly"):
    w = done.groupby("week").agg(deliveries=("late", "size"), late_rate=("late", "mean")).round(3)
    w["late_rate"] = (w["late_rate"] * 100).round(1)
    print(w.to_string())

with step("c3_03_zone"):
    z = done.groupby("zone").agg(deliveries=("late", "size"), late_pct=("late", lambda s: round(s.mean() * 100, 1)))
    print(z.sort_values("late_pct").to_string())

with step("c3_04_leaderboard"):
    lb = done.groupby("driver").agg(deliveries=("late", "size"), late_pct=("late", lambda s: round(s.mean() * 100, 1))).sort_values("late_pct")
    print(lb.to_string())

with step("c3_05_driver_zone_mix"):
    mix = pd.crosstab(done["driver"], done["zone"], normalize="index").mul(100).round(0).astype(int)
    print(mix[["Central", "Riverside", "Hillcrest", "Eastgate"]].to_string())

with step("c3_06_within_zone"):
    pv = done.pivot_table(index="driver", columns="zone", values="late", aggfunc="mean").mul(100).round(1)
    cnt = done.pivot_table(index="driver", columns="zone", values="late", aggfunc="size")
    print(pv[["Central", "Riverside", "Hillcrest", "Eastgate"]].to_string())
    print(cnt[["Central", "Riverside", "Hillcrest", "Eastgate"]].to_string())

with step("c3_06b_marco_vs_others"):
    done["is_marco"] = np.where(done["driver"] == "Marco", "Marco", "Everyone else")
    mo = done.groupby(["zone", "is_marco"])["late"].agg(deliveries="size", late_pct=lambda s: round(s.mean() * 100, 1)).unstack()
    print(mo.loc[["Central", "Riverside", "Hillcrest", "Eastgate"]].to_string())

with step("c3_06c_actual_vs_expected"):
    # expected late rate for each driver = the late rate OTHER drivers had in the same zones, weighted by this driver's mix
    g = done.groupby(["driver", "zone"])["late"].agg(n="size", late="sum").reset_index()
    tz = g.groupby("zone")[["n", "late"]].sum()
    g["others_rate"] = [
        (tz.loc[z, "late"] - l) / (tz.loc[z, "n"] - n) for z, l, n in zip(g["zone"], g["late"], g["n"])
    ]
    g["exp_late"] = g["n"] * g["others_rate"]
    ave = g.groupby("driver").agg(deliveries=("n", "sum"), late=("late", "sum"), exp_late=("exp_late", "sum"))
    ave["actual_pct"] = (ave["late"] / ave["deliveries"] * 100).round(1)
    ave["expected_pct"] = (ave["exp_late"] / ave["deliveries"] * 100).round(1)
    ave["gap_pts"] = (ave["actual_pct"] - ave["expected_pct"]).round(1)
    print(ave[["deliveries", "actual_pct", "expected_pct", "gap_pts"]].sort_values("gap_pts").to_string())

with step("c3_07_zone_trend"):
    done["period"] = np.where(done["ordered_at"] < "2026-10-05", "Sep 1 to Oct 4", "Oct 5 to Nov 15")
    t = done.pivot_table(index="zone", columns="period", values="late", aggfunc="mean").mul(100).round(1)
    t.loc["ALL ZONES"] = done.groupby("period")["late"].mean().mul(100).round(1)
    print(t[["Sep 1 to Oct 4", "Oct 5 to Nov 15"]].to_string())
    sh = pd.crosstab(done["period"], done["zone"], normalize="index").mul(100).round(1)
    print(sh.to_string())

with step("c3_08_hour"):
    hh = done.groupby("hour").agg(deliveries=("late", "size"), late_pct=("late", lambda s: round(s.mean() * 100, 1)))
    print(hh.to_string())

with step("c3_09_refund_cost"):
    r = done[done["status"] == "Refunded"]
    print("refunded orders:", len(r), "| value:", round(r["order_total"].sum(), 2))
    print("late and refunded share of late:", round(len(r) / done["late"].sum() * 100, 1), "%")
    print("refunded with a missing order_total:", int(r["order_total"].isna().sum()))
    print(r.groupby("zone").agg(refunds=("late", "size"), value=("order_total", "sum")).round(2).to_string())

