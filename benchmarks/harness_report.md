# barehand harness comparison

| variant | solve rate | mean score | mean cost | tokens | turns | ctx peak |
|---|---|---|---|---|---|---|
| `no_editable_history` | 0.90 | 0.928 | $0.00460 | 1212 | 3.0 | 723 |
| `minimal` | 0.90 | 0.928 | $0.00462 | 1222 | 3.0 | 734 |
| `fixed_timeout` | 0.90 | 0.928 | $0.00467 | 1238 | 3.0 | 734 |
| `menu10` | 0.90 | 0.928 | $0.00475 | 1261 | 3.0 | 748 |
| `no_meter` | 0.90 | 0.928 | $0.00511 | 1371 | 3.0 | 856 |
| `preset` | 0.83 | 0.887 | $0.00669 | 1910 | 3.0 | 1146 |

## Deltas vs `minimal`

| variant | score | cost | tokens | turns |
|---|---|---|---|---|
| `fixed_timeout` | +0.000 | +1.0% | +1.3% | +0.0 |
| `menu10` | +0.000 | +2.6% | +3.2% | +0.0 |
| `no_editable_history` | +0.000 | -0.6% | -0.8% | +0.0 |
| `no_meter` | +0.000 | +10.4% | +12.2% | +0.0 |
| `preset` | -0.042 | +44.7% | +56.3% | +0.0 |

## Caveat

The model is the deterministic `mock` provider: its success probability is a modelled function of harness properties, so these numbers demonstrate the *mechanism*, not the ranking of any real model. Token counts are the real assembled context; prices are list prices, so the cost column is a faithful projection of a real loop with this harness.

## Projection at 1000 runs

| variant | cost | solved |
|---|---|---|
| `no_editable_history` | $4.60 | 900 |
| `minimal` | $4.62 | 900 |
| `fixed_timeout` | $4.67 | 900 |
| `menu10` | $4.75 | 900 |
| `no_meter` | $5.11 | 900 |
| `preset` | $6.69 | 833 |
