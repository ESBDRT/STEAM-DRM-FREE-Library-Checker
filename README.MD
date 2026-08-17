# Steam DRM-Free Library Checker

Checks which games in your Steam library appear on the [DRM-Free Complete List](https://store.steampowered.com/curator/45614612-DRM-Free-Complete-List/) curator page (curator ID `45614612`).

## How it works

1. **`get_owned_games.py`** — Calls the Steam Web API (`GetOwnedGames`) to fetch every game on your account, and saves a trimmed `appid` + `name` list to `data/OwnedGames.json`.
2. **`get_steam_games_data.py`** — Scrapes the curator's page for every listed game (via Steam's internal AJAX endpoint) and saves the results to `data/SteamGamesData.json`.
3. **`main.py`** — Loads both JSON files (fetching whichever one is missing automatically) and prints every game you own that also appears on the curator list, along with a match count.

## Requirements

```bash
pip install requests beautifulsoup4
```

## Setup

Open `get_owned_games.py` and fill in your own credentials:

```python
STEAM_API_KEY = "STEAM WEB API KEY"
STEAM_ID = "STEAM64 ID"
```

- Get an API key: https://steamcommunity.com/dev/apikey
- Find your SteamID64: https://steamid.xyz

Your Steam profile's game list must be set to **public** for the API to return games.

Make sure a `data/` folder exists in the project root before running (or create one manually) — that's where both generated JSON files are saved.

## Usage

Run everything from `main.py`:

```bash
python main.py
```

- If `data/OwnedGames.json` doesn't exist yet, it will call the Steam Web API to generate it.
- If `data/SteamGamesData.json` doesn't exist yet, it will scrape the curator page to generate it (this can take a little while due to pagination and a built-in delay between requests).
- Once both files exist, it compares them by `appid` and prints:
  - Total owned games
  - Total curator dataset entries
  - Total matches found
  - **YOUR DRM FREE GAMES** — the name of each matched game

## Project structure

```
steam-drm-free-checker/
├── get_owned_games.py
├── get_steam_games_data.py
├── main.py
└── data/
    ├── OwnedGames.json        (generated)
    └── SteamGamesData.json    (generated)
```

## Files

| File | Purpose |
|---|---|
| `get_owned_games.py` | Fetches your owned games from the Steam Web API |
| `get_steam_games_data.py` | Scrapes the curator's DRM-free game list |
| `main.py` | Compares the two datasets and reports matches |
| `data/OwnedGames.json` | Generated — your owned games (`appid`, `name`) |
| `data/SteamGamesData.json` | Generated — curator list games |

## Notes

- Keep your Steam Web API key private — don't share it publicly. Regenerate it at https://steamcommunity.com/dev/apikey if it's ever exposed.
- The curator scraper depends on Steam's current page structure/internal endpoint, so it may need adjusting if Steam changes their site.