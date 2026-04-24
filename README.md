# bupa-appointment-monitor

Polls the BUPA Medical Visa Services location page every 30 seconds and logs appointment availability for Perth-area clinics to a CSV.

## What it does

- Fetches fresh ASP.NET form tokens on each request (handles session state automatically)
- Checks availability for: Perth, Mount Hawthorn, Booragoon, Fremantle, Bunbury
- Prints a one-line summary to stdout on each poll
- Appends results to `availability.csv` with a timestamp

## Setup

```bash
pip install requests beautifulsoup4
```

Update the `cookies` dict in `location_request.py` with your session cookies from the BUPA booking site (`.ASPXAUTH`, `ASP.NET_SessionId`, etc). These expire when your login session ends.

## Usage

```bash
python location_request.py
```

Press `Ctrl+C` to stop.

## Output

```
Perth: No available slot | Mount Hawthorn: No available slot | Booragoon: No available slot | Fremantle: No available slot | Bunbury: Tuesday 28/04/2026 08:00 AM
```

Results are also saved to `availability.csv`.
