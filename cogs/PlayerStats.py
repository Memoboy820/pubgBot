from discord import app_commands
import discord
from discord.ext import commands
from services.pubgApi import get_ranked_stats, get_client, get_season_id, get_account_id, close_client
from services.RankedParse import create_rankedStats_embeds
from asyncio import to_thread, run as AsyncRun


class PlayerStatsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        self.client = get_client()
        print("Клиант создан")
        self.season_id = await get_season_id(client=self.client)
        print(f"Айди сезона получен: {self.season_id}")

    async def cog_unload(self):
        await close_client()


    # ранговая стата крутая
    @app_commands.command(name='ranked_stats', description='Ранкед стата игрока за сезон')
    async def rankedstats(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()

        embeds = await create_rankedStats_embeds(client=self.client, seasonId=self.season_id, username=username)
        if embeds is None:
            await interaction.followup.send("Игрок не откалиброван")
        else:
            await interaction.followup.send(embeds=embeds)


async def setup(bot):
    await bot.add_cog(PlayerStatsCog(bot))