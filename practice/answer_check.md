# Check your numbers (Larkspur Meals delivery project)

All data is made up. Tested with Python 3.13.5 and pandas 3.1.1. Late means delivered more than 10 minutes after the promised time. Cancelled orders are left out of the late rate.

## After cleaning
- Raw file: 2,827 rows. 35 exact duplicates removed, then 12 TEST orders removed: 2,780 rows.
- 8 rows delivered before they were ordered removed: 2,772 rows.
- 87 of those are cancelled (no delivery time, expected). That leaves 2,685 deliveries to measure.
- 25 order totals are blank. Leave them blank.

## Analysis
- Overall late rate: 13.5%.
- Late rate by zone: Central 6.3%, Riverside 13.0%, Hillcrest 18.8%, Eastgate 28.3%.
- Late rate by driver, all zones together: Carla 10.9%, Ben 11.9%, Dev 11.9%, Elif 11.9%, Ana 14.5%, Marco 17.4%.
- Before and after the Eastgate launch (Oct 5), all zones: 12.3% to 14.3%.

## The check that changes the story
- Marco vs everyone else, inside each zone:
  - Central 7.7% (39 deliveries) vs 6.2%
  - Riverside 7.9% (76) vs 13.5%
  - Hillcrest 15.5% (284) vs 21.7%
  - Eastgate 24.5% (233) vs 47.8% (only 46 deliveries)
- If your numbers differ by a little, check how you parsed the time columns and which rows you removed.
