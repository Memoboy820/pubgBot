from discord import app_commands
import discord
from discord.ext import commands
from services.pubgApi import get_ranked_stats, get_client, get_season_id, get_account_id, close_client
from services.RankedParse import create_rankedStats_embeds
from asyncio import to_thread, run as AsyncRun
from services.sql import delete_generator_sql, delete_vc_sql, init_vc_db, insert_generator_sql, update_vc_owner_sql, get_all_generators_sql


class ServerEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot


    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        print(f"{member.name} зашел в войс {after.channel.name}")

        if member.bot:
            return
        
        ServCom = self.bot.get_cog("ServerCommands")
        if ServCom:
            ids = [int(x) for x in ServCom.vc_gens_ids if x]
        else:
            return

        print("получены данные с кога")

        if after.channel is not None and before.channel != after.channel and after.channel.id in ids:
            print("проверка пройдена")
            new_channel = await member.guild.create_voice_channel(name=f"Канал {member.name}", category=after.channel.category, user_limit=8)

            await member.move_to(new_channel)





async def setup(bot):
    await bot.add_cog(ServerEvents(bot))