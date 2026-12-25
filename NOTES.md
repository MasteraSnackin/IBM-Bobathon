# What I checked, and what the agent got wrong

I used IBM Bob to do the fixing and I made myself check everything it did, using the tests and
`verify.py`, rather than just believing it when it said it was finished.

## What the agent got wrong
Nothing wrong made it into the final code, but I hit a few problems on the way:

- Bob's first attempt to write the five source files got interrupted and wrote nothing. The tool
  told me it was "interrupted", so I made it do the writes again and I read each patch.
- Its first version of `analyze.py` had a placeholder where the summary should go. `verify.py`
  would not have noticed, so I had the summary redone with the real numbers from the output.
- The tests only show two bugs (the wear one and the missing reading one). I asked for a sweep of
  the helper files as well, and that turned up two quiet bugs that no test catches:
  - In `fleet_utils.py` the miles factor was `1.609`, which is upside down. The UK partner
    report was showing about 2.6 times too many miles. It is now `0.621371`, so 100 km is 62.1
    miles.
  - In `config_loader.py` a setting with an "=" in its value got cut off, because the line was
    split on every "=". It now splits once.
- I left one thing alone on purpose: unknown keys in `settings.cfg` are ignored without a warning,
  so a typo in a key name would never show. Fixing that changes behaviour, so I only noted it.
- One choice you should look at: a car with no last-service reading is not flagged, and I leave it
  out of the average wear rather than counting it as 0%. Counting it as 0% would make the fleet look
  healthier than it really is.

## What I checked before I accepted its work
- I ran the tests before changing anything: 3 failed. Wear was rounded down to 0%, so the 99% car
  was not flagged. A missing reading counted as 0, so the 92,000 km car was flagged. And the report
  crashed on the missing reading.
- `wear_percent(14900, 15000)` now gives 99.33, and there is a test for it.
- The 15000 km interval and the 80% threshold are the same in `km_wachter.py` and `settings.cfg`
  (`settings.cfg` has no diff at all). A test checks the code values and `verify.py` checks the
  config values.
- I searched the source for `//` to make sure the integer division is gone.
- Before deleting the unused helper functions I searched for who calls them. Nobody used them
  outside their own file, except `get_setting`, which I swapped for `dict.get`.
- I ran pytest (6 passed) and `python verify.py` (11 of 11), and I looked at the diff for changes
  I did not want.

## What the data actually said
Total mileage and age look like the obvious answers, but they are not. Cars that broke down
averaged 53,448 km and 5.9 years. Cars that kept going averaged 53,302 km and 5.9 years, so there
is no gap at all. The columns that do separate the two groups are km since last service (11,678
vs 7,261), average daily km (160 vs 131) and load factor (0.60 vs 0.51). The risk score in
`analyze.py` only uses those three, weighted by how strongly each one separates the groups. Eight
of the top ten cars by score did break down. I see that as a sanity check and not a proven model,
because it is scored on the same 120 cars it was built from.
