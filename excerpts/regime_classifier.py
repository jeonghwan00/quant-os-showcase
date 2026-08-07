# Excerpt: app/strategy_platform/regime.py (private Quant OS repo)
#
# The runtime regime classifier that gates allocation. Deliberately simple and
# price-based (MA200 + trailing-vol percentile): every input is auditable and
# the rules version is stamped on every decision. Its known limitation — it
# lagged the Feb 2026 oil-shock selloff by ~3 weeks — is documented and drove
# a separate preregistered crisis-indicator study rather than an ad-hoc patch.


def classify_regime(benchmark_bars: pd.DataFrame, *, as_of: pd.Timestamp | None = None) -> RegimeState:
    if benchmark_bars is None or benchmark_bars.empty:
        return RegimeState("INSUFFICIENT_DATA", REGIME_RULES_VERSION, {"reason": "no_benchmark_bars"})
    frame = benchmark_bars.copy()
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    frame = frame.sort_values("timestamp")
    if as_of is not None:
        frame = frame.loc[frame["timestamp"] <= as_of]
    close = frame["close"].astype(float).reset_index(drop=True)
    if len(close) < MIN_BARS:
        return RegimeState("INSUFFICIENT_DATA", REGIME_RULES_VERSION,
                           {"reason": "insufficient_history", "bars": int(len(close))})

    price = float(close.iloc[-1])
    ma200 = float(close.rolling(200).mean().iloc[-1])
    r60 = float(close.iloc[-1] / close.iloc[-61] - 1.0)
    ret = close.pct_change()
    vol20 = ret.rolling(20).std() * np.sqrt(252)
    vol_history = vol20.dropna()
    current_vol = float(vol_history.iloc[-1])
    vol_pct = float((vol_history <= current_vol).mean())  # percentile within trailing history only

    inputs = {"price": price, "ma200": ma200, "above_ma200": price > ma200,
              "return_60d": r60, "realized_vol_20d": current_vol,
              "vol_percentile_trailing": vol_pct}
    if price < ma200 or (vol_pct > 0.90 and r60 < 0):
        return RegimeState("RISK_OFF", REGIME_RULES_VERSION, inputs)
    if price > ma200 and r60 > 0 and vol_pct < 0.80:
        return RegimeState("RISK_ON", REGIME_RULES_VERSION, inputs)
    return RegimeState("NEUTRAL", REGIME_RULES_VERSION, inputs)
