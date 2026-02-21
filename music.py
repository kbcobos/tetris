import os
import pygame
from settings import (
    MUSIC_DIR, MUSIC_LEVEL_MAP, MUSIC_EXTENSIONS,
    MUSIC_VOLUME, MUSIC_FADE_MS
)


class MusicManager:
    def __init__(self):
        self._current_file: str | None = None
        self._enabled: bool = True
        self._volume: float = MUSIC_VOLUME
        self._initialized: bool = False
        self._last_level_key: int | None = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16,
                                  channels=2, buffer=512)
            self._initialized = True
        except Exception as e:
            print(f"[music] pygame.mixer no disponible: {e}")

    def _resolve_file(self, level: int) -> str | None:
        """
        Busca el archivo de música correspondiente al nivel actual.
        Usa el umbral más alto que no supere el nivel.
        """
        thresholds = sorted(MUSIC_LEVEL_MAP.keys(), reverse=True)
        chosen_key = None
        for threshold in thresholds:
            if level >= threshold:
                chosen_key = threshold
                break

        if chosen_key is None:
            return None

        basename = MUSIC_LEVEL_MAP[chosen_key]
        for ext in MUSIC_EXTENSIONS:
            path = os.path.join(MUSIC_DIR, basename + ext)
            if os.path.isfile(path):
                return path

        return None

    def update_level(self, level: int):
        """
        Llama en cada cambio de nivel.
        Solo cambia la música si corresponde a un umbral diferente.
        """
        if not self._initialized or not self._enabled:
            return

        thresholds = sorted(MUSIC_LEVEL_MAP.keys(), reverse=True)
        current_key = None
        for t in thresholds:
            if level >= t:
                current_key = t
                break

        if current_key == self._last_level_key:
            return

        filepath = self._resolve_file(level)
        self._last_level_key = current_key

        if filepath is None:
            print(f"[music] No hay archivo de música para nivel {level}")
            return

        if filepath == self._current_file:
            return

        self._play(filepath)

    def _play(self, filepath: str):
        try:
            pygame.mixer.music.fadeout(MUSIC_FADE_MS)
            pygame.mixer.music.load(filepath)
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play(-1, fade_ms=MUSIC_FADE_MS)
            self._current_file = filepath
            print(f"[music] Reproduciendo: {os.path.basename(filepath)}")
        except Exception as e:
            print(f"[music] Error al reproducir {filepath}: {e}")

    def stop(self, fade: bool = True):
        if not self._initialized:
            return
        try:
            if fade:
                pygame.mixer.music.fadeout(MUSIC_FADE_MS)
            else:
                pygame.mixer.music.stop()
            self._current_file = None
            self._last_level_key = None
        except Exception:
            pass

    def pause(self):
        if self._initialized:
            try:
                pygame.mixer.music.pause()
            except Exception:
                pass

    def resume(self):
        if self._initialized:
            try:
                pygame.mixer.music.unpause()
            except Exception:
                pass

    def toggle(self):
        self._enabled = not self._enabled
        if not self._enabled:
            self.stop(fade=True)
        return self._enabled

    def set_volume(self, vol: float):
        self._volume = max(0.0, min(1.0, vol))
        if self._initialized:
            try:
                pygame.mixer.music.set_volume(self._volume)
            except Exception:
                pass

    @property
    def enabled(self) -> bool:
        return self._enabled
