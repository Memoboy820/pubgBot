from discord import app_commands
import discord
from discord.ext import commands
from services.pubgApi import get_ranked_stats, get_client, get_season_id, get_account_id, close_client
from services.discord import create_rankedStats_embed
from asyncio import to_thread, run as AsyncRun


class PlayerStatsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def cog_unload(self):
        self.client = AsyncRun(to_thread(get_client))
        print("Клиант создан")
        self.season_id = AsyncRun(to_thread(get_season_id))
        print(f"Айди сезона получен: {self.season_id}")



    @app_commands.command(name='ranked_stats', description='Ранкед стата игрока за сезон')
    async def rankedstats(self, interaction: discord.Interaction, username: str):
        await interaction.response.defer()

        embed = create_rankedStats_embed(client=self.client, seasonId=self.season_id, username=username)

        await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(PlayerStatsCog(bot))