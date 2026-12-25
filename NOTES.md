# What I checked, and what the agent got wrong

I directed an AI agent (IBM Bob) through this job and checked its work against the tests and
`verify.py` instead of taking its word that it was done.

## What the agent got wrong
Nothing wrong ended up in the final code, but I found these problems along the way:

- The agent's first attempt to write the five source files was interrupted and wrote nothing. The
  tool reported "interrupted", so I had it redo the writes and read each patch before moving on.
- Its first draft of `analyze.py` had a placeholder where the summary should be. `verify.py` would
  not have caught that, so I had the summary rewritten with numbers taken from the real output.
- The tests only expose the wear bug and the missing-reading bug, so I made it sweep the helper
  files too. That found two quiet bugs no test catches:
  - `fleet_utils.py` had `MILES_PER_KM = 1.609`. That is the factor upside down, so the UK
    partner report overstated its miles by about 2.6 times. It is now 0.621371, so 100 km is
    62.1 miles.
  - `config_loader.py` split each line on every "=" and kept only the text before the second one,
    so a setting value containing "=" was cut short. It now splits once.
- One known problem is left alone on purpose: unknown keys in `settings.cfg` are silently ignored,
  so a typo in a key name never shows up. Fixing it would change behaviour.
- One decision to review: a car with no last-service reading is not flagged, and it is left out of
  the average wear instead of being counted as 0%. Counting it as 0% would make the fleet look
  healthier than it is.

## What I checked before I accepted its work
- Before any change I ran the tests: 3 failed. Wear floored to 0%, so the 99% car was not flagged.
  A missing reading defaulted to 0, so the 92,000 km car was flagged. And the report crashed on the
  missing reading.
- `wear_percent(14900, 15000)` now gives 99.33, and a test asserts it.
- The 15000 km interval and the 80% threshold are unchanged in `km_wachter.py` and `settings.cfg`
  (`settings.cfg` has no diff at all). A test asserts the code values and `verify.py` checks the
  config values.
- I grepped the source for `//` to confirm the integer division is gone.
- Before deleting the dead helper functions I grepped for callers. None were used outside their own
  file, apart from `get_setting`, which I replaced with `dict.get`.
- I ran pytest (6 passed), ran `python verify.py` (11 of 11), and looked at the diff for unintended
  changes.

## What the data actually said
Total mileage and age look like the obvious predictors, but they are not. Cars that broke down
averaged 53,448 km and 5.9 years. Cars that kept going averaged 53,302 km and 5.9 years, so there
is no gap. The columns that do separate the groups are km since last service (11,678 vs 7,261),
average daily km (160 vs 131) and load factor (0.60 vs 0.51). The risk score in `analyze.py` uses
only those three, weighted by how strongly each separates the groups. Eight of the top ten cars by
score did break down. That is a sanity check, not a validated model, because it is scored on the
same 120 cars it was built from.
