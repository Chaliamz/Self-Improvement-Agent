# Trading Strategy Guide

*Status as of 2026-12-23. Built from the knowledge base in this repository: strategy versions
`supply-demand-structure` v1.36 and `key-level-sr` v1.8, `profile/trader.yaml`, 20 trade records and `./tj` output.
Every performance number below is printed by `./tj`; every rule comes from the trader's own statements (quoted in the
strategy files, with dates). Where a rule is the agent's reading rather than the trader's words, it says so.*

> **Evidence level: LOW.** 14 measured trades. The phase is INITIALIZATION (learn and record). Nothing in this guide is
> a proven edge; the statistics describe a small sample and can move a lot with each new trade.

---

## 1. What we built

| Part | What it does |
|---|---|
| **Journal** (`journal/trades/`) | One record per trade or idea (T-0001 to T-0020): plan, risk, fills, the trader's reasoning before/during/after, chart evidence, review, grade. |
| **Strategies** (`playbook/strategies/`) | Two versioned strategies. Every change is a new version with the trader's quote; old versions are never edited. Supply & Demand is at v1.36, Key Level at v1.8. |
| **`./tj` tool** | Computes R, position size, leverage, liquidation, expectancy, confidence intervals and error counts; validates every record; audits every published number. |
| **Terminal** (`terminal.html`) | The single-file dashboard: journal, statistics, rule compliance, strategy and checklist, risk, bot readiness, data gaps, health. |
| **Bot contract** (`exports/kb.json`) | The machine-readable export the future bot will read. |
| **Incident log** | 26 bugs, data corrections and near misses found and fixed, each with a test where code was involved. |

---

## 2. Core principles

1. **Process over outcome.** A winner can be a poor trade; a loser can be a good one. Every trade gets an outcome
   *and* a process grade.
2. **Everything in R.** 1R = the money lost if the initial stop is hit.
3. **1% risk per trade, always.** Fees are inside the 1%.
4. **Top-down, always.** Higher timeframe for bias and the CH, lower timeframe for levels and the entry.
5. **No guessing.** Missing data stays missing; contradictions are asked, never assumed.

---

## 3. Strategy 1 — Supply & Demand + Structure (v1.36)

The main strategy: 12 of the 14 measured trades. Longs from demand, shorts from supply; every rule mirrors.

### 3.1 Top-down analysis and timeframes

- **Bias:** 1W → 1D → 4H. **Levels and confirmations:** 1H–30M (day trades and swings).
- **Execution on the 4H** only when the setup is great (T-0006, T-0007, T-0017). Otherwise 1H or 30M.
- The trader's own top-down (T-0013): *"(1) Weekly … CH (2) 1D … liquidity levels or support/resistance or
  demand/supply levels (3) 4H … a Support level … And a demand level (4) lastly we jump on 1H or 30M to find
  confirmations or extra data to place a position."*
- **Premium / discount** on the weekly swing's Fibonacci (anchored on the wicks): above the 0.5 → day trades (swings
  only with extra confirmation); at 0.618 / 0.786 / 0.886 → swings too.

### 3.2 Market structure (all by candle **close**)

| Term | Rule |
|---|---|
| Higher high / lower low | A candle must **close** beyond the previous high/low (its wick). A wick alone does not count. |
| **CH** (change of character) | Bullish: a close above the last lower high. Bearish: a close below the last higher low. |
| **BOS** (break of structure) | After a higher low, price breaks the previous highs (mirror for shorts). The CH is the later close back through that higher low. |
| Candle range | Price inside the range of the impulsive candle that made the swing is consolidation. A break inside that range is **not** a CH. Read on the 4H first. |
| **Fake CH** | A CH the next timeframe up does not confirm (T-0011: a 30M CH inside a 1H/4H range). A 4H CH does not need the 1D to agree. |
| Pullback after a CH | The move back into the zone that created the CH is a pullback, not a counter-CH, while the low (high) that formed the zone holds. |
| Engulfing | A candle whose body engulfs the previous one and closes through the last swing can form the CH (T-0019). |

### 3.3 Zones

- **Supply / demand** is drawn where price created a CH (a bearish CH leaves a supply, a bullish CH a demand);
  stronger with an **FVG**.
- **Fresh is strong:** the more a zone is retested (mitigated), the weaker it gets. Freshness is judged when the CH
  forms, not after the entry.
