import discord
from discord.ext import commands
import dotenv
import os
from services.utils import on_tree_error

dotenv.load_dotenv()

TOKEN = os.getenv("TOKEN")
GUILD_ID = os.getenv("MY_GUILD_ID")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!",
                    intents=intents,
                    case_insensitive=True,
                    allowed_mentions=discord.AllowedMentions(everyone=True),
                    )
bot.tree.on_error = on_tree_error




async def setup_hook():
    await bot.load_extension("cogs.PlayerStats")
    await bot.load_extension("cogs.ServerCommands")
    await bot.load_extension("cogs.ServerEvents")


    guild = discord.Object(id=GUILD_ID)

    global_synced = await bot.tree.sync()
    print("Global:", [cmd.name for cmd in global_synced])

    bot.tree.copy_global_to(guild=guild)
    guild_synced = await bot.tree.sync(guild=guild)
    print("Guild:", [cmd.name for cmd in guild_synced])

bot.setup_hook = setup_hook

@bot.event
async def on_ready():

    print(f"Залогинился как {bot.user}")




bot.run(TOKEN)