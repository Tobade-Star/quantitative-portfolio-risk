"""Two-asset risk lab. Daily simple returns as decimals, losses as positive amounts."""
import argparse
import csv
import math
import random
import statistics as stats
from datetime import date


def sample(rho, days=2520, seed=42):
    """Synthetic daily stock and bond returns with fixed volatility assumptions."""
    if not -1 <= rho <= 1:
        raise ValueError("Correlation must be between -1 and 1")
    rng = random.Random(seed)
    rows = []
    for _ in range(days):
        x, y = rng.gauss(0, 1), rng.gauss(0, 1)
        z = rho*x + math.sqrt(1-rho*rho)*y
        rows.append((0.18*x/math.sqrt(252), 0.07*z/math.sqrt(252)))
    return rows


def read_csv(path):
    rows = []
    previous = None
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            day = date.fromisoformat(row["date"])
            if previous and day <= previous:
                raise ValueError("Dates must be unique and increasing")
            rows.append((float(row["equity"]), float(row["bonds"])))
            previous = day
    return rows


def measure(rows, weight=0.6, capital=10000, confidence=0.95):
    if len(rows) < 2 or not 0 <= weight <= 1 or not 0 < confidence < 1:
        raise ValueError("Check sample size, equity weight and confidence")
    if not math.isfinite(capital) or capital <= 0:
        raise ValueError("Capital must be positive and finite")
    if any(not math.isfinite(x) or x < -1 for pair in rows for x in pair):
        raise ValueError("Invalid return")
    a, b = zip(*rows)
    cov = stats.covariance(a, b)
    variance = (weight**2 * stats.variance(a) + (1-weight)**2 * stats.variance(b)
                + 2*weight*(1-weight)*cov)
    returns = [weight*x + (1-weight)*y for x, y in rows]
    wealth = peak = 1.0
    drawdown = 0.0
    for r in returns:
        wealth *= 1 + r
        peak = max(peak, wealth)
        drawdown = max(drawdown, 1-wealth/peak)
    losses = sorted(-r*capital for r in returns)
    tail = losses[math.ceil(confidence*len(losses))-1:]
    return dict(volatility=math.sqrt(252*max(variance, 0)), var=tail[0],
                expected_shortfall=stats.mean(tail), max_drawdown=drawdown)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--csv", help="date,equity,bonds in ascending date order")
    p.add_argument("--weight", type=float, default=0.6)
    p.add_argument("--capital", type=float, default=10000)
    p.add_argument("--confidence", type=float, default=0.95)
    args = p.parse_args()
    print(f"Equity {args.weight:.0%} | CAD {args.capital:,.2f} | one-day {args.confidence:.1%} risk")
    print("Scenario          Ann.Vol      VaR      ES    Max DD")
    cases = [("User CSV", read_csv(args.csv))] if args.csv else [
        (f"Simulated {r:+.1f}", sample(r)) for r in (-0.5, 0, 0.5, 0.9)]
    for name, rows in cases:
        m = measure(rows, args.weight, args.capital, args.confidence)
        print(f"{name:17} {m['volatility']:7.2%} {m['var']:8.2f} "
              f"{m['expected_shortfall']:7.2f} {m['max_drawdown']:8.2%}")


if __name__ == "__main__":
    main()
