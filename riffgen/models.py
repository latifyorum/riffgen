"""Shared data structures and small music-theory helpers."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

# Pitch/scale helpers live in the shared musiccore package; re-exported so that
# `from riffgen.models import Key, pc_name, ...` keeps working.
from musiccore.pitch import (  # noqa: F401
    FLAT_NAMES,
    MAJOR_SCALE,
    MINOR_SCALE,
    SHARP_NAMES,
    Key,
    pc_name,
    pitch_name,
)


@dataclass(frozen=True)
class MidiNote:
    pitch: int
    start: int  # ticks
    end: int  # ticks
    velocity: int


@dataclass
class Song:
    """What we need from the input MIDI file."""

    ticks_per_beat: int
    tempo: int  # microseconds per quarter note
    numerator: int
    denominator: int
    notes: list = field(default_factory=list)

    @property
    def bpm(self) -> float:
        return 60_000_000 / self.tempo


@dataclass
class Chord:
    start: int  # ticks
    end: int  # ticks
    root: int  # pitch class
    quality: str  # "", "m", "7", ...
    tones: tuple  # pitch classes actually present, root first
    bass: Optional[int] = None  # slash-chord bass pitch class (manual chords only), else None

    def label(self, flats: bool = False) -> str:
        label = pc_name(self.root, flats) + self.quality
        if self.bass is not None:
            label += "/" + pc_name(self.bass, flats)
        return label


@dataclass
class GenNote:
    pitch: int
    tick: int
    length: int
    chord_index: int
    slot: int
    intent: str = ""  # how the generator produced it (root, anchor, approach, ...)
    role: str = ""  # anchor | color | tension (derived from the final pitch)
    resolved: bool = False  # tension note that steps into an anchor
    clash: float = 0.0  # 0..1 heuristic roughness against the chord


@dataclass
class Candidate:
    index: int
    strategy: str
    outside: float
    seed: int
    notes: list
    group: int = -1  # sweep mode: which skeleton this belongs to
    metrics: dict = field(default_factory=dict)
