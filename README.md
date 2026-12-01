# Larkspur Meals: are deliveries getting later, and where?

A complete data analytics project in Python, from a messy export to a finding you can defend. It goes with the video "Data Analytics Project in Python | End-to-End for Your Portfolio" on the @dataguy_help YouTube channel: https://www.youtube.com/@Dataguy_help

**Practice data.** Larkspur Meals is a made-up company. Every delivery, driver and amount in this repo is invented.

## The question

Customers say deliveries feel late. Are they getting later, and where? A manager also asked who the weakest driver is.

I defined a delivery as **late when it arrives more than 10 minutes after the promised time**. Cancelled orders have no arrival time, so they are left out of the late rate.

## Data

| File | What it is |
|---|---|
| `data/deliveries_raw.csv` | 2,827 raw rows, one per delivery: driver, zone, ordered, promised and delivered times, order total, status |
| `data/zones.csv` | 4 delivery zones with their distance from the kitchen |

The raw file is messy on purpose: two time formats, inconsistent zone and driver spellings, `$` signs in the totals, exact duplicates, test orders, and rows delivered before they were ordered.

## What I did

1. **Cleaned the data.** Parsed both time formats explicitly, fixed the spellings, removed 35 exact duplicates, 12 test orders and 8 rows delivered before they were ordered (2,827 rows down to 2,772), merged the zone table (row count checked before and after) and left 25 blank order totals blank because the analysis doesn't use them.
2. **Measured lateness** on the 2,685 deliveries that were not cancelled.
3. **Compared** zones, drivers and the period before and after the Eastgate zone launched on 2026-10-05.
4. **Checked the driver leaderboard inside each zone** before drawing any conclusion about a person.
5. **Charted** the results with matplotlib.

## Findings

- **13.5%** of deliveries were late overall. The typical delivery arrived 6 minutes early.
- Zones differ a lot: Central 6.3%, Riverside 13.0%, Hillcrest 18.8%, Eastgate 28.3%.
- The overall late rate rose from 12.3% to 14.3% after Eastgate launched, but the older zones stayed roughly flat (Central 6.1% to 6.5%, Riverside 13.5% to 12.6%, Hillcrest 20.2% to 17.5%). The rise comes from adding a far zone.
- The driver leaderboard puts Marco last (17.4% late, against 10.9% to 14.5% for the others). Marco drives mostly Hillcrest and Eastgate. Inside Riverside, Hillcrest and Eastgate he was late less often than everyone else combined, and about 12 percentage points better than expected for the zones he drives.

![Marco vs everyone else, zone by zone](charts/chart3_marco_vs_others.png)

## What I would not conclude

- That Marco is the best driver. In Central he had only 39 deliveries (7.7% late against 6.2% for everyone else), and in Eastgate the comparison group is only 46 deliveries. Three zones and small groups can't prove it.
- That the leaderboard should be thrown away. It should be read inside each zone.
- Anything about real delivery companies. This is practice data.

## Next questions

Are the promised times for Eastgate realistic? Which hours are hardest inside each zone? Does a longer promised time change the late rate?

## Run it yourself

Tested with Python 3.13.5, pandas 3.1.1 and matplotlib 3.11.2 on Windows.

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python code\run_project.py
```

This rebuilds `outputs/` (one text file per step, plus `deliveries_clean.csv`) and `charts/`.

## Try it yourself first

The `practice/` folder has the raw data, a `starter.py` with the steps as TODO comments, and `answer_check.md` with the key numbers so you can check your work.

## Folder guide

```
larkspur-delivery-analysis/
  README.md
  requirements.txt
  data/        raw data (deliveries_raw.csv, zones.csv)
  code/        make_data.py, run_steps.py, make_charts.py, run_project.py
               (make_data.py is how the practice data was generated)
  outputs/     results of every step, and the cleaned file
  charts/      the charts used in the video
  practice/    starter.py, a copy of the data, answer_check.md
```

## Tools

Python, pandas, matplotlib.
