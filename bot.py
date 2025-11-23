import os
import aiohttp
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("TOKEN")  # bot token from host's env vars

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


async def fetch_json(session, url, params=None):
    async with session.get(url, params=params) as r:
        return await r.json()


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.tree.sync()
    print("Commands synced.")


# -----------------------
#  ROBLOX COMMANDS
# -----------------------

@bot.tree.command(name="roblox_user", description="Fetch Roblox user info from username")
@app_commands.describe(username="Roblox username")
async def roblox_user(interaction: discord.Interaction, username: str):
    await interaction.response.defer()

    async with aiohttp.ClientSession() as session:
        url = f"https://users.roblox.com/v1/users/by-username/{username}"
        data = await fetch_json(session, url)

        if "id" not in data:
            return await interaction.followup.send("User not found.")

        user_id = data["id"]
        created = data.get("created", "Unknown")

        embed = discord.Embed(title=f"Roblox User: {username}")
        embed.add_field(name="User ID", value=user_id)
        embed.add_field(name="Created", value=created)

        # avatar thumbnail
        t_url = "https://thumbnails.roblox.com/v1/users/avatar"
        params = {
            "userIds": user_id,
            "size": "420x420",
            "format": "Png",
            "isCircular": "false",
        }
        thumb = await fetch_json(session, t_url, params=params)
        try:
            embed.set_thumbnail(url=thumb["data"][0]["imageUrl"])
        except Exception:
            pass

        await interaction.followup.send(embed=embed)


@bot.tree.command(name="roblox_avatar", description="Fetch Roblox avatar thumbnail")
@app_commands.describe(target="Roblox username or ID")
async def roblox_avatar(interaction: discord.Interaction, target: str):
    await interaction.response.defer()

    async with aiohttp.ClientSession() as session:
        if target.isdigit():
            user_id = int(target)
        else:
            u = await fetch_json(session, f"https://users.roblox.com/v1/users/by-username/{target}")
            if "id" not in u:
                return await interaction.followup.send("User not found.")
            user_id = u["id"]

        # fetch avatar
        t_url = "https://thumbnails.roblox.com/v1/users/avatar"
        params = {
            "userIds": user_id,
            "size": "720x720",
            "format": "Png",
            "isCircular": "false",
        }
        thumb = await fetch_json(session, t_url, params=params)

        embed = discord.Embed(title=f"Avatar: {target}")
        embed.set_image(url=thumb["data"][0]["imageUrl"])
        await interaction.followup.send(embed=embed)


@bot.tree.command(name="roblox_asset", description="Fetch info about a Roblox asset")
@app_commands.describe(asset_id="Roblox Asset ID")
async def roblox_asset(interaction: discord.Interaction, asset_id: int):
    await interaction.response.defer()

    async with aiohttp.ClientSession() as session:
        t_url = "https://thumbnails.roblox.com/v1/assets"
        params = {
            "assetIds": asset_id,
            "size": "420x420",
            "format": "Png",
            "isCircular": "false",
        }
        thumb = await fetch_json(session, t_url, params=params)

        embed = discord.Embed(title=f"Roblox Asset {asset_id}")
        try:
            embed.set_image(url=thumb["data"][0]["imageUrl"])
        except Exception:
            pass

        await interaction.followup.send(embed=embed)


# -----------------------
#  DISCORD AVATAR COMMAND
# -----------------------

@bot.tree.command(name="avatar", description="Get a Discord user's avatar")
@app_commands.describe(user="Select a user")
async def avatar(interaction: discord.Interaction, user: discord.User):
    embed = discord.Embed(title=f"{user}'s Avatar")
    embed.set_image(url=user.avatar.url if user.avatar else user.default_avatar.url)
    await interaction.response.send_message(embed=embed)


bot.run(TOKEN)