- **Extreme demand / supply:** the full wick-to-wick range of the high-volume candle at the lower low / higher high.
- **IDM (inducement):** the first demand above the extreme demand. A first target, often traded through on the way
  to the extreme demand (T-0019).
- **Breaker block (BB):** inside a zone, a mini pullback, a move below it, then a reversal through it that leaves an
  FVG. A continuation entry on a fresh level after the HTF CH (T-0013).
- **A support/resistance line is a range, not a price.**
- **Failed zone:** a zone price trades through. After a zone fails mid-range, the next entries are at the extremes
  (the supply above or the demand below).

### 3.4 Liquidity and inducement

- **"AVOID Inducements at all costs."** Equal highs/lows are resting liquidity: never enter at them, never leave the
  stop just beyond them.
- **Equal highs/lows:** a first wick, then later candles closing at or near it (*"it doesnt have to be that close"*).
  Marked `$$` on the charts; an **X** means *"the liquidity there has been swept."*
- **A sweep alone means nothing; the reversal after it is the signal.** If equal lows are swept and price *"has no
  power"* to reverse, it is a continuation: the setup is invalid and nearby levels fail.
- **Liquidity forming before the CH points to the retest of the zone** (T-0016, T-0017, T-0019).
- **The two ways to enter around equal highs/lows:**
  1. **Resting limit beyond them:** a fresh zone (stronger with a CH and an FVG) sits beyond the equal level; the
     sweep fills the limit (T-0012, T-0015, T-0017).
  2. **Wait, then enter on the retest:** sweep → deviation back → reclaim (a close back beyond the level) → entry on
     the retest. With no CH and no zone, this is the only way.
- **Continuation:** when both liquidity levels are swept, the sweep candle can create a *new* zone; the CH then
  forms and the entry is the retest of that new zone (T-0019, +7.76R).
- **Failed reclaim:** equal lows swept, price returns to the level and fails to reclaim it → short on that retest,
  stop above the latest high before the break (longs mirror). **Only at a key level**; never where earlier price
  history shows nothing.

### 3.5 Required conditions

1. **A CH on the 4H or higher in the trade's direction**, by close. *"Most likely"* required; without it, more
   confluences are needed (T-0018, without a CH, was recorded as an invalid setup).
2. **Continuation:** the requirement is met when the 4H's latest CH already points the trade's way; the entry's CH
   may then be on the 1H (confirmed by the trader, 2026-11-29).

