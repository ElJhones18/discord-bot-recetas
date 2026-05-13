import datetime as dt
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple

import aiohttp
import discord
from discord.ext import commands

from recetario.client import MealDBClient, MealDBError
from recetario.utils import (
    extract_ingredients,
    normalize_text,
    stable_index,
)


PREFIX = "!"
intents = discord.Intents.default()
intents.message_content = True


class RecetarioMagicoBot(commands.Bot):
    def __init__(self) -> None:
        super().__init__(command_prefix=PREFIX, intents=intents, help_command=None)
        self.mealdb: Optional[MealDBClient] = None
        self.http_session: Optional[aiohttp.ClientSession] = None
        self._daily_cache: Dict[str, Dict[str, Any]] = {}

    async def setup_hook(self) -> None:
        self.http_session = aiohttp.ClientSession()
        self.mealdb = MealDBClient(self.http_session)

        # cargar cog con comandos
        from recetario.cogs.recipes import RecipeCog

        await self.add_cog(RecipeCog(self))

    async def close(self) -> None:
        if self.http_session and not self.http_session.closed:
            await self.http_session.close()
        await super().close()

    async def resolve_recipe_candidates(self, ingredients: Sequence[str]) -> List[Dict[str, Any]]:
        if not self.mealdb:
            raise MealDBError("El cliente de TheMealDB no está listo.")

        normalized = [ingredient.lower() for ingredient in ingredients if ingredient.strip()]
        if not normalized:
            return []

        by_ingredient: List[Dict[str, Any]] = []
        for ingredient in normalized:
            by_ingredient.extend(await self.mealdb.filter_by_ingredient(ingredient))

        if by_ingredient:
            grouped: Dict[str, Dict[str, Any]] = {}
            for meal in by_ingredient:
                grouped[str(meal.get("idMeal"))] = meal

            ranked: List[Tuple[int, Dict[str, Any]]] = []
            for meal in grouped.values():
                meal_details = await self.mealdb.lookup_by_id(str(meal.get("idMeal")))
                if not meal_details:
                    continue
                meal_text = normalize_text(
                    " ".join(
                        filter(
                            None,
                            [
                                meal_details.get("strMeal", ""),
                                meal_details.get("strInstructions", ""),
                                meal_details.get("strCategory", ""),
                                meal_details.get("strArea", ""),
                                " ".join(extract_ingredients(meal_details)),
                            ],
                        )
                    )
                )
                score = sum(1 for ingredient in normalized if ingredient in meal_text)
                ranked.append((score, meal_details))

            ranked.sort(key=lambda item: (-item[0], item[1].get("strMeal", "")))
            if ranked:
                return [meal for score, meal in ranked if score > 0] or [meal for _, meal in ranked]

        text_query = " ".join(normalized)
        search_results = await self.mealdb.search_by_name(text_query)
        if search_results:
            return search_results

        fallback: List[Dict[str, Any]] = []
        for ingredient in normalized:
            fallback.extend(await self.mealdb.search_by_name(ingredient))
        return fallback

    async def get_daily_meal(self) -> Dict[str, Any]:
        if not self.mealdb:
            raise MealDBError("El cliente de TheMealDB no está listo.")

        today_key = dt.date.today().isoformat()
        if today_key in self._daily_cache:
            return self._daily_cache[today_key]

        letters = "abcdefghijklmnopqrstuvwxyz"
        letter = letters[stable_index(today_key, len(letters))]
        meals = await self.mealdb.search_by_first_letter(letter)

        if not meals:
            meal = await self.mealdb.random_meal()
            self._daily_cache[today_key] = meal
            return meal

        selected = meals[stable_index(today_key + letter, len(meals))]
        self._daily_cache[today_key] = selected
        return selected

    async def create_fusion_recipe(self, ingredients: Sequence[str]) -> Tuple[str, str, List[str], str]:
        if not self.mealdb:
            raise MealDBError("El cliente de TheMealDB no está listo.")

        ingredient_list = [ingredient for ingredient in ingredients if ingredient.strip()]
        random_meals = [await self.mealdb.random_meal(), await self.mealdb.random_meal()]
        inspiration_names = [meal.get("strMeal", "Receta misteriosa") for meal in random_meals]
        inspiration_ingredients: List[str] = []
        for meal in random_meals:
            inspiration_ingredients.extend(extract_ingredients(meal)[:3])

        fusion_title = (
            f"{random.choice(['Crujiente', 'Mística', 'Solar', 'Cósmica', 'Encantada'])} "
            f"{random.choice(['Fusión', 'Delicia', 'Sorpresa', 'Sinfonía'])} de {' y '.join(ingredient_list[:2] or ['ingredientes'])}"
        )
        description = (
            f"Una receta nacida de mezclar {', '.join(ingredient_list) or 'ingredientes improvisados'} con la esencia de "
            f"{inspiration_names[0]} y {inspiration_names[1]}. El resultado promete aroma de cocina casera, "
            "un toque de caos feliz y una presentación digna de hechizo culinario."
        )
        steps = [
            f"Combina {' y '.join(ingredient_list) or 'los ingredientes disponibles'} con una idea tomada de {inspiration_names[0] }.",
            f"Añade una capa de carácter inspirada en {inspiration_names[1]} y mezcla hasta que huela a victoria.",
            "Sirve con confianza, un poco de humor y un final brillante como si fuera una receta de otro mundo.",
        ]
        if inspiration_ingredients:
            steps.insert(1, f"Integra guiños a ingredientes como {', '.join(inspiration_ingredients[:4])} para darle profundidad mágica.")

        return fusion_title, description, steps, random_meals[0].get("strMealThumb")
