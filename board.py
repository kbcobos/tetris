import pygame
from settings import COLS, ROWS, CELL, BG, GRID_LINE
from piece import Piece, _draw_block


class Board:
    def __init__(self):
        self.grid: list[list[tuple | None]] = \
            [[None] * COLS for _ in range(ROWS)]

    def is_valid(self, piece: Piece, dx: int = 0, dy: int = 0,
                 shape=None) -> bool:
        shape = shape if shape is not None else piece.shape
        for r, row in enumerate(shape):
            for c, val in enumerate(row):
                if val:
                    nx = piece.x + c + dx
                    ny = piece.y + r + dy
                    if nx < 0 or nx >= COLS:
                        return False
                    if ny >= ROWS:
                        return False
                    if ny >= 0 and self.grid[ny][nx] is not None:
                        return False
        return True

    def lock(self, piece: Piece):
        for r, row in enumerate(piece.shape):
            for c, val in enumerate(row):
                if val:
                    self.grid[piece.y + r][piece.x + c] = piece.color

    def clear_lines(self) -> tuple[int, list[int]]:
        """
        Retorna (cantidad_líneas, filas_eliminadas).
        Las filas se devuelven para que particles.py sepa dónde explotar.
        """
        full_rows = [r for r in range(ROWS) if all(self.grid[r])]
        for r in full_rows:
            del self.grid[r]
            self.grid.insert(0, [None] * COLS)
        return len(full_rows), full_rows

    def ghost_dy(self, piece: Piece) -> int:
        dy = 0
        while self.is_valid(piece, dy=dy + 1):
            dy += 1
        return dy

    def reset(self):
        self.grid = [[None] * COLS for _ in range(ROWS)]

    def draw(self, surface: pygame.Surface, ox: int = 0, oy: int = 0):
        board_rect = pygame.Rect(ox, oy, COLS * CELL, ROWS * CELL)
        pygame.draw.rect(surface, BG, board_rect)

        for c in range(COLS + 1):
            pygame.draw.line(surface, GRID_LINE,
                             (ox + c * CELL, oy),
                             (ox + c * CELL, oy + ROWS * CELL))
        for r in range(ROWS + 1):
            pygame.draw.line(surface, GRID_LINE,
                             (ox, oy + r * CELL),
                             (ox + COLS * CELL, oy + r * CELL))

        for r in range(ROWS):
            for c in range(COLS):
                color = self.grid[r][c]
                if color:
                    _draw_block(surface,
                                ox + c * CELL,
                                oy + r * CELL,
                                color, CELL)

    def draw_piece(self, surface: pygame.Surface,
                   piece: Piece, ox: int = 0, oy: int = 0):
        piece.draw(surface, ox, oy)

    def draw_ghost(self, surface: pygame.Surface,
                   piece: Piece, ox: int = 0, oy: int = 0):
        dy = self.ghost_dy(piece)
        ghost = Piece(piece.kind)
        ghost.shape = piece.shape
        ghost.x = piece.x
        ghost.y = piece.y + dy
        ghost.color = piece.color
        ghost.draw(surface, ox, oy, ghost=True)
