# €100 → €1000 · 10-Day Flip Challenge

A single-file web app for running the classic "flip challenge": start with €100
and try to grow it to €1000 in 10 days through buying, reselling, and side gigs.

**Honest note:** no app can *make* money multiply — 10× in 10 days means roughly
**+26 % compounded every day**, and anything that promises returns like that
automatically (bots, signals, "guaranteed" schemes) is a scam. This app is a
tracker: it does the math, shows you the pace you need, and keeps score while
*you* do the flipping.

## What it does

- **Compound target curve** — computes the daily growth rate needed
  (`(1000/100)^(1/10) ≈ 1.259`) and the end-of-day target for each of the 10 days.
- **Transaction log** — record every buy (cost) and sell (income); your bankroll
  and running balance update instantly.
- **Progress chart** — your actual bankroll plotted against the target curve,
  with hover tooltips, in light and dark mode.
- **Live status tiles** — current bankroll, today's target, ahead/behind the
  curve, and the growth rate you now need per remaining day to still hit €1000.
- **Configurable** — change the start amount, goal, duration, and start date to
  run any variant of the challenge.
- **Your data stays local** — everything is saved in your browser's
  `localStorage`, with JSON export/import for backup.

## Run it

No build step, no dependencies. Either:

- open `index.html` directly in a browser, or
- serve the folder: `python3 -m http.server 8000` and visit
  <http://localhost:8000>.

## Disclaimer

This is a goal tracker, not financial advice, and it offers no guarantee of any
outcome. Flipping and side gigs involve effort and risk; never spend money you
can't afford to lose.
