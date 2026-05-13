import datetime as dt
import random
from typing import Any

import discord
from discord.ext import commands

from recetario.embeds import build_help_embed, build_meal_embed
from recetario.utils import normalize_text, split_ingredients


class RecipeCog(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self) -> None:
        print(f"Cog recipes cargado para {self.bot.user}.")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        content = normalize_text(message.content)
        triggers = ["hambre", "qué cocino", "que cocino", "tengo hambre", "que puedo cocinar", "cocinar"]
        if any(trigger in content for trigger in triggers):
            replies = [
                "Tu barriga acaba de invocar al gran oráculo culinario. Prueba `!receta` con lo que tengas y vemos magia.",
                "Si la despensa está vacía, el universo responde con `!random`. Si está llena, responde con `!fusion`.",
                "Tengo una corazonada: hoy toca algo delicioso. Escribe `!diaria` o dime ingredientes con `!receta`.",
            ]
            await message.reply(random.choice(replies), mention_author=False)

        await self.bot.process_commands(message)

    @commands.command(name="receta")
    async def receta(self, ctx: commands.Context, *, ingredientes: str) -> None:
        assert getattr(self.bot, "mealdb", None) is not None
        ingredientes_list = split_ingredients(ingredientes)
        async with ctx.typing():
            try:
                candidates = await self.bot.resolve_recipe_candidates(ingredientes_list)
            except Exception as exc:
                await ctx.send(f"⚠️ {exc}")
                return

        if not candidates:
            await ctx.send("No encontré recetas que encajen con esos ingredientes. Prueba con otra combinación o usa `!random`.")
            return

        meal = candidates[0]
        embed = build_meal_embed(meal, title_prefix="Receta sugerida")
        embed.set_author(name="Recetario Mágico ✨")
        await ctx.send(embed=embed)

    @commands.command(name="random", aliases=["sorpresa"])
    async def random_cmd(self, ctx: commands.Context) -> None:
        assert getattr(self.bot, "mealdb", None) is not None
        async with ctx.typing():
            try:
                meal = await self.bot.mealdb.random_meal()
            except Exception as exc:
                await ctx.send(f"⚠️ {exc}")
                return

        embed = build_meal_embed(meal, title_prefix="Receta sorpresa")
        embed.set_author(name="Recetario Mágico ✨")
        await ctx.send(embed=embed)

    @commands.command(name="diaria")
    async def diaria(self, ctx: commands.Context) -> None:
        async with ctx.typing():
            try:
                meal = await self.bot.get_daily_meal()
            except Exception as exc:
                await ctx.send(f"⚠️ {exc}")
                return

        embed = build_meal_embed(meal, title_prefix="Receta del día")
        embed.set_author(name="Recetario Mágico ✨")
        embed.set_footer(text=f"Receta elegida para {dt.date.today().strftime('%d/%m/%Y')}")
        await ctx.send(embed=embed)

    @commands.command(name="ver", aliases=["detalle"])
    async def ver(self, ctx: commands.Context, meal_id: str) -> None:
        assert getattr(self.bot, "mealdb", None) is not None
        async with ctx.typing():
            try:
                meal = await self.bot.mealdb.lookup_by_id(meal_id)
            except Exception as exc:
                await ctx.send(f"⚠️ {exc}")
                return

        if not meal:
            await ctx.send("No encontré una receta con ese ID.")
            return

        embed = build_meal_embed(meal, title_prefix="Detalle de receta")
        embed.set_author(name="Recetario Mágico ✨")
        await ctx.send(embed=embed)

    @commands.command(name="fusion")
    async def fusion(self, ctx: commands.Context, *, ingredientes: str) -> None:
        ingredientes_list = split_ingredients(ingredientes)
        if not ingredientes_list:
            await ctx.send("Dime algunos ingredientes para crear la fusión mágica.")
            return

        async with ctx.typing():
            try:
                title, description, steps, image_url = await self.bot.create_fusion_recipe(ingredientes_list)
            except Exception as exc:
                await ctx.send(f"⚠️ {exc}")
                return

        embed = discord.Embed(
            title=f"Receta fusión: {title}",
            description=description,
            color=discord.Color.magenta(),
        )
        embed.add_field(name="Ingredientes base", value="\n".join(f"• {item}" for item in ingredientes_list), inline=False)
        embed.add_field(name="Preparación mágica", value="\n".join(f"{index + 1}. {step}" for index, step in enumerate(steps)), inline=False)
        embed.set_image(url=image_url)
        embed.set_author(name="Recetario Mágico ✨")
        await ctx.send(embed=embed)

    @commands.command(name="help", aliases=["ayuda"])
    async def help_cmd(self, ctx: commands.Context) -> None:
        await ctx.send(embed=build_help_embed())
