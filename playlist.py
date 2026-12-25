"""Playlist management for the MP3 player."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Track:
    path: Path

    @property
    def name(self) -> str:
        return self.path.stem

    @property
    def display(self) -> str:
        return self.path.name


class Playlist:
    """Ordered collection of MP3 tracks with navigation helpers."""

    def __init__(self, name: str = "Default") -> None:
        self.name = name
        self._tracks: list[Track] = []
        self._index: int = -1

    def __len__(self) -> int:
        return len(self._tracks)

    def __iter__(self):
        return iter(self._tracks)

    @property
    def tracks(self) -> list[Track]:
        return list(self._tracks)

    @property
    def current_index(self) -> int:
        return self._index

    @property
    def current(self) -> Track | None:
        if 0 <= self._index < len(self._tracks):
            return self._tracks[self._index]
        return None

    def add(self, path: str | Path) -> Track:
        track_path = Path(path).expanduser().resolve()
        if not track_path.is_file():
            raise FileNotFoundError(f"File not found: {track_path}")
        if track_path.suffix.lower() != ".mp3":
            raise ValueError(f"Not an MP3 file: {track_path}")

        track = Track(track_path)
        self._tracks.append(track)
        if self._index < 0:
            self._index = 0
        return track

    def add_many(self, paths: list[str | Path]) -> list[Track]:
        added: list[Track] = []
        for path in paths:
            added.append(self.add(path))
        return added

    def clear(self) -> None:
        self._tracks.clear()
        self._index = -1

    def select(self, index: int) -> Track:
        if not self._tracks:
            raise IndexError("Playlist is empty")
        if index < 0 or index >= len(self._tracks):
            raise IndexError(f"Index out of range: {index}")
        self._index = index
        return self._tracks[index]

    def next(self) -> Track | None:
        if not self._tracks:
            return None
        self._index = (self._index + 1) % len(self._tracks)
        return self.current

    def previous(self) -> Track | None:
        if not self._tracks:
            return None
        self._index = (self._index - 1) % len(self._tracks)
        return self.current


class PlaylistLibrary:
    """Holds multiple named playlists."""

    def __init__(self) -> None:
        self._playlists: dict[str, Playlist] = {"Default": Playlist("Default")}
        self._active_name = "Default"

    @property
    def active(self) -> Playlist:
        return self._playlists[self._active_name]

    @property
    def active_name(self) -> str:
        return self._active_name

    @property
    def names(self) -> list[str]:
        return list(self._playlists.keys())

    def create(self, name: str) -> Playlist:
        name = name.strip()
        if not name:
            raise ValueError("Playlist name cannot be empty")
        if name in self._playlists:
            raise ValueError(f"Playlist already exists: {name}")
        playlist = Playlist(name)
        self._playlists[name] = playlist
        self._active_name = name
        return playlist

    def switch(self, name: str) -> Playlist:
        if name not in self._playlists:
            raise KeyError(f"Unknown playlist: {name}")
        self._active_name = name
        return self._playlists[name]
