import json
import sys
from pathlib import Path

from get_owned_games import getGamesJson
from get_steam_games_data import get_steam_data_json

OWNED_GAMES_PATH = Path("data/OwnedGames.json")
STEAM_DATA_PATH = Path("data/SteamGamesData.json")

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def main():
    if not OWNED_GAMES_PATH.exists():
        print(f"{OWNED_GAMES_PATH} not found. Fetching owned games...")
        getGamesJson()

    if not STEAM_DATA_PATH.exists():
        print(f"{STEAM_DATA_PATH} not found. Scraping Steam curator data...")
        get_steam_data_json()

    owned_games = load_json(OWNED_GAMES_PATH)
    steam_data = load_json(STEAM_DATA_PATH)

    # Build a lookup of appids from the Steam games dataset for fast checking
    steam_appids = {entry["appid"] for entry in steam_data}

    matches = []
    for game in owned_games:
        appid = game["appid"]
        if appid in steam_appids:
            matches.append(game)

    print(f"Owned games: {len(owned_games)}")
    print(f"Steam dataset entries: {len(steam_data)}")
    print(f"Total matches found: {len(matches)}")

    if matches:
        print("\nYOUR DRM FREE GAMES:\n")
        for m in matches:
            print(f"{m['name']}")


if __name__ == "__main__":
    main()