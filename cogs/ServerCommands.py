from discord import app_commands
import discord
from discord.ext import commands
from services.pubgApi import get_ranked_stats, get_client, get_season_id, get_account_id, close_client
from services.RankedParse import create_rankedStats_embeds
from asyncio import to_thread, run as AsyncRun
from services.sql import delete_all_generator_sql, delete_vc_sql, init_vc_db, insert_generator_sql, update_vc_owner_sql, get_all_generators_sql



class ServerCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        init_vc_db(self)
        self.vc_gens_ids = set(get_all_generators_sql(self))

    @app_commands.has_permissions(administrator=True)
    @app_commands.command(name="set_private_vc", description="Задать генератор приватного голосового канала")
    @app_commands.checks.cooldown(1, 3, key=lambda i: i.user.id)
    async def setprivatevc(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        try:
            if interaction.user.voice is None:
                await interaction.followup.send("Зайдите в голосовой канал чтобы использовать комманду", ephemeral=True)
                return

            channel = interaction.user.voice.channel

            try:
                await to_thread(insert_generator_sql, self, interaction.user.voice.channel.id)
                self.vc_gens_ids.add(channel.id)

            except Exception as e:
                await interaction.followup.send("Не удалось задать канал, попробуйте еще раз")
                print("[VCGEN] - ", e)
                return
            
            await interaction.followup.send(f"Успешно: {channel.name} теперь является генератором войсов", ephemeral=True)
            

        except app_commands.errors.MissingPermissions:
            await interaction.followup.send("Нехватает прав", ephemeral=True)
        except app_commands.errors.CommandOnCooldown:
            await interaction.followup.send("Комманда на кд || 3 сек ||", ephemeral=True)





    @app_commands.has_permissions(administrator=True)
    @app_commands.command(name="ids")
    @app_commands.checks.cooldown(1, 3, key=lambda i: i.user.id)
    async def ids(self, interaction: discord.Interaction):
        try:
            await interaction.response.defer(ephemeral=True)

            ids = await to_thread(get_all_generators_sql, self)

            await interaction.followup.send(ids)


        except app_commands.errors.MissingPermissions:
            await interaction.followup.send("Нехватает прав", ephemeral=True)
        except app_commands.errors.CommandOnCooldown:
            await interaction.followup.send("Комманда на кд || 3 сек ||", ephemeral=True)








    @app_commands.has_permissions(administrator=True)
    @app_commands.command(name="remove_all_private_vc_generators")
    @app_commands.checks.cooldown(1, 3, key=lambda i: i.user.id)
    async def remove_pvc_gens(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        try:
            await to_thread(delete_all_generator_sql)
            await interaction.followup.send("Удалены все генераторы голосовых каналов", ephemeral=True)
            self.vc_gens_ids.clear()
        except Exception as e:
            await interaction.followup.send("Не удалось удалить генераторы голосовых каналов, попробуйте позже", ephemeral=True)
            print(f"[RMV PVC] - {e}")


        except app_commands.errors.MissingPermissions:
            await interaction.followup.send("Нехватает прав", ephemeral=True)
        except app_commands.errors.CommandOnCooldown:
            await interaction.followup.send("Комманда на кд || 3 сек ||", ephemeral=True)












async def setup(bot):
    await bot.add_cog(ServerCommands(bot))