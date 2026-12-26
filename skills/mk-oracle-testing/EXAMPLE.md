# Worked example: a calendar words-and-window oracle

The method is in [SKILL.md](SKILL.md). This walks one real-world application of it on a calendar search-and-window provider. Four PRs in one day each added an example test for one gap in the calendar provider, and the first listed two more cases as still open. One oracle covered the whole class, including both open cases.

## 1. The class

The calendar provider plans a question with words and a window as two calls, `search_events` and `get_events`, and routing intersects them by ref. For every calendar, window and `wanted`, the answer holds only matching events in the window, says it is incomplete when it misses one, and fills a page from the matches its search can reach.

## 2. The oracle

A reference: the truth is the brute-force filter over the whole modelled calendar. A third property adds an invariant on the answer's size.

## 3. The model

The model reproduces the two tools from their own source code:

- `search_events` ranks every match, serves `ranked[from, from + limit)` with `limit` capped at 25, filters that page by window overlap after ranking, and sets `moreResultsAvailable`.
- `get_events` returns the window's events sorted by start, cut at `limit` (at most 1000), and sets `truncated` when more exist.

The ceilings come from the provider's own config file, so the model and the code agree on every limit.

## 4. The path under test

The test drives the real code: the provider's planner, its tool calls (which run the provider's own paging), its normaliser, and routing's merge and completeness check. Only the source is modelled.

## 5. The generators

One generator draws up to 400 events, any window and any `wanted`. Sampling it showed it never crossed `get_events`' 1000-event ceiling, so a second generator puts 1000 to 1600 events in one window with the single match at any position. The properties draw from both.

## 6. The counterexamples kept in `examples`

- One match ranked fifth: five matching events, one in a one-day window and ranked fifth, with `wanted=1`. A search that pages at the caller's size sees four out-of-window hits in its four pages and answers empty. A windowed search reads a full page so that its reach does not depend on `wanted`.
- The match just past the window ceiling: 1001 events in the window, the match 1001st by start time. Unless the provider reads `get_events`' `truncated`, the empty answer reports `complete: null`, and the CLI warns only on `false`.

Each one is small enough to read whole, and one sentence explains it.
