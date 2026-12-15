
import discord
from discord import app_commands
from discord.ext import commands
import subprocess
import os
import uuid

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"FigBot conectado como {bot.user}")

@bot.tree.command(
    name="criarfigurinha",
    description="Transforma um vídeo em animação com áudio"
)
async def criarfigurinha(
    interaction: discord.Interaction,
    video: discord.Attachment
):
    await interaction.response.defer()

    if not video.content_type or not video.content_type.startswith("video/"):
        await interaction.followup.send("Envie um vídeo válido.")
        return

    nome = str(uuid.uuid4())
    entrada = nome + ".mp4"
    saida = nome + "_figbot.mp4"

    try:
        await video.save(entrada)

        resultado = subprocess.run([
            "ffmpeg", "-y",
            "-i", entrada,
            "-t", "10",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-c:a", "aac",
            "-movflags", "+faststart",
            saida
        ], capture_output=True)

        if resultado.returncode != 0:
            await interaction.followup.send("Não consegui converter esse vídeo.")
            return

        await interaction.followup.send(
            content="Sua animação com áudio está pronta! 🔊",
            file=discord.File(saida)
        )

    except Exception as erro:
        await interaction.followup.send("Erro ao processar o vídeo.")
        print(erro)

    finally:
        for arquivo in [entrada, saida]:
            if os.path.exists(arquivo):
                os.remove(arquivo)

if not TOKEN:
    raise RuntimeError("Configure a variável DISCORD_TOKEN.")

bot.run(TOKEN)
