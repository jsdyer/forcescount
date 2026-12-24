# [Forces Count](https://coolcode.ca/forcescount/)

By Jeffrey Dyer

How many people serve in Canada’s military? Compare recruiting progress with total membership and explore rank counts since 1997.

<!-- coolcode:guide -->
Switch from Regular Force strength to intake and separate transfers from external entries. Compare the same March 31 in two editions of the rank table to see revisions.
<!-- /coolcode:guide -->

## Sources and interpretation

Adapted from the Department of National Defence [State of the Canadian Armed Forces](https://www.canada.ca/en/department-national-defence/corporate/organizational-structure/military-personnel-command/state-of-the-canadian-armed-forces.html), checked December 24, 2026. Independent analysis. No endorsement implied.

Save the rolling page weekly. Run `python3 refresh.py` with Python 3.11+, curl and the packages in requirements.txt. The capture log records the retrieval time and hashes. Each changed CSV gets a distinct name. Inspect revisions even if the effective date is unchanged.

At November 30, 2026, Regular Force strength was 69,775 against 71,500 authorized. Regular Force intake was 6,073 including 563 internal transfers out of the Primary Reserve. The recruitment objective of 9,100 applies to the fiscal year. The authorized strength is a different target. Strength includes personnel at different stages of training. Never infer deployable strength from total strength. External enrolment history follows the source's fiscal-year definition. Check the definitions on rollover.

Primary Reserve average paid strength uses a trailing twelve-month measure. Keep it separate from total members. Use the authority grouping exactly as published and never add its components to the national total.

## Annual rank series

[National Defence's Regular Force members by rank](https://open.canada.ca/data/en/dataset/460aa2e0-5a37-47cf-a858-98b4327d29de) dates fiscal years by March 31 of their ending year. Adapted under the [Open Government Licence – Canada](https://open.canada.ca/en/open-government-licence-canada). The 2025 and 2026 editions cover 1997–2024 and 1997–2025 respectively. Sum the 15 rank rows within one edition only. For March 2024 the earlier edition yields 63,716 and the newer yields 63,714. The figures come from different extracts of the same administration system.

The weekly refresh also discovers new rank CSV resources via the public CKAN API. When definitions change, review the accepted English row names in ranks.py and matching descriptions in web/app.js before adding an edition. Install requirements.txt before running refresh.py. The public JSON contains both source families and supports comparison without a network request.


## Expand or customize

The website runs locally in the visitor's browser. Public files live in web/. The site's shared navigation and anonymous aggregate counters receive no selected values. The [public dataset](https://coolcode.ca/forcescount/data.json) is a JSON export of the same values used for the display. See [the last successful check](https://coolcode.ca/forcescount/status.json) for the UTC check time. Observation dates and report editions are separate.

Use Python 3.12 on Linux with curl, zoneinfo, Node 24 and the packages in requirements.txt if present. From a clean checkout run the following commands.

```sh
if test -f requirements.txt; then python3 -m pip install -r requirements.txt; fi
python3 scripts/sources.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
python3 -m pip install -r tests/browser-requirements.txt
python3 -m playwright install chromium
python3 tests/browser_smoke.py
python3 -m http.server 8000 --directory dist
```

For an offline build use the committed evidence and run only python3 scripts/build.py. To add a source, extend the appropriate parser and its domain checks, register a new program in collection.json if necessary, and update build.py and web/app.js to handle both the older and expanded data. Run scripts/sources.py to validate the extraction and rebuild the export. Do not edit saved editions. Review new classifications and suppression flags, inspect the diff, run the tests and commit the validated data with the code.

The refresh workflow checks weekly at the UTC schedule in .github/workflows/refresh.yml. Its manual dispatch repeats the same check. Each validated run adds a dated receipt in checks/. An unrecognized edition, download error or failed test stops the workflow before the archive commit or Pages upload. The separate guard covers the collector and its own schedule. Update the hub operations inventory alongside any schedule change. Push main for GitHub Pages with Actions as the source. PRs only build and check. Never commit dist/.
