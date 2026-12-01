from bot import bot

def get_vcgens_ids(bot)-> list[int]:
    ServCom = bot.get_cog("ServerCommands")
    if ServCom:
        ids = [int(x) for x in ServCom.vc_gens_ids if x]
        return ids
    else:
        return None