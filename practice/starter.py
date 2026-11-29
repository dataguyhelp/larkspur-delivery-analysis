"""Larkspur Meals delivery project: starter file (all data is made up).

Business question: are deliveries getting later, and where? Fill in each TODO.
Keep this file next to deliveries_raw.csv and zones.csv. Python 3 and pandas needed.
Compare your numbers with answer_check.md when you finish.
"""
import pandas as pd

# ---- 1. LOAD ----------------------------------------------------------------
df = pd.read_csv("deliveries_raw.csv")
zones = pd.read_csv("zones.csv")
# TODO: print the shape, then df.info(). Which columns are text that should not be?

# ---- 2. CLEAN ---------------------------------------------------------------
# TODO: make the column names lowercase with underscores
# TODO: fix the Zone and Driver spellings (look at .unique() first)
# TODO: drop exact duplicate rows, then drop the TEST orders. Count what you removed.
# TODO: the three time columns come in TWO formats. Parse them without guessing.
# TODO: Order Total has "$" signs. Turn it into numbers. Decide what to do with blanks.
# TODO: find deliveries that arrive BEFORE they were ordered. Remove them and say why.
# TODO: merge zones onto df (check the row count did not change)

# ---- 3. DEFINE "LATE" -------------------------------------------------------
# A delivery is late when it arrives more than 10 minutes after the promised time.
# TODO: minutes_late = delivered_at - promised_by, in minutes. late = minutes_late > 10
# TODO: cancelled orders have no delivery time. Leave them out of the late rate.

# ---- 4. ANALYSE -------------------------------------------------------------
# TODO: overall late rate
# TODO: late rate by week (is it getting worse?)
# TODO: late rate by zone
# TODO: late rate by driver. Who looks worst? Before you decide, check each driver
#       against everyone else INSIDE THE SAME ZONE.
# TODO: late rate before and after the Eastgate zone launched on 2026-10-05, per zone

# ---- 5. CHART ---------------------------------------------------------------
# TODO: one chart that shows the main finding. Put the finding in the title.

# ---- 6. WRITE UP ------------------------------------------------------------
# TODO: three sentences for a manager: what you found, what you would not conclude,
#       what you would check next.
