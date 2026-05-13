import asyncio
from typing import Any, Dict, List, Optional

import aiohttp

API_BASE = "https://www.themealdb.com/api/json/v1/1"


class MealDBError(RuntimeError):
    pass


class MealDBClient:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session = session

    async def _fetch_json(self, path: str, params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        url = f"{API_BASE}/{path}"
        try:
            async with self.session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=15)) as response:
                response.raise_for_status()
                payload = await response.json()
        except aiohttp.ClientError as exc:
            raise MealDBError("No se pudo conectar con TheMealDB.") from exc
        except asyncio.TimeoutError as exc:
            raise MealDBError("TheMealDB tardó demasiado en responder.") from exc

        if not isinstance(payload, dict):
            raise MealDBError("Respuesta inválida desde TheMealDB.")
        return payload

    async def search_by_name(self, query: str) -> List[Dict[str, Any]]:
        payload = await self._fetch_json("search.php", {"s": query})
        return payload.get("meals") or []

    async def filter_by_ingredient(self, ingredient: str) -> List[Dict[str, Any]]:
        payload = await self._fetch_json("filter.php", {"i": ingredient})
        return payload.get("meals") or []

    async def lookup_by_id(self, meal_id: str) -> Optional[Dict[str, Any]]:
        payload = await self._fetch_json("lookup.php", {"i": meal_id})
        meals = payload.get("meals") or []
        return meals[0] if meals else None

    async def random_meal(self) -> Dict[str, Any]:
        payload = await self._fetch_json("random.php")
        meals = payload.get("meals") or []
        if not meals:
            raise MealDBError("No se pudo obtener una receta aleatoria.")
        return meals[0]

    async def search_by_first_letter(self, letter: str) -> List[Dict[str, Any]]:
        payload = await self._fetch_json("search.php", {"f": letter})
        return payload.get("meals") or []
