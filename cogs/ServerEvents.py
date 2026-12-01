from discord import app_commands
import discord
from discord.ext import commands
from services.pubgApi import get_ranked_stats, get_client, get_season_id, get_account_id, close_client
from services.RankedParse import create_rankedStats_embeds
from asyncio import to_thread, run as AsyncRun
from services.sql import delete_generator_sql, delete_vc_sql, init_vc_db, insert_generator_sql, update_vc_owner_sql, get_all_generators_sql, get_all_private_vc_ids_sql, insert_private_vc_sql
from services.utils import get_vcgens_ids


class ServerEvents(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.private_vc_ids = set(get_all_private_vc_ids_sql())


    @commands.Cog.listener(name="on_voice_state_update")
    async def add_private_channel(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):

        if member.bot:
            return
        if after.channel is None or before.channel == after.channel:
            return
        if after.channel.id not in get_vcgens_ids(self.bot):
            return


        new_channel = await member.guild.create_voice_channel(name=f"Канал {member.name}", category=after.channel.category, user_limit=8)
        await to_thread(insert_private_vc_sql, channel_id=new_channel.id, owner_id=member.id, user_limit=8)
        self.private_vc_ids.add(new_channel.id)

        try:
            await member.move_to(new_channel)

        except discord.HTTPException:
            self.private_vc_ids.discard(new_channel.id)
            await to_thread(delete_vc_sql, new_channel.id)
            await new_channel.delete()

    @commands.Cog.listener(name="on_voice_state_update")
    async def remove_private_channel(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):

        if member.bot or before.channel is None or before.channel == after.channel:
            return
        print("проверка 1")
        
        channel = before.channel
        if channel.id not in self.private_vc_ids:
            return

        print("проверка 2")

        if len(channel.members) == 0:
            print("проверка 3")
            self.private_vc_ids.discard(channel.id)
            await to_thread(delete_vc_sql, channel.id)
            print("Удаление")
            try:
                await channel.delete()
            except discord.NotFound:
                pass




async def setup(bot):
    await bot.add_cog(ServerEvents(bot))