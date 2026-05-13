from typing import Any, Dict, List

import discord

from recetario.utils import chunk_text, extract_ingredients, extract_steps

MEALDB_IMAGE_PLACEHOLDER = "https://www.themealdb.com/images/media/meals/llcbn01574260722.jpg"


def build_meal_embed(meal: Dict[str, Any], title_prefix: str = "Receta") -> discord.Embed:
    title = meal.get("strMeal") or "Receta sin nombre"
    embed = discord.Embed(
        title=f"{title_prefix}: {title}",
        description=meal.get("strTags") or meal.get("strCategory") or "Una receta deliciosa encontrada en TheMealDB.",
        color=discord.Color.gold(),
        url=meal.get("strSource") or None,
    )
    embed.add_field(name="Categoría", value=meal.get("strCategory") or "No especificada", inline=True)
    embed.add_field(name="Área", value=meal.get("strArea") or "No especificada", inline=True)
    embed.add_field(name="ID", value=str(meal.get("idMeal") or "N/D"), inline=True)

    ingredients = extract_ingredients(meal)
    if ingredients:
        ingredient_chunks = chunk_text([f"• {item}" for item in ingredients])
        embed.add_field(name="Ingredientes", value=ingredient_chunks[0], inline=False)
        for extra_chunk in ingredient_chunks[1:]:
            embed.add_field(name="Ingredientes extra", value=extra_chunk, inline=False)

    instructions = extract_steps(meal.get("strInstructions") or "")
    instruction_chunks = chunk_text([f"{index + 1}. {step}" for index, step in enumerate(instructions)])
    embed.add_field(name="Pasos", value=instruction_chunks[0], inline=False)
    for extra_chunk in instruction_chunks[1:]:
        embed.add_field(name="Pasos extra", value=extra_chunk, inline=False)

    if meal.get("strMealThumb"):
        embed.set_image(url=meal["strMealThumb"])
    else:
        embed.set_image(url=MEALDB_IMAGE_PLACEHOLDER)

    if meal.get("strYoutube"):
        embed.add_field(name="Video", value=meal["strYoutube"], inline=False)

    if meal.get("strSource"):
        embed.set_footer(text=f"Fuente: {meal['strSource']}")
    else:
        embed.set_footer(text="Datos obtenidos desde TheMealDB")

    return embed


def build_help_embed() -> discord.Embed:
    embed = discord.Embed(
        title="Recetario Mágico ✨ - Ayuda",
        description="Bot de recetas que busca ideas deliciosas usando TheMealDB.",
        color=discord.Color.blurple(),
    )
    embed.add_field(
        name="Comandos",
        value=(
            "`!receta <ingredientes>` - Busca recetas por ingredientes.\n"
            "`!random` o `!sorpresa` - Muestra una receta aleatoria.\n"
            "`!diaria` - Devuelve una receta distinta cada día.\n"
            "`!ver <id>` o `!detalle <id>` - Muestra el detalle completo de una receta.\n"
            "`!fusion <ingredientes>` - Crea una receta fusión mágica.\n"
            "`!help` o `!ayuda` - Muestra este panel."
        ),
        inline=False,
    )
    embed.add_field(
        name="Ejemplos",
        value=(
            "`!receta pollo arroz papa`\n"
            "`!ver 52772`\n"
            "`!fusion tomate queso pan`"
        ),
        inline=False,
    )
    embed.set_footer(text="Tip: activa el permiso de mensaje para que responda a palabras como hambre o qué cocino.")
    return embed
