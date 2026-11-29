import requests
import urllib3
import dotenv
import httpx
from asyncio import run
import os

dotenv.load_dotenv()

key = os.getenv("PUBG_KEY")



_client: httpx.AsyncClient | None = None

def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(
            base_url="https://api.pubg.com/shards",
            headers = {
            "Authorization": f"Bearer {key}",
            "Accept": "application/vnd.api+json",
    },
            timeout=httpx.Timeout(10.0),
            follow_redirects=True,
        )
    return _client

async def close_client():
    global _client
    if _client is not None and not _client.is_closed:
        await _client.aclose()
    _client = None



async def get_account_id(client: httpx.AsyncClient, username: str) -> str:

    response = await client.get(
        url=f"/steam/players",
        headers={
            "Authorization": f"Bearer {key}",
            "Accept": "application/vnd.api+json"
        },
        params={"filter[playerNames]": username}
    )

    if response.status_code != 200:
        return None 
    data = response.json()
    player_id = data["data"][0]["id"]
    print(player_id)
    return player_id


async def get_season_id(client: httpx.AsyncClient) -> str:
        
    response = await client.get(
        url=f"/steam/seasons",
        headers={
            "Authorization": f"Bearer {key}",
            "Accept": "application/vnd.api+json"
        },
    )

    if response.status_code != 200:
        return None 
    data = response.json()
    season_id = data["data"][0]["id"]
    print(season_id)
    return season_id


async def get_ranked_stats(client: httpx.AsyncClient, accountId: str, seasonId: str) -> httpx.Response:

    response = await client.get(
        url=f"/steam/players/{accountId}/seasons/{seasonId}/ranked",
        headers={
            "Authorization": f"Bearer {key}",
            "Accept": "application/vnd.api+json"
        },
    )

    if response.status_code != 200:
        return None
    print(response.json())
    return response







