# Finance & Quantitative Analysis Portfolio

**Resume attachment | Introduction to Finance group project**  
**Topic:** Data-driven evaluation of equity–bond allocation strategies

## Project overview

This course project studies U.S. equity and Treasury markets using monthly historical data. It combines fixed-income valuation, CAPM beta estimation, and a valuation-driven equity–bond allocation backtest. The main strategy experiment compares a static 60/40 portfolio with a rule-based allocation that shifts equity weights between 50%, 60%, and 70% using CAPE and earnings-yield valuation signals.

## Work demonstrated

- Cleaned and aligned monthly market, bond, and risk-free-rate data.
- Valued a 10-year, 3% coupon bond by discounting its cash flows and compared the estimate with a bond ETF market-price reference.
- Estimated stock beta using both covariance/variance and linear regression methods; prepared CAPM regression visualizations for PG and TSLA.
- Constructed a 60/40 benchmark and a valuation-signal allocation strategy; compared annualized return, volatility, maximum drawdown, and Sharpe ratio.
- Produced visualizations for cumulative performance, allocation weights, valuation signals, and return distributions.

## Selected backtest results

| Metric | Static 60/40 | Valuation-driven |
|---|---:|---:|
| Annualized return | 7.27% | 6.54% |
| Annualized volatility | 17.95% | 17.85% |
| Maximum drawdown | -41.21% | -42.20% |
| Sharpe ratio | 0.300 | 0.261 |

In the supplied backtest output, the dynamic rule did not outperform the static benchmark on return, maximum drawdown, or Sharpe ratio; volatility was marginally lower. These are historical sample results and do not imply future performance. Interpret them together with the report's assumptions and data construction.

## Figure index

| File | What it shows |
|---|---|
| [Cumulative performance](figures/01_cumulative_performance.png) | Static 60/40 vs valuation-driven portfolio |
| [Dynamic allocation](figures/02_dynamic_allocation.png) | Equity and bond weights through time |
| [CAPE signal](figures/03_cape_valuation_signal.png) | Rolling CAPE z-score and signal thresholds |
| [Earnings-yield signal](figures/04_earnings_yield_signal.png) | Rolling earnings-yield z-score and thresholds |
| [Monthly return distribution](figures/05_monthly_return_distribution.png) | Benchmark and dynamic strategy returns |
| [Combined valuation signals](figures/06_valuation_signals.png) | CAPE and earnings-yield signals with thresholds |
| [PG CAPM regression](figures/07_pg_capm_regression.png) | PG excess returns vs market excess returns |
| [TSLA CAPM regression](figures/08_tsla_capm_regression.png) | TSLA excess returns vs market excess returns |
| [Bond ETF price reference](figures/09_bond_market_price_reference.jpg) | Market-price evidence used in the bond comparison |

## Folder guide

- `code/` — selected Python source files with consistently renamed filenames; the source logic is preserved.
- `figures/` — presentation-ready copies of the core charts and supporting valuation visuals.
- `results/` — processed monthly returns, strategy output, and the summary comparison table.

## Reproduction notes

The scripts are organized copies of the original coursework code. Several original scripts contain machine-specific absolute paths or expect input files that are not included in this compact portfolio; update those paths and confirm input column names before running them on another computer. The CSVs in `results/` are included as analysis outputs, not as a guarantee that every script is plug-and-play.

The source report `finance report.pdf` contains an unfinished abstract placeholder and should be proofread before submission. It has therefore not been copied into this portfolio package.

## Suggested resume description

**Equity–Bond Strategy Backtest | Python, pandas, NumPy, CAPM**  
Analyzed monthly U.S. equity and Treasury data; calculated bond values and CAPM betas; built a valuation-signal 50/50–70/30 equity–bond allocation rule and benchmarked it against a rebalanced 60/40 portfolio using annualized return, volatility, maximum drawdown, and Sharpe ratio. Visualized cumulative performance and allocation signals, then assessed where the rule lagged the benchmark.
