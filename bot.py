import os
from datetime import datetime, timezone

import discord
from discord import app_commands
from discord.ext import commands
from openai import OpenAI


DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

intents = discord.Intents.default()
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
llm_client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


@bot.event
async def on_ready() -> None:
    synced = await bot.tree.sync()
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")
    print(f"Synced {len(synced)} slash command(s)")


@bot.tree.command(name="hey", description="Ask the LLM a question.")
@app_commands.describe(prompt="What you want to ask the LLM")
async def hey(interaction: discord.Interaction, prompt: str) -> None:
    await interaction.response.defer(thinking=True)

    if not llm_client:
        await interaction.followup.send(
            "OPENAI_API_KEY is not configured yet, so I cannot contact the LLM right now."
        )
        return

    response = llm_client.responses.create(
        model=OPENAI_MODEL,
        input=prompt,
    )
    answer = response.output_text.strip() or "The model returned an empty response."
    await interaction.followup.send(answer[:1900])


@bot.tree.command(name="move", description="Move people from one voice channel to another.")
@app_commands.describe(
    from_channel="Source voice channel",
    to_channel="Destination voice channel",
)
async def move(
    interaction: discord.Interaction,
    from_channel: discord.VoiceChannel,
    to_channel: discord.VoiceChannel,
) -> None:
    if not interaction.user.guild_permissions.move_members:
        await interaction.response.send_message(
            "You need the **Move Members** permission to use this command.",
            ephemeral=True,
        )
        return

    members_to_move = [member for member in from_channel.members if not member.bot]

    if not members_to_move:
        await interaction.response.send_message(
            f"No users found in **{from_channel.name}**.", ephemeral=True
        )
        return

    await interaction.response.defer(thinking=True)

    moved_count = 0
    for member in members_to_move:
        await member.move_to(to_channel)
        moved_count += 1

    await interaction.followup.send(
        f"Moved **{moved_count}** member(s) from **{from_channel.name}** to **{to_channel.name}**."
    )


@bot.tree.command(
    name="long", description="See how long a member has been in this server."
)
@app_commands.describe(member="The user to check")
async def long(interaction: discord.Interaction, member: discord.Member) -> None:
    if member.joined_at is None:
        await interaction.response.send_message(
            "I could not determine when that member joined.", ephemeral=True
        )
        return

    now = datetime.now(timezone.utc)
    delta = now - member.joined_at
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, _ = divmod(remainder, 60)

    await interaction.response.send_message(
        f"**{member.display_name}** has been in **{interaction.guild.name}** for "
        f"**{days} days, {hours} hours, and {minutes} minutes**."
    )


if __name__ == "__main__":
    if not DISCORD_TOKEN:
        raise RuntimeError("DISCORD_TOKEN is required.")
    bot.run(DISCORD_TOKEN)