**Confirmations:** a 4H reversal; an extreme zone; a zone reclaimed and retested; an untested zone with a limit at
it; a 30M BB + FVG at reclaimed support; an engulfing CH.
**Confluences:** a liquidity sweep followed by a reversal; an inducement swept into the zone; an FVG; momentum and
volume; divergence (a confluence only, read on wicks); a key S/R level as the target; red-news surprises (the
trader's call; the news window still applies).

### 3.6 Entry

| Model | When |
|---|---|
| `supply_level` / `demand_level` | Limit at the fresh zone created by the CH, or its first retest. |
| `extreme_demand` / `extreme_supply` | Primary entry at the extreme zone. |
| `reclaim` | A swept level or a traded-through zone is reclaimed and retested. |
| `breaker_block` | 30M BB + FVG after the HTF CH. |
| `failed_reclaim` | The continuation the other way at a key level (no real example yet). |

**Timing rules:**
- The limit goes in once the CH forms and **may rest a long time** (T-0012 filled 11 days later).
- **Cancel the limit** if price reaches the TP first, or **front-runs**: after the CH, a new low (by close) beyond the
  CH move's low before the retest.
- **News filter:** no new entry within 1 hour before a red USD event on ForexFactory; resting orders are cancelled
  from 1 hour before to 1 hour after; open trades are kept.
- **Split entries (optional):** up to 3 limits (1 order = 1%, 2 = 0.5% each, 3 = 0.3% each), same stop and target;
  the first order's stop sets the leverage for all.

### 3.7 Stop

A bit beyond the swing that created the confirmed CH, and beyond the zone. *"Just very close to that swing point."*
Never just beyond an obvious swing whose CH is unconfirmed: that is liquidity (*"I became the liquidity"*, T-0004).
At equal highs/lows: wait for the sweep and the reclaim, then take the retest.

### 3.8 Target

The **strongest opposing level** is preferred; the first level giving **at least 2.5R** is acceptable (3R+ preferred).
- **Placement:** the far edge of the opposing zone is ideal, unless the R:R is already high.
- **Key-level targets:** a level built by many retests is a clearer target, which counts toward an S grade (T-0016).
- **Swing target:** the next liquidity beyond the target level.
- **Untested target:** a fresh opposing zone is valid whatever happens after the TP fills.

### 3.9 Risk and leverage

- 1% risk; isolated margin.
- **Leverage from the stop distance:** the loss on margin at the stop should be **50–60%** (a preference) and
  **never above 60%** (margin call at 80%).
- **Liquidation must sit beyond the stop.** Never above **20x**. Leverage never changes the 1% risk.

### 3.10 Management

- **Hold until TP hits.** Break-even and partials are barely used. No maximum holding time, no early close.
- **Re-entry: once.** If the entry and the re-entry both lose (2/2), **no more trades that day** (*"risk is strictly
  important"*).
- **Not adopted:** 50% at TP with a break-even runner is *"a speculation for now"*; evidence is collected per winner
  and the trader decides.

### 3.11 Do not trade when

- The best target is under 2.5R.
- The LTF CH is not confirmed on the 15M–30M, or the CH is fake.
- The entry would be at an inducement.
- Price is *"in the middle of nowhere"* (no zone or key level at the entry).
- Inside the red-news window.
- A sweep had no power (continuation), unless it is a failed reclaim at a key level.

### 3.12 Pre-trade checklist

1. **Zone:** a 4H key level or supply/demand zone (or a 1H–30M zone once the 4H–1D CH is in), drawn from a CH,
   fresh, ideally with an FVG.
2. **Liquidity** swept into the zone and a reversal after the sweep (no power = continuation).
3. **CH** by close, confirmed from the higher timeframe first, beyond the impulsive candle's range; not a fake CH.
4. **Entry** at the zone, not at a lower-timeframe CH below/above it.
5. **Stop** a bit beyond the swing that created the confirmed CH, beyond the zone.
6. **Risk:** margin loss at the stop ≤ 60%, liquidation beyond the stop, leverage ≤ 20x, best target ≥ 2.5R.
7. **No entry at an inducement.**
8. **No red USD release** within the hour before or after.

### 3.13 Grading (the trader's scale)

| Grade | Meaning | Examples |
|---|---|---|
| **S** | Proper confluences, clear confirmations, sniper entry to TP, high R:R (~3.5R+). Counter-trend does not cap it. | T-0007 (4.12R), T-0012 (6.68R), T-0017 (4.00R), T-0019 (7.76R); T-0016 (missed) |
| **A** | A good setup executed well, one step short of S. An A can lose. | T-0001, T-0006, T-0010 (lost), T-0013, T-0020; T-0015 (missed) |
| **B** | Decent R:R, few confluences: a risky execution. | T-0009, T-0014, T-0018 (all lost) |
| **C** | Taken without the full process. | T-0003 (1M only) |
| **D** | A poor trade plus a mistake. Avoid. | T-0004 (5M CH the 30M never confirmed) |

S, A and B are tradeable; C maybe; D avoided.

---

## 4. Strategy 2 — Key Level S/R (v1.8)

For day trades and swings (scalps are not a focus).

- **The level:** a support/resistance line drawn from a wick, valid after multiple reactions (**3+ preferred**).
  Unlike zones, more reactions make it *stronger*.
- **Long (`reclaim_retest_accept`):** the level is reclaimed, retested from above, and accepted.
- **Short (`deviation_retest`):** the level is lost again (the reclaim was a deviation), then retested from below.
- **No CH required.** *"yes, the bot can take key level flips without CH."* Without one the trade is riskier (graded A
  at best so far).
- **Stop:** beyond the latest swing before the break. When the level sits inside a supply/demand zone, **beyond the
  zone** (*"Practically SL had to be below Green box"*, T-0020).
- **Target:** the opposing level giving at least 2.5R; further when a stronger level allows.
- **Same risk, leverage, news and re-entry rules** as Strategy 1.
- **Context from T-0020:** after a parabolic move with no correction, a bounce from a flipped level is likely (the
  trader's reasoning, one example).

---

## 5. Account-level risk rules

| Rule | Value |
|---|---|
| Risk per trade | 1% (fees inside) |
| Minimum R:R | 2.5 (3 preferred) |
| Margin mode | Isolated |
| Margin loss at the stop | 50–60% aim, 60% maximum |
| Leverage ceiling | 20x; liquidation beyond the stop |
| Daily loss limit / pause after losses | None, except the re-entry rule: 2/2 on a setup ends the day |
| Cap on open trades / correlated positions | None (*"we take every valid setup"*) |
| News | No new entries 1h before → 1h after a red USD event; resting orders cancelled |
| Sessions | 24/7 |
| Bot exchange | MEXC (USDT-margined perpetuals) |

---

## 6. Performance so far (from `./tj`, LOW evidence)

**Overall:** n = 14 · 9 wins / 5 losses · win rate 64% · average win +4.63R · average loss −1.00R ·
**expectancy +2.62R per trade, 95% CI [+1.04, +4.14]** · profit factor 8.33 · max drawdown 1.00R.

| Split | n | Expectancy | 95% CI |
|---|---:|---:|---|
| Supply & Demand v1.36 | 12 | +2.39R | [+0.67, +4.19] |
| Key Level v1.8 | 2 | +4.00R | — (n<5) |
| Grade S | 4 | +5.64R (4/4 won) | — |
| Grade A | 5 | +3.03R | [+0.94, +4.57] |
| Grade B | 3 | −1.00R (0/3) | — |
| With the trend | 7 | +2.67R | [+0.74, +4.54] |
| Counter-trend | 6 | +2.15R | [−0.17, +5.06] |
| Longs | 7 | +2.97R | [+0.96, +4.89] |
| Shorts | 7 | +2.26R | [+0.13, +4.72] |
| 4H execution | 4 | +4.02R (4/4 won) | — |
| 1H execution | 6 | +2.75R | [+0.01, +5.85] |

**Heat:** winners went a median 0.31R against before working (worst 0.58R, T-0020). Losers ran a median +0.46R in
profit before their stops.

**Drawdown planning (simulation, not a forecast):**
- **As sampled:** a 4R median worst drawdown (95%: 6R).
- **At the lowest win rate the sample allows (39%):** an 8R median drawdown (95%: about 13R) and a losing streak of
  up to about 13. **Plan for this scenario.**

---

## 7. Trade log

| ID | Asset | Dir | Strategy / entry | TF | Grade | Result |
|---|---|---|---|---|---|---|
| T-0001 | AAVEUSDT | long | S&D / reclaim | 4h | A | **+4.57R** |
| T-0002 | AAVEUSDT | long | S&D / extreme demand | 4h | — | missed |
| T-0003 | SOLUSDT | short | Key level / deviation retest | 1m | C | **+2.94R** |
| T-0004 | PENGUUSDT | short | S&D | 5m | D | −1.00R (execution error) |
| T-0005 | PENGUUSDT | short | S&D / supply | 30m | — | not taken (+3.09R counterfactual) |
| T-0006 | HYPEUSDT | long | S&D / reclaim | 4h | A | **+3.41R** |
| T-0007 | SPX500 | short | S&D / supply | 4h | S | **+4.12R** |
| T-0008 | POLUSDT | short | S&D / supply | 1h | — | avoided (−1R counterfactual) |
| T-0009 | TIAUSDT | long | S&D / reclaim | 1h | B | −1.00R (early execution) |
| T-0010 | NEARUSD | short | S&D / supply | 1h | A | −1.00R (news) |
| T-0011 | BTCUSD | short | S&D / supply | 30m | B | not taken (fake CH; −1R counterfactual) |
| T-0012 | OPNUSDT | long | S&D / demand | 1h | S | **+6.68R** |
| T-0013 | BTCUSD | long | S&D / breaker block | 30m | A | **+3.11R** |
| T-0014 | AAVEUSD | short | S&D / reclaim | 1h | B | −1.00R (good loss) |
| T-0015 | BERAUSDT | long | S&D / demand | 1h | A | missed (+5.87R counterfactual) |
| T-0016 | BERAUSDT | short | S&D / supply | 1h | S | missed (+3.92R counterfactual) |
| T-0017 | HYPEUSDT | short | S&D / supply | 4h | S | **+4.00R** |
| T-0018 | FETUSDC | long | S&D / reclaim | 30m | B | −1.00R (no CH: invalid setup) |
| T-0019 | SEIUSDC | short | S&D / supply | 1h | S | **+7.76R** |
| T-0020 | BTCUSDC | long | Key level / flip retest | 1h | A | **+5.06R** (stop inside the zone) |

Counterfactual results (missed and not-taken trades) are excluded from every statistic.

---

## 8. What the data suggests so far (hypotheses, not rules)

| Observation | Evidence |
|---|---|
| **S setups have all won.** | S n=4/4 (+5.64R). Supply-zone entries (`supply_level`) 3 of 4, +3.72R (T-0010 lost to news). Small sample; the grade is given with the result known. |
| **B setups have all lost.** | n=3. At high R:R, a few winners would pay for many losses, so this says nothing yet. |
| **Liquidity forming before the CH, then the retest of the zone.** | T-0012, T-0017, T-0019 measured (all won); T-0016 missed. |
| **Losses entered without a confirmed CH on the confirming timeframe.** | T-0004, T-0018. n=2; the recurring-error flag triggers at 3. |
| **Stops inside a zone.** | T-0018 stopped by a move that stayed in the zone; T-0020 won but the trader calls the stop a mistake. n=2. |
| **Counter-trend winners share a pattern.** | All three (T-0007, T-0017, T-0019) are shorts from a fresh supply after a CH, graded S; all three counter-trend losers had a named weakness. n=3 vs 3. |
| **Partial profit with a break-even runner** would have paid more on T-0012. | n=1 decided. Not adopted; tracked per winner. |

---

## 9. Open questions (on the terminal's Data gaps tab)

1. **Equal highs/lows:** *"it doesnt have to be that close"*, yet T-0014's highs 0.56% apart were *"not equal"*.
   What made them not equal? And do the later candles' **closes** or **wicks** need to sit near the first wick?
2. **"Call it a day" after 2/2:** no more trades at all that day, or only on that setup or asset? And is "the day"
   the calendar day (UTC+2) or 24 hours after the second loss?

**Still the agent's reading, not yet confirmed:** the reclaim is read on the timeframe the level was drawn on.

---

## 10. Road to the bot

The bot is built only after **stage 1, "Specify the rules"**, is complete. It currently meets **3 of 5** criteria:

| Criterion | Status |
|---|---|
| Measured trades journaled (20) | ✗ 14 / 20 |
| Losses journaled and classified (5) | ✓ |
| Long trades (3) | ✓ |
| Short trades (3) | ✓ |
| Open strategy questions answered | ✗ (question 1 above) |

**Safety rules for the bot (fixed):**
- API keys live only on the bot's server: trade-only, withdrawals disabled, IP-whitelisted, on a sub-account.
- Never above 20x; liquidation always beyond the stop.
- A malfunction guard (checks G1–G9): on a breach, block or repair only the faulty order, keep the exchange-side stops, log an incident and tell the trader. It is specified; no bot code exists yet.

**Still unknown, and needed before the bot trades:**
- Account equity.
- MEXC's maintenance-margin rate and maker/taker fees.

---

## 11. Glossary (the trader's terms)

| Term | Meaning |
|---|---|
| **CH** | Change of character: the first close through the last swing against the trend. |
| **BOS** | Break of structure: a break of the previous highs/lows in the trend's direction. |
| **$$** | A liquidity level: equal highs/lows or an obvious swing. |
| **X** | The liquidity on that line has been swept. |
| **IDM** | Inducement: liquidity price is expected to take first; also the first demand above the extreme demand. |
| **Avoiding inducement** | The limit at the zone *beyond* the equal highs/lows, so they are swept into it. |
| **FVG** | Fair value gap left by an impulsive move. |
| **BB** | Breaker block. |
| **Extreme demand / supply** | The wick-to-wick range of the high-volume candle at the lower low / higher high. |
| **Mitigated** | Retested; a mitigated zone is weaker. |
| **Reclaim** | A close back beyond a level price swept or traded through. |
| **Failed reclaim / no power** | The swept level is not reclaimed: a continuation. |
| **Front run** | Price leaves toward the target without retesting the entry: the limit is cancelled. |
| **Fake CH** | A CH the next timeframe up does not confirm. |
| **Premium / discount** | Above / below the 0.5 of the weekly swing's Fibonacci. |
| **ATH** | All-time high. |
| **PA** | Price action. |
| **Key level** | An S/R level (a range, not a price) validated by several reactions. |
| **Failed zone** | A zone price traded through: it *"had no power"*. |
