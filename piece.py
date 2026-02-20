import random
import pygame
from settings import SHAPES, PIECE_COLORS, CELL


class Piece:
    def __init__(self, kind: str = None):
        self.kind   = kind or random.choice(list(SHAPES))
        self.color  = PIECE_COLORS[self.kind]
        self._rots  = self._gen_rotations()
        self.rot    = 0
        self.shape  = self._rots[self.rot]
        self.x      = 0
        self.y      = 0

    def _gen_rotations(self):
        base = [row[:] for row in SHAPES[self.kind]]
        rots = [base]
        for _ in range(3):
            base = [list(row) for row in zip(*base[::-1])]
            rots.append(base)
        return rots

    def rotate_cw(self):
        self.rot   = (self.rot + 1) % len(self._rots)
        self.shape = self._rots[self.rot]

    def rotate_ccw(self):
        self.rot   = (self.rot - 1) % len(self._rots)
        self.shape = self._rots[self.rot]

    @property
    def width(self):
        return len(self.shape[0])

    @property
    def height(self):
        return len(self.shape)

    def draw(self, surface: pygame.Surface, ox: int = 0, oy: int = 0,
             cell_size: int = CELL, ghost: bool = False, alpha_surf=None):
        """
        Dibuja la pieza en la superficie dada.
        ox, oy: offset en píxeles (posición del tablero o panel).
        ghost: dibuja versión transparente (sombra).
        """
        for r, row in enumerate(self.shape):
            for c, val in enumerate(row):
                if val:
                    px = ox + (self.x + c) * cell_size
                    py = oy + (self.y + r) * cell_size
                    _draw_block(surface, px, py, self.color,
                                cell_size, ghost=ghost)

    def draw_preview(self, surface: pygame.Surface, cx: int, cy: int,
                     cell_size: int = CELL // 2 + 2):
        """Dibuja centrado en (cx, cy) para el panel 'siguiente'."""
        w = self.width  * cell_size
        h = self.height * cell_size
        ox = cx - w // 2
        oy = cy - h // 2
        for r, row in enumerate(self.shape):
            for c, val in enumerate(row):
                if val:
                    px = ox + c * cell_size
                    py = oy + r * cell_size
                    _draw_block(surface, px, py, self.color, cell_size)


def _draw_block(surface: pygame.Surface, px: int, py: int,
                color: tuple, size: int = CELL, ghost: bool = False):
    if ghost:
        ghost_col = tuple(max(0, v // 4) for v in color)
        border_col = tuple(max(0, v // 2) for v in color)
    else:
        ghost_col  = color
        border_col = tuple(min(255, v + 55) for v in color)

    outer = pygame.Rect(px, py, size, size)
    inner = outer.inflate(-4, -4)

    pygame.draw.rect(surface, ghost_col,  inner, border_radius=4)
    pygame.draw.rect(surface, border_col, inner, 2,  border_radius=4)

    if not ghost and size >= 16:
        highlight = pygame.Rect(inner.x + 2, inner.y + 2, size // 4, 2)
        hi_color  = tuple(min(255, v + 120) for v in color)
        pygame.draw.rect(surface, hi_color, highlight, border_radius=1)
