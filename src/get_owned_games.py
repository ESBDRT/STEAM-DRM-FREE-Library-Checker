import requests
import json

STEAM_API_KEY = "STEAM WEB API KEY"
STEAM_ID = "STEAM64 ID"

url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"

def getGamesJson():
    params = {
        "key": STEAM_API_KEY,
        "steamid": STEAM_ID,
        "include_appinfo": 1,
        "include_played_free_games": 1,
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()
    games = data.get("response", {}).get("games", [])

    print(f"Found {len(games)} games")

    trimmed = [{"appid": g["appid"], "name": g.get("name")} for g in games]

    with open("data/OwnedGames.json", "w", encoding="utf-8") as f:
        json.dump(trimmed, f, ensure_ascii=False, indent=2)