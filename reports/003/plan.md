# Spot-only comparison plan

The instrument is NSE Nifty 50 spot. No derivative data, premium assumptions, brokerage or ₹ profit enter this study. The user's ₹60 per round trip applies to one options lot and cannot be translated directly to index R. Each trade uses a hypothetical one unit of initial price risk. The two-point deduction is only a sensitivity test.

Freeze the six selections in frozen.json before running the index replay for 2025–2026. The overlapping history has been used in other studies. This is a chronological check, not a blind experiment.

1. Use 2019–2024. Require 60 trades, five each year and at least 15 in the last two development years combined. Rank each family by average annual R minus one population standard deviation of annual R. Separately keep the highest total R setting for each family, suffix _total. Report all outcomes even when the rules coincide.
2. The primary mix **pair** takes the first of the failed and confirmed breakouts each day, prioritising the failed break on a tie. **pair_total** applies this to the total-R picks. **all** adds range trades to the primary mix, last for ties. Each mix has at most one entry per day. Count unique dates with at least one candidate box and separately count trades.
3. Report the yearly and monthly trades, wins, losses, trade streaks, realized payoff, intended reward per risk, total R, spot points, drawdown, activity, profit factor and uncertainty. Inspect a one-minute delay for directional trades, a two-point deduction and removal of the best trade. Bootstrap calendar months using circular three-month blocks. Do not reselect parameters from validation results.
4. Inspect earliest win and loss for every stability pick. Compare detection styles, push filters, session carry, time of day, stop and target. Label findings based on the entire period as exploratory. Keep the results reproducible and publish only derived research.
