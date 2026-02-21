import random
import math
import pygame
from settings import (
    CELL, COLS, PARTICLE_COUNT, PARTICLE_LIFETIME,
    PARTICLE_SPEED_MAX, PARTICLE_SIZE_MAX, COL_ACCENT, COL_ACCENT2
)

SPARK_COLORS = [
    (220,   0,  80),
    (180,   0, 220),
    (255, 100, 150),
    (0,   180, 220),
    (200, 160,   0),
    (255, 255, 255),
    (120,   0, 200),
]


class Particle:
    __slots__ = ["x", "y", "vx", "vy", "color", "size",
                 "life", "max_life", "gravity"]

    def __init__(self, x: float, y: float, color: tuple):
        angle  = random.uniform(0, 2 * math.pi)
        speed  = random.uniform(0.5, PARTICLE_SPEED_MAX)
        self.x       = x
        self.y       = y
        self.vx      = math.cos(angle) * speed
        self.vy      = math.sin(angle) * speed - random.uniform(0, 2)
        self.color   = color
        self.size    = random.uniform(2, PARTICLE_SIZE_MAX)
        self.life    = PARTICLE_LIFETIME
        self.max_life= PARTICLE_LIFETIME
        self.gravity = random.uniform(0.08, 0.18)

    def update(self) -> bool:
        """Retorna False cuando la partícula muere."""
        self.x  += self.vx
        self.y  += self.vy
        self.vy += self.gravity
        self.vx *= 0.97
        self.life -= 1
        return self.life > 0

    def draw(self, surface: pygame.Surface, ox: int, oy: int):
        ratio = self.life / self.max_life
        alpha = int(255 * ratio)
        size  = max(1, int(self.size * ratio))

        r, g, b = self.color
        color = (
            min(255, int(r * ratio + 40)),
            min(255, int(g * ratio)),
            min(255, int(b * ratio + 20)),
        )

        cx = int(self.x + ox)
        cy = int(self.y + oy)

        if size >= 2:
            pygame.draw.circle(surface, color, (cx, cy), size)
        else:
            surface.set_at((cx, cy), color)

        if size >= 3 and ratio > 0.4:
            glow_col = tuple(max(0, v // 3) for v in color)
            pygame.draw.circle(surface, glow_col, (cx, cy), size + 2)


class ParticleSystem:
    def __init__(self):
        self._particles: list[Particle] = []

    def emit_line_clear(self, rows: list[int], ox: int = 0, oy: int = 0):
        """
        Genera partículas para cada celda de las filas eliminadas.
        rows: lista de índices de fila (coordenadas del tablero).
        ox, oy: offset del tablero en pantalla.
        """
        for row in rows:
            py_center = oy + row * CELL + CELL // 2
            for col in range(COLS):
                px_center = ox + col * CELL + CELL // 2
                color = random.choice(SPARK_COLORS)
                for _ in range(PARTICLE_COUNT):
                    self._particles.append(
                        Particle(float(px_center - ox),
                                 float(py_center - oy),
                                 color)
                    )

    def emit_game_over(self, ox: int = 0, oy: int = 0,
                       board_w: int = 0, board_h: int = 0):
        """Explosión grande al game over."""
        for _ in range(300):
            x = random.uniform(0, board_w)
            y = random.uniform(0, board_h)
            color = random.choice(SPARK_COLORS)
            p = Particle(x, y, color)
            p.vx *= 1.5
            p.vy *= 1.5
            self._particles.append(p)

    def update(self):
        self._particles = [p for p in self._particles if p.update()]

    def draw(self, surface: pygame.Surface, ox: int = 0, oy: int = 0):
        for p in self._particles:
            p.draw(surface, ox, oy)

    def clear(self):
        self._particles.clear()

    @property
    def count(self) -> int:
        return len(self._particles)
