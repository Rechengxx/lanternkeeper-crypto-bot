# LanternKeeper

Steady low-volatility trend bot for make.fun x predicted.gg crypto-week-02.
Paper trading only. Strategy: EMA48/EMA200 trend filter, long-or-flat,
per-asset cap 12% of equity, volatility brake, hourly rebalance.
Scoring MPPM(gamma=10) penalises variance, so position size stays small.

Run: CT_API_KEY=... RACE_COMMIT8=<commit8> TRACK=crypto python3 bot.py
