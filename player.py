"""Audio playback engine built on pygame.mixer."""

from __future__ import annotations

from pathlib import Path

import pygame


class AudioPlayer:
    """Thin wrapper around pygame mixer for MP3 playback."""

    def __init__(self) -> None:
        pygame.mixer.init()
        self._current: Path | None = None
        self._paused = False
        self._volume = 0.8
        pygame.mixer.music.set_volume(self._volume)

    @property
    def current_path(self) -> Path | None:
        return self._current

    @property
    def is_playing(self) -> bool:
        return pygame.mixer.music.get_busy() and not self._paused

    @property
    def is_paused(self) -> bool:
        return self._paused

    @property
    def volume(self) -> float:
        return self._volume

    def load(self, path: str | Path) -> None:
        track = Path(path)
        pygame.mixer.music.load(str(track))
        self._current = track
        self._paused = False

    def play(self, path: str | Path | None = None) -> None:
        if path is not None:
            self.load(path)
        if self._current is None:
            raise RuntimeError("No track loaded")
        if self._paused:
            pygame.mixer.music.unpause()
            self._paused = False
        else:
            pygame.mixer.music.play()

    def pause(self) -> None:
        if self.is_playing:
            pygame.mixer.music.pause()
            self._paused = True

    def toggle_pause(self) -> None:
        if self._paused:
            self.play()
        elif self.is_playing:
            self.pause()

    def stop(self) -> None:
        pygame.mixer.music.stop()
        self._paused = False

    def set_volume(self, volume: float) -> None:
        self._volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self._volume)

    def adjust_volume(self, delta: float) -> float:
        self.set_volume(self._volume + delta)
        return self._volume

    def has_ended(self) -> bool:
        """True when a track was loaded, is not paused, and mixer is idle."""
        return (
            self._current is not None
            and not self._paused
            and not pygame.mixer.music.get_busy()
        )

    def shutdown(self) -> None:
        self.stop()
        pygame.mixer.quit()
