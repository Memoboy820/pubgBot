import discord
import httpx
from services.pubgApi import get_account_id, get_ranked_stats

def _build_rank(s: dict) -> dict:
    cur = s.get("currentTier") or {}
    best = s.get("bestTier") or {}

    return {
        "tier": cur.get("tier"),
        "subtier": cur.get("subTier"),
        "rp": s.get("currentRankPoint", 0),
        "best_tier": best.get("tier"),
        "best_subtier": best.get("subTier"),
        "best_rp": s.get("bestRankPoint", 0),
    }


def _build_stats(s: dict) -> dict:
    kills = s.get("kills", 0)
    deaths = s.get("deaths", 0)
    assists = s.get("assists", 0)
    rounds = s.get("roundsPlayed", 0)
    damage = s.get("damageDealt", 0)

    return {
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


def _merge_modes(modes: dict) -> dict:
    """Склеивает сырые данные всех режимов в один словарь в формате API."""
    if not modes:
        return {}

    stats = list(modes.values())
    rounds = sum(s.get("roundsPlayed", 0) for s in stats)
    wins = sum(s.get("wins", 0) for s in stats)
    kills = sum(s.get("kills", 0) for s in stats)
    headshots = sum(s.get("headshotKills", 0) for s in stats)

    def weighted(key: str) -> float:
        if not rounds:
            return 0
        return sum(s.get(key, 0) * s.get("roundsPlayed", 0) for s in stats) / rounds

    return {
        "roundsPlayed": rounds,
        "wins": wins,
        "winRatio": wins / rounds if rounds else 0,
        "top10Ratio": weighted("top10Ratio"),
        "avgRank": weighted("avgRank"),
        "avgSurvivalTime": weighted("avgSurvivalTime"),

        "kills": kills,
        "deaths": sum(s.get("deaths", 0) for s in stats),
        "assists": sum(s.get("assists", 0) for s in stats),
        "damageDealt": sum(s.get("damageDealt", 0) for s in stats),
        "headshotKills": headshots,
        "headshotKillRatio": headshots / kills if kills else 0,
        "dBNOs": sum(s.get("dBNOs", 0) for s in stats),
        "revives": sum(s.get("revives", 0) for s in stats),
        "teamKills": sum(s.get("teamKills", 0) for s in stats),
    }


def parse_ranked(resp: dict) -> dict:
    data = resp.get("data")
    if not data:
        raise ValueError("Некорректный ответ API")

    modes = data.get("attributes", {}).get("rankedGameModeStats", {})
    if not modes:
        return {}

    top = max(modes.values(), key=lambda s: s.get("currentRankPoint", 0))
    top_best = max(modes.values(), key=lambda s: s.get("bestRankPoint", 0))

    rank = _build_rank({
        "currentTier": top.get("currentTier"),
        "currentRankPoint": top.get("currentRankPoint", 0),
        "bestTier": top_best.get("bestTier"),
        "bestRankPoint": top_best.get("bestRankPoint", 0),
    })

    return {
        "overall": {**rank, **_build_stats(_merge_modes(modes))},
        "modes": {mode: _build_stats(s) for mode, s in modes.items()},
    }




async def create_rankedStats_embeds(client: httpx.AsyncClient, seasonId: str, username: str):
    userId = await get_account_id(client=client, username=username)

    response = await get_ranked_stats(client=client, accountId=userId, seasonId=seasonId)
    if response is None:
        return None

    result = parse_ranked(resp=response.json())
    if not result:
        return None

    overall = result["overall"]
    by_mode = result["modes"]

    startEmbed = discord.Embed(
        title=username,
        description="Общая ранговая статистика:",
        color=0xFF0000
    )
    embeds = [startEmbed]

    for mode in by_mode:
        embeds.append(discord.Embed(title=mode, description="Ранговая стата режима:", color=0xFF0000))

    all_data = [overall] + list(by_mode.values())

    for i, (embed, data) in enumerate(zip(embeds, all_data)):
        if i == 0:
            embed.add_field(
                name="Ранг:",
                value="```\n"f"ТИР: {data['tier']} {data['subtier']}\nРП: {data['rp']}""```", inline=True
            )
            embed.add_field(
                name="Лучшие показатели ранга:",
                value="```\n"f"ТИР: {data['best_tier']} {data['best_subtier']}\nРП: {data['best_rp']}""```", inline=True
            )
            embed.add_field(name="\u200b", value="\u200b", inline=True) # забить 3й слот ембеда чтоб остальное красиво вниз упало

        embed.add_field(
            name="Показатели:",
            value=(
                "```\n"
                f"КД: {data['kd']}\n"
                f"КДА: {data['kda']}\n"
                f"С. Урон: {data['avg_damage']}\n"
                f"ВинРейт: {data['win_ratio'] * 100:.1f}%\n"
                f"Топ-10: {data['top10_ratio'] * 100:.1f}%\n"
                f"ХедШоты: {data['headshot_ratio'] * 100:.1f}%\n"
                f"Ср. Место: {data['avg_rank']:.1f}\n"
                f"Ср. Выживание: {data['avg_survival'] / 60:.1f} мин"
                "```"
            ), inline=True
        )
        embed.add_field(
            name="Общая статистика:",
            value=(
                "```\n"
                f"Матчей: {data['rounds']}\n"
                f"Побед: {data['wins']}\n"
                f"Убийств: {data['kills']}\n"
                f"Смертей: {data['deaths']}\n"
                f"Ассистов: {data['assists']}\n"
                f"Нокаутов: {data['dbnos']}\n"
                f"Поднятий: {data['revives']}"
                "```"
            ), inline=True
        )

    return embeds
    

