"""Makes the MADE-UP Larkspur Meals practice data (raw, messy) with a fixed seed.

Writes ../data/deliveries_raw.csv and ../data/zones.csv.
Everything here is invented. Nothing is a real company, driver or customer.
The zone effects, the driver effects and the messy rows are put in on purpose,
so the project has something real to find. Run: python make_data.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
DATA.mkdir(exist_ok=True)
import os
import sys

SEED = int(os.environ.get("SEED", 2026))  # SEED/DIAG are only for checking the design across seeds
rng = np.random.default_rng(SEED)

# ---- zones ---------------------------------------------------------------
zones = pd.DataFrame(
    {
        "zone_code": ["CEN", "RIV", "HIL", "EAS"],
        "zone_name": ["Central", "Riverside", "Hillcrest", "Eastgate"],
        "distance_km": [1.8, 4.5, 7.8, 11.0],
        "launch_date": ["2026-09-01", "2026-09-01", "2026-09-01", "2026-10-05"],
    }
)
zones.to_csv(DATA / "zones.csv", index=False)

# ---- who drives where ----------------------------------------------------
drivers = ["Ana", "Ben", "Carla", "Dev", "Elif", "Marco"]
driver_weights = {  # share of each zone's deliveries
    "CEN": [0.25, 0.25, 0.24, 0.14, 0.09, 0.03],
    "RIV": [0.20, 0.20, 0.20, 0.13, 0.19, 0.08],
    "HIL": [0.11, 0.11, 0.11, 0.10, 0.12, 0.45],
    "EAS": [0.03, 0.03, 0.03, 0.03, 0.03, 0.85],
}
# chance of a late delivery: zone base x driver multiplier x dinner-rush bump
zone_base = {"CEN": 0.07, "RIV": 0.13, "HIL": 0.24, "EAS": 0.42}
driver_mult = {"Ana": 1.0, "Ben": 1.0, "Carla": 1.0, "Dev": 1.0, "Elif": 1.0, "Marco": 0.60}

start, end = pd.Timestamp("2026-09-01"), pd.Timestamp("2026-11-15")
rows = []
n = 0
for day in pd.date_range(start, end):
    weekend = day.dayofweek >= 5
    per_day = 30 if not weekend else 42
    per_day = int(per_day * (1 + 0.004 * (day - start).days))
    n_day = rng.poisson(per_day)
    if day < pd.Timestamp("2026-10-05"):
        zshare = [0.43, 0.33, 0.24, 0.0]
    else:
        zshare = [0.34, 0.27, 0.19, 0.20]
    for _ in range(n_day):
        n += 1
        z = rng.choice(["CEN", "RIV", "HIL", "EAS"], p=zshare)
        d = rng.choice(drivers, p=driver_weights[z])
        hour = rng.choice(
            [11, 12, 13, 17, 18, 19, 20, 21, 15],
            p=[0.08, 0.12, 0.07, 0.14, 0.20, 0.20, 0.11, 0.05, 0.03],
        )
        ordered = day + pd.Timedelta(hours=int(hour), minutes=int(rng.integers(0, 60)))
        dist = float(zones.loc[zones.zone_code == z, "distance_km"].iloc[0])
        promise_min = int(5 * round((30 + 2.0 * dist) / 5))
        promised = ordered + pd.Timedelta(minutes=promise_min)
        p_late = zone_base[z] * driver_mult[d] * (1.20 if hour in (18, 19) else 1.0)
        late = rng.random() < min(p_late, 0.95)
        if late:
            over = 11 + rng.gamma(2.0, 7.0)  # minutes past promised, always > 10
            delivered = promised + pd.Timedelta(minutes=float(over))
        else:
            delivered = promised + pd.Timedelta(minutes=float(np.clip(rng.normal(-6, 6), -22, 10)))
        total = float(np.clip(rng.lognormal(3.45, 0.32), 14, 120)) + (3 if z in ("HIL", "EAS") else 0)
        status = "Delivered"
        r = rng.random()
        if r < 0.03:
            status = "Cancelled"
            delivered = pd.NaT
        elif late and (delivered - promised) > pd.Timedelta(minutes=35) and rng.random() < 0.5:
            status = "Refunded"
        rows.append(
            dict(
                delivery_id=f"D-{10000 + n}",
                driver=d,
                zone=zones.loc[zones.zone_code == z, "zone_name"].iloc[0],
                ordered_at=ordered,
                promised_by=promised,
                delivered_at=delivered,
                order_total=round(total, 2),
                status=status,
            )
        )

df = pd.DataFrame(rows)

if os.environ.get("DIAG"):  # quick check of the built-in pattern, then stop (writes nothing new)
    m = df[df.status != "Cancelled"].copy()
    m["late"] = (m.delivered_at - m.promised_by) > pd.Timedelta(minutes=10)
    raw_rate = m.groupby("driver")["late"].mean()
    out = {"seed": SEED, "marco_raw": round(raw_rate["Marco"], 3), "worst_other_raw": round(raw_rate.drop("Marco").max(), 3)}
    for zn in ["Riverside", "Hillcrest", "Eastgate"]:
        s = m[m.zone == zn]
        out[zn[:3] + "_marco"] = round(s[s.driver == "Marco"]["late"].mean(), 3)
        out[zn[:3] + "_others"] = round(s[s.driver != "Marco"]["late"].mean(), 3)
    print(out)
    sys.exit(0)

# ---- make it messy on purpose (what a real export looks like) -------------
raw = df.copy()


def fmt_ts(ts, us):
    if pd.isna(ts):
        return ""
    return ts.strftime("%m/%d/%Y %I:%M %p").lstrip("0") if us else ts.strftime("%Y-%m-%d %H:%M")


# one export from the old system wrote US-style times for about a third of the rows
us_rows = rng.random(len(raw)) < 0.30
for col in ["ordered_at", "promised_by", "delivered_at"]:
    raw[col] = [fmt_ts(t, u) for t, u in zip(raw[col], us_rows)]

# dollar signs on most totals, a few without, a few blank
tot = []
for v in raw["order_total"]:
    r = rng.random()
    tot.append("" if r < 0.012 else (f"${v:,.2f}" if r < 0.85 else f"{v:.2f}"))
raw["order_total"] = tot

# zone and driver spellings
zone_variants = {
    "Eastgate": ["East gate", "eastgate "],
    "Central": ["central", "CENTRAL "],
    "Riverside": ["riverside", "Riverside "],
    "Hillcrest": ["hillcrest", "Hill crest"],
}
raw["zone"] = [
    rng.choice(zone_variants[z]) if rng.random() < 0.06 else z for z in raw["zone"]
]
raw["driver"] = [
    rng.choice([d.lower() + " ", d.upper()]) if rng.random() < 0.04 else d for d in raw["driver"]
]

# test orders from the app team (should not count)
tests = raw.sample(12, random_state=5).copy()
tests["delivery_id"] = [f"TEST-{i}" for i in range(1, 13)]
tests["driver"] = "TEST"
tests["order_total"] = "$0.00"
raw = pd.concat([raw, tests], ignore_index=True)

# a scanner double-send: 35 exact duplicate rows
dups = raw.sample(35, random_state=11)
raw = pd.concat([raw, dups], ignore_index=True)

# a phone clock reset: 8 rows delivered BEFORE they were ordered
bad = raw[(raw.status == "Delivered") & (~raw.delivery_id.str.startswith("TEST"))].sample(8, random_state=3).index
for i in bad:
    raw.loc[i, "delivered_at"] = raw.loc[i, "ordered_at"].replace("2026", "2025")  # same time, a year early

raw = raw.sample(frac=1, random_state=9).reset_index(drop=True)
raw = raw.rename(
    columns={
        "delivery_id": "Delivery ID",
        "driver": "Driver",
        "zone": "Zone",
        "ordered_at": "Ordered At",
        "promised_by": "Promised By",
        "delivered_at": "Delivered At",
        "order_total": "Order Total",
        "status": "Status",
    }
)
raw.to_csv(DATA / "deliveries_raw.csv", index=False)
print("rows written:", len(raw), "| clean rows before mess:", len(df))
