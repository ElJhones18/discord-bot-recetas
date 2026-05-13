# Recetario Mágico

Bot de Discord hecho con `discord.py` que recomienda recetas usando la API de TheMealDB.

## Qué hace

- Busca recetas según ingredientes con `!receta`.
- Devuelve una receta aleatoria con `!random` o `!sorpresa`.
- Muestra una receta distinta cada día con `!diaria`.
- Enseña todos los detalles de una receta con `!ver <id>` o `!detalle <id>`.
- Crea una receta fusión divertida con `!fusion <ingredientes>`.
- Responde con un mensaje simpático si detecta palabras como hambre o qué cocino.

## Instalación

1. Crea y activa un entorno virtual
2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

3. Crea el archivo `.env` y coloca el token que se encuentra [aqui](https://docs.google.com/document/d/1NVzvLmgBinAtSFI__zwJdJ_JPJdRx01keali4EVT8c0/edit?usp=sharing)

```env
DISCORD_TOKEN=token
```

4. Ejecuta el bot

```bash
python bot.py
```

5. Invita el bot a un servidor:

```
https://discord.com/oauth2/authorize?client_id=1502696613922078720&permissions=8515702525261888&integration_type=0&scope=bot+applications.commands
```

## Comandos

### `!receta <ingredientes>`

Ejemplo:

```text
!receta pollo arroz papa
```

Busca recetas que encajen con los ingredientes. El bot combina búsquedas por ingrediente con consultas de texto para intentar encontrar el mejor resultado posible.

### `!random` o `!sorpresa`

Devuelve una receta aleatoria desde TheMealDB.

### `!diaria`

Genera una receta diferente cada día usando la fecha como semilla lógica. Si no hay resultados para la letra del día, usa una receta aleatoria como respaldo.

### `!ver <id>` o `!detalle <id>`

Ejemplo:

```text
!ver 52772
```

Muestra toda la información disponible de una receta por ID:

- nombre
- categoría
- área
- ingredientes
- pasos
- imagen
- video o fuente si existen

### `!fusion <ingredientes>`

Ejemplo:

```text
!fusion tomate queso pan
```

Crea una receta inventada con tono creativo, mezclando los ingredientes del usuario con inspiración de dos recetas aleatorias de TheMealDB.

### `!help` o `!ayuda`

Muestra el panel de ayuda con todos los comandos.

## Comportamiento extra

Si el usuario escribe expresiones como:

- hambre
- tengo hambre
- qué cocino
- que cocino
- que puedo cocinar

el bot responde con frases divertidas y sugiere comandos útiles.

## Cómo funciona la búsqueda de recetas

La API de TheMealDB ofrece varias rutas útiles:

- `filter.php?i=ingrediente` para filtrar por ingrediente.
- `search.php?s=texto` para buscar por nombre o texto.
- `lookup.php?i=id` para ver el detalle completo.
- `random.php` para una receta aleatoria.

El bot usa una estrategia híbrida:

1. Primero busca por ingredientes.
2. Luego consulta el detalle de las recetas encontradas.
3. Si hace falta, intenta una búsqueda textual con `search.php`.
4. Si no hay resultados, avisa al usuario con un mensaje claro.

### Nota técnica

El proyecto usa `aiohttp` para no bloquear el loop de Discord cuando consulta TheMealDB. También incluye manejo básico de errores para fallos de red, tiempos de espera y respuestas vacías.
