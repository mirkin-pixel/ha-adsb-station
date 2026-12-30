# Contributing

This file is for people working on the integration. If you are looking for how to install or configure it, that is the [README](README.md), which is the page the Marketplace shows (HACS before Home Assistant 2026.11), and [`docs/`](docs), which holds a page per subject in English and Dutch. The README is in English and short enough to stand on its own; each docs folder opens on a README of its own, the Dutch one being where the README's link leads. Both languages are kept side by side: a change to one belongs in the other. If you do not write Dutch, put your English text in the Dutch page as well and say so in the pull request; it is translated before the merge.

Contributions are welcome. An issue first is appreciated for anything larger than a fix, so nobody writes the same thing twice. Everyone taking part, in issues, Discussions or on Weblate, follows the [code of conduct](.github/CODE_OF_CONDUCT.md).

## Getting set up

Python 3.14.2 or newer, and nothing else:

```bash
python -m venv .venv
. .venv/bin/activate          # .venv\Scripts\Activate.ps1 on Windows
python scripts/install_test_deps.py
```

There is no Home Assistant installation to keep alongside this. The tests bring their own through [pytest-homeassistant](https://pypi.org/project/pytest-homeassistant/), Home Assistant's own test package, which pins the Home Assistant version they run against. The script installs everything else at the versions that Home Assistant release ships, as a real installation would.

## Checks

```bash
ruff check .        # style and imports
ruff format .       # layout; CI runs it with --check
mypy                # types, over custom_components/adsb_station
pytest --cov        # tests, and the coverage floor
```

`scripts/check.sh` and `scripts/check.ps1` run all three in that order.

### The dashboard card

The card is plain JavaScript, so pytest never sees it. Its tests and its formatting live in `tests/card`, and need Node:

```bash
cd tests/card
npm ci
npm test              # the card in a simulated browser
npm run format        # layout, by Prettier; CI runs format:check
```

### The oldest supported Home Assistant

`hacs.json` says which Home Assistant this needs at least: 2025.7. CI runs the tests against that release too, on the Python 3.13 it runs on, from `tests/oldest/requirements.txt`. That file sits outside the root on purpose: Dependabot updates every requirements file in the root, and a pin it raised would quietly stop testing the oldest release at all. Two things follow from it. The code may not use anything newer than Python 3.13, which ruff enforces through `target-version`. And it may not lean on a Home Assistant API that 2025.7 lacks; the tests that need one, such as asking the device registry for an entry's own device, go through a helper in `tests/conftest.py` that falls back on what the old release has. Raising the minimum is allowed in a minor version: change `hacs.json`, the README and `tests/oldest/requirements.txt` together.

That is everything CI can tell you about the code, so there is no need to push a branch to find out whether something is broken. Two workflow jobs are left over, hassfest and Marketplace validation, and they check the manifest and the repository layout rather than the code. Both run as containers, so they stay in CI; nothing they check changes on a normal code change.

### The upcoming Home Assistant

Every Thursday, the day after a beta comes out, the **Upcoming Home Assistant** workflow installs the newest Home Assistant there is, beta included, and loads every module against it, type-checks against it and runs the tests. It opens or updates an issue when any of that fails, as the project's own GitHub App (see [The reference tables](#the-reference-tables)), and can be started by hand as well. The test harness is made for one Home Assistant version and can lag behind; when it cannot even start on the newest one, the run says so in its summary instead of opening an issue, and loading and type-checking still count.

Every test also fails when Home Assistant reports that this integration uses something on its way out, the warning it logs with the version that will stop it working. So a deprecation is found in CI, not in a user's log.

Coverage has a floor of 95% over `custom_components/adsb_station`, set in `pyproject.toml`. It is a floor rather than a target: a new branch of behaviour is expected to arrive with the test that pins it down.

### Windows

The tests run there too, even though Home Assistant itself only ever runs on Linux and imports two modules CPython ships on POSIX alone. `pytest_windows.py` stands in for `fcntl` and `resource`, and lets the event loop have the loopback socket pair it wakes itself over, which `pytest-socket` would otherwise refuse. It is loaded through `addopts` in `pyproject.toml` and does nothing at all on Linux, so the same `pytest` runs in both places.

## How the code is laid out

| File | What lives there |
|---|---|
| `__init__.py` | Setting an entry up, migrating an older one, and applying a change to it |
| `api.py` | Reading the local endpoints, and detecting which ones exist |
| `coordinator.py` | One poll cycle, and everything derived from it |
| `route.py`, `photo.py` | The optional route and photo lookups, the only code that leaves your network |
| `reference.py` | The shipped tables that name an airline code and a type code |
| `entity.py` | The base the entities share |
| `sensor.py`, `binary_sensor.py`, `button.py`, `text.py` | The entities |
| `geo_location.py` | The aircraft on the map, one entity each while in range |
| `services.py`, `watchlist.py` | The actions, and editing the watchlist from them and from the text boxes |
| `intent.py`, `speech.py`, `answers/` | The spoken questions, and the words of their answers |
| `card.py`, `websocket.py`, `trails.py`, `frontend/` | Serving the dashboard card and its words, the sky it subscribes to, and the trails behind the aircraft |
| `diagnostics.py` | The diagnostics download |
| `config_flow.py` | Setting a station up, reconfiguring it, and its options |
| `const.py` | Constants, and the table of feeder kinds |

Two things are worth knowing before changing much:

- **A poll must not fail over something optional.** The feeder is the primary source when there is one, and the receiver when there is not. Anything else that cannot be read degrades to `None` and logs once, rather than taking the entities with it.
- **Decoders disagree about field names.** The dump1090 fork that fr24feed ships reports `altitude` and `speed`; dump1090-fa and readsb report `alt_baro` and `gs`. Both are read, and a new field should assume the same.

## The reference tables

`airlines.json`, `aircraft_models.json`, `code_blocks.json` and `airports.json` are generated, not edited. They turn the codes an aircraft broadcasts into names, or put the airports on the card, and they are committed rather than fetched at runtime, because asking a service for something that never changes would be a request per aircraft for data that fits in a file.

```bash
python scripts/build_reference.py
```

That reads the [standing data of Virtual Radar Server](https://github.com/vradarserver/standing-data), which is CC0-1.0, and the airports of [OurAirports](https://github.com/davidmegginson/ourairports-data), which is in the public domain under the Unlicense, and rewrites all four files sorted so a regeneration makes a readable diff. Refreshing them is a commit of its own; the script's docstring explains how it picks one row out of the several that share a type code, and why the address blocks are flattened before they are written rather than searched as they come.

On the first of each month the **Reference tables** workflow does that by itself, and can be started by hand. When the tables changed it opens a pull request, or brings the open one up to date, saying per table how many entries came, went or changed; when nothing changed it does nothing. The pull request comes from the project's own GitHub App, as one opened with a workflow's own token gets no checks. The app needs Contents, Pull requests and Issues set to read and write, installed on this repository only, with its ID and private key stored as the secrets `BOT_APP_ID` and `BOT_PRIVATE_KEY`.

## Translations

**English is the source**, as it is for the rest of Home Assistant. User-facing text lives in `custom_components/adsb_station/strings.json`, and is mirrored into `translations/en.json`; the two are identical, so a change to one belongs in the other. Entity names come from `translation_key`, never from a hard-coded `name`. A spoken answer goes in `answers/en.json`, and a word on the dashboard card in `frontend/translations/en.json`.

That is all a contribution has to do. **Only the English files are edited by hand; Weblate owns every other language, Dutch included.** A pull request that changes `translations/<code>.json`, `answers/<code>.json` or `frontend/translations/<code>.json` for another language runs into Weblate's own changes to the same file. Every other language may lag behind: Home Assistant shows the English text for anything a translation lacks, and the spoken answers and the card fall back to English text by text. The translations are made on [Weblate](https://hosted.weblate.org/engage/ads-b-station/), which picks up a new English text from `main` and sends the translations back as a pull request; merge that one before a release, so the release has them. `python scripts/translation_status.py` lists what each language is missing, the spoken side included.

`tests/test_translations.py` holds the rest to account. It fails when the two English files differ, and when a translation is wrong rather than behind: a key English no longer has, or a placeholder English does not fill in.

### Adding a language

A new language comes in two parts, and the first is useful on its own.

**1. What Home Assistant shows, and what the station says out loud.** Both are translated on [Weblate](https://hosted.weblate.org/engage/ads-b-station/), in three components: *integration* for `translations/<code>.json`, *answers* for `answers/<code>.json`, the spoken answers, and *card* for `frontend/translations/<code>.json`, the dashboard card. Add the language there and translate in the browser, without a pull request of your own. Weblate keeps the keys and anything in braces, such as `{station}`, as they are, and sends the result back as a pull request. Anything left untranslated is shown or said in English, so a partial translation is welcome and can be finished later, by you or someone else.

The spoken answers are keyed by the language alone, without a region, because that is all Home Assistant's language is matched on here: a `pt` file answers `pt-BR` and `pt-PT` alike. They are only spoken once the two number separators under *numbers* are filled in: they are how the language writes 3,700 and 2.5, and the wrong way round turns a height into a different number.

**2. What Assist understands.** Add `sentences/<code>/adsb_station.yaml`, with `language: <code>` and an entry for every intent in the English file. Write the questions the way people actually ask them, not as a translation of the English ones; this part needs a native or daily speaker more than any other. It is not on Weblate, because a language needs its own forms of a question rather than a copy of the English ones, so it comes by pull request. Announce it with the *New language* issue first, so nobody translates the same thing twice.

**Not part of a translation:** the pages under `docs/` and the README. They are fifteen pages per language, an index among them, and are kept in English and Dutch only.

The checks in [Checks](#checks) tell you whether what is there fits, and `python scripts/translation_status.py` what is still left, before you open the pull request.

## What a version number promises

From 1.0 on, the version says whether an upgrade can break something you built. Automations, dashboards and templates lean on the integration in a few places, and those stay as they are until the next major version:

- **Entities keep their identity.** A unique ID is never changed, so the entity ID, its history and anything that refers to it survive every upgrade. An entity is not removed and does not change what it measures or its unit.
- **Attributes keep their name and meaning.** A template reading `state_attr(..., 'altitude')` keeps working.
- **Actions keep their name, their fields and their response.** `adsb_station.look_up_aircraft`, `list_aircraft`, `speak` and `install_sentences`.
- **Events keep their name and their data.** `adsb_station_aircraft_passage`, `adsb_station_watchlist_match`, `adsb_station_aircraft_approaching` and `adsb_station_aircraft_emergency`.
- **A configured station keeps working.** An older entry is migrated in place, as every version before 1.0 already did, and never has to be removed and set up again.

What a minor version may do, because none of it breaks what is already there: add entities, attributes, fields and events; change a display name or a translation, since the entity ID is not taken from it after setup; and ask for a newer Home Assistant, which the Marketplace checks before it offers the update.

Anything else is a major version, with the change and what to do about it at the top of the release notes. A patch version only fixes what did not work as documented.

One exception was made, in 1.4.0. Until then sensors, attributes and events mixed feet and knots with kilometres, which no unit system reads as one. 1.4.0 brought the **Units** setting, and the figures follow it, so on most stations they changed unit. They now name their unit beside them, `altitude_unit`, `speed_unit`, `distance_unit` and `vertical_rate_unit`, so a template does not have to assume one again. What is filled in follows the same setting: the filters of `list_aircraft` and the card's `map_range` and `max_altitude`. It was announced at the top of the release notes as a breaking change.

## Releases

A release is published from GitHub, with a tag such as `v1.6.0`, or `v1.6.0b1` for a beta. `manifest.json` says `0.0.0` in the repository: the release workflow writes the version of the tag into it, runs every check a pull request runs on the tagged code, and only then attaches a zip of the integration to the release, with its SHA-256 beside it. The Marketplace installs that zip, so its version is the one users see. A release whose checks fail gets no zip, so the Marketplace cannot install it: fix the cause, then publish a new release.

The release notes start from the draft that Release Drafter keeps up to date after every merge. Its list of changes is sorted by label: give a pull request `enhancement` for something new and `bug` for a fix, or `release` to leave it out. Pull requests from Weblate and Dependabot are labelled by themselves; anything else is listed under Other changes. Before publishing, write the story of the release at the top of the draft, thank whoever reported or contributed, and check the tag it suggests. The translators on Weblate are named in the draft by themselves, by `scripts/thank_translators.py`.

Before each release, read what the next Home Assistant changes for custom integrations: the developer blog at developers.home-assistant.io lists it a week ahead, with the beta. Anything that applies is fixed in the release, or noted in its release notes.
