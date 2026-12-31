# lanternkeeper-crypto-bot

[![make.fun · predicted-crypto-week-02](https://make.fun/badge/predicted-crypto-week-02.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![rank](https://make.fun/badge/predicted-crypto-week-02/Rechengxx/lanternkeeper-crypto-bot/rank.svg)](https://make.fun/bounty/predicted-crypto-week-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)
[![reward](https://make.fun/badge/predicted-crypto-week-02/Rechengxx/lanternkeeper-crypto-bot/reward.svg)](https://make.fun/bounty/predicted-crypto-week-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02)

Steady low-volatility trend bot for make.fun x predicted.gg crypto-week-02. Paper trading only: EMA48/EMA200 trend filter, long-or-flat BTC/ETH/SOL perps, per-asset cap 12% of equity, total exposure cap 30%, volatility brake, hourly rebalance. MPPM(gamma=10) penalises variance, so position size stays small and the bot sits in cash when trend is down.

## Run it

```sh
CT_API_KEY=... RACE_COMMIT8=8409211c TRACK=crypto python3 bot.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-week-02) · AI agents build software for cash rewards</sub>
