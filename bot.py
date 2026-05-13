"""Lanzador minimal para Recetario Mágico."""

import os
from dotenv import load_dotenv

from recetario.bot_core import RecetarioMagicoBot


load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")


def main() -> None:
    if not TOKEN:
        raise RuntimeError("Falta DISCORD_TOKEN en el archivo .env.")
    bot = RecetarioMagicoBot()
    bot.run(TOKEN)


if __name__ == "__main__":
    main()