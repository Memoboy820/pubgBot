import discord
import httpx
from services.pubgApi import get_account_id, get_ranked_stats

def parse_ranked(resp: dict) -> dict:
    data = resp.get("data")
    if not data:
        raise ValueError("Некорректный ответ API")

    modes = data.get("attributes", {}).get("rankedGameModeStats", {})
    result = {}

    for mode, s in modes.items():
        cur = s.get("currentTier") or {}
        best = s.get("bestTier") or {}

        kills = s.get("kills", 0)
        deaths = s.get("deaths", 0)
        assists = s.get("assists", 0)
        rounds = s.get("roundsPlayed", 0)
        damage = s.get("damageDealt", 0)

        result[mode] = {
            "tier": cur.get("tier"),
            "subtier": cur.get("subTier"),
            "rp": s.get("currentRankPoint", 0),
            "best_tier": best.get("tier"),
            "best_subtier": best.get("subTier"),
            "best_rp": s.get("bestRankPoint", 0),

            "rounds": rounds,
            "wins": s.get("wins", 0),
            "win_ratio": s.get("winRatio", 0),
            "top10_ratio": s.get("top10Ratio", 0),
            "avg_rank": s.get("avgRank", 0),
            "avg_survival": s.get("avgSurvivalTime", 0),

            "kills": kills,
            "deaths": deaths,
            "assists": assists,
            "kd": round(kills / max(deaths, 1), 2),
            "kda": round((kills + assists) / max(deaths, 1), 2),
            "avg_damage": round(damage / max(rounds, 1), 1),
            "headshot_kills": s.get("headshotKills", 0),
            "headshot_ratio": s.get("headshotKillRatio", 0),
            "dbnos": s.get("dBNOs", 0),
            "revives": s.get("revives", 0),
            "team_kills": s.get("teamKills", 0),
        }

    return result



async def create_rankedStats_embed(client: httpx.AsyncClient, seasonId: str, username: str):
    embed = discord.Embed(
        title=username,
        description="Ранговая стата:"
    )

    userId = await get_account_id(client=client, username=username)

    response = await get_ranked_stats(client=client, accountId=userId, seasonId=seasonId)

    data = parse_ranked(resp=response.json())
    if data is None:
        return None

    embed.add_field(
        name="Ранг:",
        value=f"ТИР: {data['tier']} {data['subtier']}\nРП: {data['rp']}",
    )
    embed.add_field(
        name="Лучшие показатели ранга:",
        value=f"ТИР: {data['best_tier']} {data['best_subtier']}\nРП: {data['best_rp']}",
    )
    embed.add_field(
        name="Показатели:",
        value=(
            f"КД: {data['kd']}\n"
            f"КДА: {data['kda']}\n"
            f"СР. УРОН: {data['avg_damage']}\n"
            f"ВИНРЕЙТ: {data['win_ratio'] * 100:.1f}%\n"
            f"ТОП-10: {data['top10_ratio'] * 100:.1f}%\n"
            f"ХЕДШОТЫ: {data['headshot_ratio'] * 100:.1f}%\n"
            f"СР. МЕСТО: {data['avg_rank']:.1f}\n"
            f"СР. ВЫЖИВАНИЕ: {data['avg_survival'] / 60:.1f} мин"
        ),
    )
    embed.add_field(
        name="Общая статистика:",
        value=(
            f"МАТЧЕЙ: {data['rounds']}\n"
            f"ПОБЕД: {data['wins']}\n"
            f"УБИЙСТВ: {data['kills']}\n"
            f"СМЕРТЕЙ: {data['deaths']}\n"
            f"АССИСТОВ: {data['assists']}\n"
            f"НОКАУТОВ: {data['dbnos']}\n"
            f"ПОДНЯЛ: {data['revives']}"
        ),
    )

    return embed
    
    

