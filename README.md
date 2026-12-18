# Portfolio risk | When does diversification weaken?

I held individual asset volatility constant and changed only the correlation assumption. In this simulation, moving from −0.5 to +0.9 raised annualized portfolio volatility from **9.75% to 13.43%**. The average one-day loss in the worst tail rose by **C$48.97** on C$10,000.

![Simulated VaR and expected shortfall under four correlation assumptions](tail-risk.svg)

## Run the experiment
Python 3.10+ · standard library only

```sh
python risk.py
python risk.py --weight 0.8 --capital 25000 --confidence 0.99
python risk.py --csv example.csv
python -m unittest
```

[Model](risk.py) · [Checks](test_risk.py) · [Five fictional rows for testing CSV input](example.csv)

## Replication notes
- 2,520 simulated days per scenario, seed 42, zero drift, annual volatility assumptions of 18% for stocks and 7% for bonds. Each scenario uses the same underlying Gaussian draws. The chart shows default results.
- Portfolio weights reset daily. Volatility uses sample covariance and 252 trading days. Drawdown measures the largest compounded decline from a running peak.
- Value at risk uses the nearest-rank loss quantile. Expected shortfall averages the ordered losses from that rank through the worst one, including the cutoff observation. Positive values denote losses. These are one-day amounts.
- For real observations, supply aligned daily simple returns in decimal units and one currency, sorted by ISO date. A 1% return is 0.01. The example is only a format check.

## Limits
This is a controlled sensitivity exercise. Independent normal draws exclude fat tails, volatility clustering and changing regimes. Trading costs and taxes are omitted. The simulated historical path is not a market forecast. Short input samples make tail estimates unstable.
