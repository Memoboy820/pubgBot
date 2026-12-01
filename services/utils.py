import discord
from discord import app_commands

def get_vcgens_ids(bot)-> list[int]:
    ServCom = bot.get_cog("ServerCommands")
    if ServCom:
        ids = [int(x) for x in ServCom.vc_gens_ids if x]
        return ids
    else:
        return None

async def on_tree_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if isinstance(error, app_commands.MissingPermissions):
        text = "не хватает прав"
    elif isinstance(error, app_commands.CommandOnCooldown):
        text = f"команда на кд, подождите {error.retry_after:.1f} сек"
    else:
        raise error

    if interaction.response.is_done():
        await interaction.followup.send(text, ephemeral=True)
    else:
        await interaction.response.send_message(text, ephemeral=True)