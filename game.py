import pygame
import sys
from settings import *
from lang import Lang, t
from piece import Piece
from board import Board
from particles import ParticleSystem
from records import save_record, get_top_records, load_prefs, save_prefs
from music import MusicManager
from ui import (
    init_fonts, Panel, MainMenu, RecordsScreen, LangScreen,
    NameEntry, LevelUpFlash,
    draw_pause_overlay, draw_gameover_overlay, draw_saving, FONTS
)


class State:
    MENU       = "menu"
    PLAYING    = "playing"
    PAUSED     = "paused"
    GAME_OVER  = "game_over"
    NAME_ENTRY = "name_entry"
    SAVING     = "saving"
    RECORDS    = "records"
    LANGUAGE   = "language"


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("TETRIS — Darkness Edition")

        init_fonts()

        self.clock  = pygame.time.Clock()
        self.music  = MusicManager()

        prefs = load_prefs()
        Lang.set(prefs.get("lang", DEFAULT_LANG))

        self.panel       = Panel()
        self.menu        = MainMenu()
        self.rec_screen  = RecordsScreen()
        self.lang_screen = LangScreen()
        self.name_entry  = NameEntry()
        self.level_flash = LevelUpFlash()

        self.state       = State.MENU
        self.save_status = "saving"
        self._save_timer = 0

        self._init_session()

    def _init_session(self):
        self.board    = Board()
        self.particles= ParticleSystem()
        self.current  = self._new_piece()
        self.next     = self._new_piece()
        self.score    = 0
        self.level    = 1
        self.lines    = 0
        self.fall_time= 0

        self.music.update_level(self.level)

    def _new_piece(self) -> Piece:
        p = Piece()
        p.x = COLS // 2 - p.width // 2
        p.y = 0
        return p

    def _fall_interval(self) -> int:
        return max(FALL_SPEED_MIN,
                   FALL_SPEED_BASE - (self.level - 1) * 45)

    def _lock_piece(self):
        self.board.lock(self.current)
        cleared, rows = self.board.clear_lines()

        if cleared:
            self.particles.emit_line_clear(rows, oy=0)
            self.lines += cleared
            self.score += SCORE_TABLE.get(cleared, 800) * self.level
            new_level = self.lines // LINES_PER_LEVEL + 1
            if new_level != self.level:
                self.level = min(new_level, MAX_LEVEL)
                self.level_flash.trigger(self.level)
                self.music.update_level(self.level)

        self.current = self.next
        self.next    = self._new_piece()

        if not self.board.is_valid(self.current):
            self._on_game_over()

    def _on_game_over(self):
        self.particles.emit_game_over(
            board_w=COLS * CELL, board_h=ROWS * CELL)
        self.music.stop()
        self.state = State.GAME_OVER

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            self._handle_events()
            self._update(dt)
            self._draw()

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            if self.state == State.MENU:
                result = self.menu.handle_event(event)
                if result == "menu_play":
                    self._start_game()
                elif result == "menu_records":
                    self._open_records()
                elif result == "menu_language":
                    self.state = State.LANGUAGE
                    self.lang_screen = LangScreen()
                elif result == "menu_quit":
                    self._quit()

            elif self.state == State.PLAYING:
                self._handle_play_input(event)

            elif self.state == State.PAUSED:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.state = State.PLAYING
                        self.music.resume()
                    elif event.key == pygame.K_ESCAPE:
                        self._back_to_menu()

            elif self.state == State.GAME_OVER:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.name_entry = NameEntry()
                        self.state = State.NAME_ENTRY
                    elif event.key == pygame.K_ESCAPE:
                        self._back_to_menu()

            elif self.state == State.NAME_ENTRY:
                confirmed = self.name_entry.handle_event(event)
                if confirmed:
                    self._submit_record()

            elif self.state == State.RECORDS:
                if self.rec_screen.handle_event(event):
                    self.state = State.MENU

            elif self.state == State.LANGUAGE:
                result = self.lang_screen.handle_event(event)
                if result == "back":
                    self.state = State.MENU
                elif result and result != "back":
                    Lang.set(result)
                    save_prefs({"lang": result})
                    self.lang_screen = LangScreen()
                    self.state = State.MENU

    def _handle_play_input(self, event):
        if event.type != pygame.KEYDOWN:
            return
        key = event.key
        if key == pygame.K_p:
            self.state = State.PAUSED
            self.music.pause()
        elif key == pygame.K_ESCAPE:
            self._back_to_menu()
        elif key == pygame.K_LEFT:
            if self.board.is_valid(self.current, dx=-1):
                self.current.x -= 1
        elif key == pygame.K_RIGHT:
            if self.board.is_valid(self.current, dx=1):
                self.current.x += 1
        elif key == pygame.K_DOWN:
            if self.board.is_valid(self.current, dy=1):
                self.current.y += 1
                self.score += 1
        elif key == pygame.K_UP:
            self.current.rotate_cw()
            if not self.board.is_valid(self.current):
                self.current.rotate_ccw()
        elif key == pygame.K_SPACE:
            dy = self.board.ghost_dy(self.current)
            self.current.y += dy
            self.score += dy * 2
            self._lock_piece()
        elif key == pygame.K_m:
            self.music.toggle()

    def _update(self, dt: int):
        if self.state == State.MENU:
            self.menu.update()
            return

        if self.state == State.PLAYING:
            self.fall_time += dt
            if self.fall_time >= self._fall_interval():
                self.fall_time = 0
                if self.board.is_valid(self.current, dy=1):
                    self.current.y += 1
                else:
                    self._lock_piece()

        self.particles.update()
        self.level_flash.update()

        if self.state == State.SAVING:
            self._save_timer -= dt
            if self._save_timer <= 0 and self.save_status in ("saved", "no_internet"):
                self._back_to_menu()

    def _draw(self):
        self.screen.fill(BG)

        if self.state == State.MENU:
            self.menu.draw(self.screen)

        elif self.state == State.RECORDS:
            self.rec_screen.draw(self.screen)

        elif self.state == State.LANGUAGE:
            self.lang_screen.draw(self.screen)

        elif self.state in (State.PLAYING, State.PAUSED,
                            State.GAME_OVER, State.NAME_ENTRY,
                            State.SAVING):
            self._draw_game()

        pygame.display.flip()

    def _draw_game(self):
        self.board.draw(self.screen)

        if self.state == State.PLAYING:
            self.board.draw_ghost(self.screen, self.current)
            self.board.draw_piece(self.screen, self.current)

        self.particles.draw(self.screen)

        self.level_flash.draw(self.screen)

        self.panel.draw(self.screen,
                        self.score, self.level, self.lines,
                        self.next, self.music.enabled)

        if self.state == State.PAUSED:
            draw_pause_overlay(self.screen)
        elif self.state == State.GAME_OVER:
            draw_gameover_overlay(self.screen, self.score)
            hint_font = FONTS.get("small")
            hint = hint_font.render("Enter → guardar  |  ESC → menú", True, (80, 70, 110))
            self.screen.blit(hint, hint.get_rect(
                center=(COLS * CELL // 2, HEIGHT // 2 + 50)))
        elif self.state == State.NAME_ENTRY:
            self.name_entry.draw(self.screen, self.score)
        elif self.state == State.SAVING:
            draw_saving(self.screen, self.save_status)

    def _start_game(self):
        self._init_session()
        self.state = State.PLAYING

    def _back_to_menu(self):
        self.music.stop()
        self.state = State.MENU
        self._init_session()

    def _open_records(self):
        self.rec_screen = RecordsScreen()
        self.state = State.RECORDS
        get_top_records(
            on_done=self.rec_screen.set_records,
            on_error=self.rec_screen.set_error,
        )

    def _submit_record(self):
        self.save_status = "saving"
        self._save_timer  = 3000
        self.state        = State.SAVING

        def on_done(_):
            self.save_status = "saved"
            self._save_timer = 1800

        def on_error(_):
            self.save_status = "no_internet"
            self._save_timer = 2500

        save_record(
            name   = self.name_entry.name,
            score  = self.score,
            level  = self.level,
            lines  = self.lines,
            lang   = Lang.get(),
            on_done  = on_done,
            on_error = on_error,
        )

    def _quit(self):
        self.music.stop(fade=False)
        pygame.quit()
        sys.exit()
