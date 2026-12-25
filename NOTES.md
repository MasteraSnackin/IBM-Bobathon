# What I checked, and what the agent got wrong

## What the agent got wrong
Nothing wrong survived into the repo, but the process had slips I had to catch:

- My first attempt to write the five source files was interrupted and wrote nothing. I only know
  because the tool reported "interrupted" and I re-ran the writes and read the resulting patches.
- The first draft of `analyze.py` had a placeholder summary line. `verify.py` would not have
  caught that, so I replaced it with numbers copied from the real output.
- The repo's own hints were incomplete. The tests only expose the wear and missing-reading bugs.
  The quiet bug was in `fleet_utils.py`: `MILES_PER_KM = 1.609` is the miles-to-km factor
  upside down. The UK partner report was printing km x 1.609 and calling it "miles", about 2.6
  times too high. The correct factor is 0.621371, so 100 km is 62.1 miles.
- Another quiet bug was in `config_loader.py`. `line.split("=")` kept only the text before a
  second "=", so a setting whose value contained "=" was silently cut short. It now splits once.
- Still open: unknown keys in `settings.cfg` are silently ignored, so a typo in a key name never
  shows up. I left it because changing it changes behaviour, and I noted it here instead.
- Decision for review: a car with no last-service reading is not flagged, and it is left out of
  the average wear rather than counted as 0%. Counting it as 0% would make the fleet look healthier.

## What I checked before I accepted its work
- I ran the tests before touching anything: 3 failed (floored wear gave 0%, so the 99% car was
  not flagged; a missing reading defaulted to 0 so the 92,000 km car was flagged; the report
  crashed on the missing reading).
- `wear_percent(14900, 15000)` now returns 99.33, and a test asserts that value.
- The 15000 km interval and the 80% threshold are unchanged in `km_wachter.py` and `settings.cfg`.
  A test asserts the code values, and `verify.py` checks the config values.
- I grepped for callers before deleting `format_percent`, `mean`, `is_due`, `parse_service_date`,
  `chunk_list`, `debug` and `get_setting`. None were used outside their own file, apart from
  `get_setting`, which I replaced with `dict.get`.
- I ran pytest and `python verify.py` and read the diff, instead of trusting a "done" message.

## What the data actually said
Total mileage and age look like the obvious predictors, but they are not. The cars that broke
down averaged 53,448 km and 5.9 years. The cars that kept going averaged 53,302 km and 5.9 years,
so the gap is effectively zero. The columns that do separate the groups are km since last
service (11,678 vs 7,261), average daily km (160 vs 131) and load factor (0.60 vs 0.51). The risk
score in `analyze.py` uses only those three, weighted by how strongly each separates the groups.
The risk score puts 8 breakdown cars in its top 10. That is a sanity check on the data, not a
validated model: it is scored on the same 120 cars it was built from.
