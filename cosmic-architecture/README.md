# Mabonx Cosmic Architecture

A free self-discovery report for [Mabonx](https://mabonx.com). Someone enters their birth name, birthday, and birth place (and a birth time, if they know it). The app calculates a tropical astrology chart, Human Design basics, and Pythagorean numerology, then gives them a seven-page PDF.

This folder is a separate app. It does not import the hiring assessment in the rest of this repository, and birth details are never sent to an employer.

## What you get

1. Cover, titled **Mabonx Cosmic Architecture**
2. One page of Human Design: type, strategy, authority, profile, defined centers, signature, not-self theme, incarnation cross
3. Two astrology pages, including the placement table (planet glyph, colored sign, yellow R for retrograde, italic house number)
4. Three numerology pages, with the letter-to-number work shown
5. A closing note and a link back to mabonx.com

Interpretation text is a fixed library. Nothing in a report is written by a model at request time.

## Run locally

System packages WeasyPrint needs (Debian/Ubuntu):

```bash
sudo apt-get install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b \
  libcairo2 libgdk-pixbuf-2.0-0 libffi8 shared-mime-info
```

Node 22 is required because `free-human-design` loads the `astronomia` package.

```bash
cd cosmic-architecture
npm ci
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/pytest
PORT=8000 .venv/bin/python app.py
```

Open http://127.0.0.1:8000/

## Environment variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `PORT` | Set by Render | HTTP port. The app binds `0.0.0.0:$PORT`. Local default is 8000. |
| `SECRET_KEY` | Recommended | Signs the form session. If unset, a new key is created at startup. |
| `SMTP_HOST` | No | SMTP server. Email is skipped when any SMTP variable is missing. |
| `SMTP_PORT` | No | Usually 587 (STARTTLS) or 465 (SSL). |
| `SMTP_USER` | No | SMTP username. |
| `SMTP_PASS` | No | SMTP password. |
| `MAIL_FROM` | No | From address on the customer email. |
| `MAIL_BCC` | No | Optional comma separated addresses. When set, each report email is also sent to them as BCC, so the customer does not see the list. Unset leaves the email unchanged. |
| `RATE_LIMIT_PER_HOUR` | No | Form submissions per IP. Default 8. |

Do not set `EPHE_BACKEND`. The Human Design package can optionally load Swiss Ephemeris, which is AGPL. This app refuses any backend other than the default MIT `astronomia` path, and `swisseph` is not installed.

## Render

Create a **separate** web service. Do not add this to the hiring app’s service.

Docker is the supported runtime, because WeasyPrint needs Pango and Cairo, and Human Design needs Node 22.

- Root directory: `cosmic-architecture`
- Runtime: Docker
- Dockerfile path: `Dockerfile` (inside that root directory)
- Health check path: `/healthz`
- Instance type: Starter is enough. Use one worker so the short-lived download cache stays in memory.

The image starts with:

```bash
gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120 app:app
```

If you instead use Render’s native Python runtime on an image that already has those system libraries and Node 22:

- Build command: `npm ci --omit=dev && pip install -r requirements.txt`
- Start command: `gunicorn --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120 app:app`

## Saved submissions and admin

Every finished report is saved: name, preferred name, email, birth date and time, place, consent, email status, and the PDF. Details go in SQLite at `DATA_DIR/mabonx.db` and PDFs in `DATA_DIR/pdfs/`. `DATA_DIR` defaults to `./data`. On Render, attach a persistent disk (mount `/data`) and set `DATA_DIR=/data`, otherwise saved data is lost on every deploy. A save failure is logged by exception type only and never stops the taker's report.

The form's download link still lives in memory for 30 minutes. The saved copy is only reachable through the admin.

Admin lives at `/admin`. It is off (404) until `ADMIN_PASSWORD` is set. It has a password login (constant time compare, CSRF, a delay and a lockout after repeated wrong passwords, 8 hour session), a searchable list, a detail view, PDF re-download, and CSV export. Pages send noindex headers.

Logs record that a report was made, or the exception type if it failed. They do not include birth details.

If the birth time is unknown, the report does not invent a rising sign or houses. Both say “needs birth time.” Planet signs are shown for local noon only as a sketch. A sign that changes during that civil day is shown as both signs. Human Design fields that change during the day say “needs birth time” instead of a single answer. The Moon is always described as uncertain without a clock time.

## Calculation conventions

**Place and time.** A chosen place from the city field can send latitude, longitude, and an IANA time zone. When those three are present and valid, they are used and no lookup runs. Otherwise the birth place is geocoded with OpenStreetMap Nominatim (a proper User-Agent, one request at a time, memory cache), then Open Meteo if Nominatim fails. The IANA time zone comes from the chosen place, Open Meteo, or `timezonefinder`. The UTC offset for that historical date comes from the system time zone database, so a June birth in New York is EDT.

**Astrology.** Tropical zodiac of date. Sun, Moon, and planets from Astronomy Engine (MIT). True lunar node from the Moon’s osculating orbit. Mean node and Black Moon Lilith (mean lunar apogee) from the Meeus polynomials used in the original prototype. Houses are Placidus, from sidereal time, obliquity, and latitude. Above about 66° latitude, Placidus is omitted rather than replaced with another house system. The true node is not given a retrograde badge. Chiron is geocentric ecliptic longitude interpolated from a JPL Horizons table shipped in `ephemeris/chiron.json` (00:00 UT every 2 days, 1900 through 2040). If the date is outside that table, Chiron is left out. It is never guessed.

**Human Design.** Gate, line, type, authority, profile, channels, and centers come from the MIT package `free-human-design` (gate wheel and bodygraph). Longitudes still come from Astronomy Engine, including the Design moment, which is when the Sun was 88° of ecliptic longitude earlier. Strategy, signature, and not-self theme are the standard pairings for the type. The incarnation cross is the Personality and Design Sun/Earth gates, and the angle (Right Angle, Juxtaposition, Left Angle) follows the profile.

**Numerology.** Pythagorean letter values: A–I = 1–9, J–R = 1–9, S–Z = 1–8. Accents are stripped. Apostrophes and hyphens are removed, so O’Brien is one word. Each name is reduced, then the names are added and reduced. Master numbers 11, 22, and 33 are kept for name numbers and the Life Path, including when one name reduces to a master before the names are combined. Y is a vowel only when no A, E, I, O, or U sits beside it in the same word. Personal Year uses the calendar year (January–December), not a birthday-to-birthday year, and is fully reduced, so a raw 11 becomes 2. That matches the prototype.

Birth dates before 1900 are declined because the Chiron table starts in 1900.

## Tests

```bash
.venv/bin/pytest
```

- Jane Marie Example, 15 June 1990, 4:30 PM EDT, West Palm Beach (26.7153°N, 80.0534°W), checked against the prototype `chart.json`, `hd.json`, and `num.json`.
- Barack Obama, 4 August 1961, 7:24 PM HST, Kapiolani Hospital, against the published Placidus chart.
- Diana, Princess of Wales, 1 July 1961, 7:45 PM BST, Sandringham (52°50′N, 0°30′E), against the published Placidus chart.
- Master numbers, the Y rule, and calendar-year Personal Year.
- Unknown birth time omits rising and houses.
- The PDF is seven pages and does not carry the old sample-preview footer or a price.

## Fonts

Playfair Display and Jost are used under the SIL Open Font License (`fonts/OFL-Playfair.txt`, `fonts/OFL-Jost.txt`). Astrology glyphs use DejaVu Sans (`fonts/LICENSE-DejaVu.txt`).
