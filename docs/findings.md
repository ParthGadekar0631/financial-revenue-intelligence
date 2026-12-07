# December close findings

Scope is the fictional seed-42 retailer, in USD, through December 31, 2025.

**West/Web missed its December revenue budget by $9,291.81 (50.73%).** Even before deductions, $11,689.90 of gross sales was $6,626.58 below the $18,316.48 net revenue target. Discounts of $2,291.27 and refunds of $373.96 explain the remainder of the bridge. Sales should examine units and the assumptions behind the gross-sales gap before changing discounts. Only a net budget is available, so the bridge cannot establish how much discounting exceeded plan. [Exception export](../outputs/dec2025_west_web_exception.csv)

**Web had the highest returned-unit share and lowest gross margin across the two-year period.** Web returned 8.71 units per 100 units sold, against 3.05 for Store and 2.71 for Partner. Its gross margin was 33.12%, against 34.42% for Store. The sales director should trace Web returns by SKU and examine discounting alongside resalable cost recovery. These are posting-period ratios, and the comparison alone cannot establish causality. [Channel results](../outputs/analysis_seed42/drivers_channel_id.csv)

**The two January baselines differ by $50,916.76.** On July–December 2025 actual net revenue, the trailing mean had 11.37% WAPE and $13,723.51 MAE versus 13.21% and $15,945.43 for seasonal-naive. After the holiday quarter, the trailing mean projects $134,878.54 versus $83,961.78 from the previous January. Finance should carry both scenarios into planning and track the next realized error. The six-month holdout contains no January. [Holdout scores](../outputs/analysis_seed42/forecast_scores.csv) · [Monthly predictions](../outputs/analysis_seed42/forecast_predictions.csv)

When all six predictions are issued at the June close, the trailing mean scores $15,812.41 MAE and 13.10% WAPE, close to seasonal-naive at $15,945.43 and 13.21%. The larger rolling advantage depends on updating predictions monthly. [Fixed-origin results](../outputs/analysis_seed42/fixed_holdout_scores.csv)
