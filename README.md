# Tetris — Darkness Edition

Un Tetris oscuro y atmosférico construido con Python y pygame, con récords, sistema de partículas, música por nivel y soporte para 5 idiomas.

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?style=flat-square)
![Pygame](https://img.shields.io/badge/Pygame-2.6-darkred?style=flat-square)
![Licencia](https://img.shields.io/badge/Licencia-MIT-purple?style=flat-square)

---

## Características

- **Estética dark/emo** — paleta oscura con violeta, rojo sangre y partículas de neón
- **Récords** — guardados localmente con nombre del jugador
- **Efectos de partículas** — explosiones al limpiar líneas y al perder
- **Música por nivel** — agrega tus propios MP3 y el juego los cambia automáticamente
- **5 idiomas** — Español, English, Deutsch, Français, Русский
- **Banderas reales** — dibujadas con pygame, sin dependencia de emojis

---

## Requisitos

- Python **3.11** o **3.12** *(no compatible con 3.14 aún)*
- pip

---

## Instalación

### 1. Clona el repositorio

```bash
git clone https://github.com/TU_USUARIO/tetris-dark.git
cd tetris-dark
```

### 2. Instala las dependencias

```bash
pip install pygame
```

### 3. Lanza el juego

```bash
python main.py
```

---

## Agregar música

Coloca tus archivos MP3 en `assets/music/` con estos nombres:

| Archivo | Se activa en nivel |
|---------|-------------------|
| `level_1.mp3` | Nivel 1 |
| `level_2.mp3` | Nivel 3 |
| `level_3.mp3` | Nivel 5 |
| `level_4.mp3` | Nivel 7 |
| `level_5.mp3` | Nivel 9 |
| `level_6.mp3` | Nivel 11 |
| `level_7.mp3` | Nivel 13 |

Formatos compatibles: `.mp3` `.ogg` `.wav`

> No es obligatorio tener los 7 archivos. Si falta alguno, se repite el último disponible.

### ¿Dónde conseguir música legal?

Las canciones no están incluidas en el repositorio por derechos de autor.
Puedes usar música libre de derechos de estos sitios:

| Sitio | Tipo |
|-------|------|
| [freemusicarchive.org](https://freemusicarchive.org) | Variado |
| [pixabay.com/music](https://pixabay.com/music) | Moderno, electrónico |
| [incompetech.com](https://incompetech.com) | Orquestal |
| [beepbox.co](https://beepbox.co) | Chiptune (crea la tuya) |

Descarga, renombra a `level_1.mp3`, `level_2.mp3`... y pégalos en `assets/music/`.

---

## Controles

| Tecla | Acción |
|-------|--------|
| `← →` | Mover pieza |
| `↑` | Rotar |
| `↓` | Bajar suavemente |
| `Espacio` | Caída instantánea |
| `P` | Pausar |
| `M` | Silenciar / activar música |
| `ESC` | Volver al menú |

---

## .gitignore recomendado

Si vas a hacer un fork o publicar tu propia versión, crea un `.gitignore` con esto:

```
data/local_records.json
data/prefs.json
__pycache__/
*.pyc
*.pyo
.env
assets/music/*.mp3
assets/music/*.ogg
assets/music/*.wav
assets/fonts/*.ttf
assets/fonts/*.otf
assets/sounds/*.wav
assets/sounds/*.ogg
```

---

## Idiomas disponibles

| Idioma | Código |
|--------|--------|
| 🇪🇸 Español | `es` |
| 🇬🇧 English | `en` |
| 🇩🇪 Deutsch | `de` |
| 🇫🇷 Français | `fr` |
| 🇷🇺 Русский | `ru` |

El idioma seleccionado se guarda automáticamente entre sesiones.

---

## Licencia

MIT — úsalo, modifícalo y compártelo libremente.
