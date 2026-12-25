"""riffgen <-> musiccore binding: the chord grammar itself is tested in musiccore/tests."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from riffgen import i18n  # noqa: E402
from riffgen.analysis import parse_chords_text  # noqa: E402
from riffgen.models import Chord, Key, pc_name  # noqa: E402

TPB = 480
BAR = 4 * TPB


@pytest.fixture(autouse=True)
def _english():
    i18n.set_lang("en")
    yield
    i18n.set_lang("en")


def test_slash_bass_is_carried_to_chord():
    chords = parse_chords_text("C/E Am7/G C C/C")
    assert [c.bass for c in chords] == [4, 7, None, 0]
    assert [c.label() for c in chords] == ["C/E", "Am7/G", "C", "C/C"]
    assert chords[0].tones == (0, 4, 7)
    assert chords[0].root == 0


def test_slash_chord_label_uses_the_same_spelling_for_root_and_bass():
    chord, = parse_chords_text("C#/A#")
    assert chord.label() == "C#/A#"
    assert chord.label(flats=True) == "Db/Bb"


def test_chord_bass_defaults_to_none_for_detected_chords():
    assert Chord(start=0, end=10, root=0, quality="", tones=(0, 4, 7)).bass is None


def test_token_duration_overrides_bars_per_chord():
    chords = parse_chords_text("Am Dm:2 G:0.5 C:1.5 E", bars_per_chord=1, ticks_per_beat=TPB)
    assert [(c.start, c.end) for c in chords] == [
        (0, BAR), (BAR, 3 * BAR), (3 * BAR, int(3.5 * BAR)), (int(3.5 * BAR), 5 * BAR), (5 * BAR, 6 * BAR)]

    chords = parse_chords_text("Am Dm:1", bars_per_chord=2, ticks_per_beat=TPB)  # default 2, token says 1
    assert [(c.start, c.end) for c in chords] == [(0, 2 * BAR), (2 * BAR, 3 * BAR)]


def test_quarter_bar_is_one_beat_at_any_resolution():
    for tpb in (96, 480, 960):
        c = parse_chords_text("C:0.25", ticks_per_beat=tpb)[0]
        assert c.end - c.start == tpb


def test_new_qualities_through_riffgen():
    c = parse_chords_text("C7#9 Cm11 C13 Cm7(b5) C6/9")
    assert [x.quality for x in c] == ["7#9", "m11", "13", "m7b5", "69"]
    assert c[0].tones == (0, 4, 7, 10, 3)
    assert c[1].tones == (0, 3, 7, 10, 2, 5)


def test_errors_are_localised():
    with pytest.raises(ValueError, match="Could not parse chord token: 'Cm5'"):
        parse_chords_text("Am Cm5")
    with pytest.raises(ValueError, match="Invalid duration in 'Am:0.3'"):
        parse_chords_text("Am:0.3")
    with pytest.raises(ValueError, match="at least one chord"):
        parse_chords_text("  ")

    i18n.set_lang("tr")
    with pytest.raises(ValueError, match="Akor tanımlanamadı: 'Cm5'"):
        parse_chords_text("Am Cm5")
    with pytest.raises(ValueError, match="içindeki süre geçersiz"):
        parse_chords_text("Am:0")
    with pytest.raises(ValueError, match="En az bir akor"):
        parse_chords_text("")


def test_models_still_export_the_moved_helpers():
    assert Key(9, "minor").scale == frozenset({9, 11, 0, 2, 4, 5, 7})
    assert pc_name(10, flats=True) == "Bb"


def test_cli_manual_chords_with_new_syntax():
    import tempfile

    from riffgen.cli import main

    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "o")
        assert main(["-c", "Cm7(b5) F/A:2 G7#9:0.5 Cm11", "-n", "3", "--seed", "5", "-o", out]) == 0
        assert os.path.exists(os.path.join(out, "report.txt"))
    with pytest.raises(SystemExit) as e:
        main(["-c", "Am:0.3", "-o", "unused_dir_never_created"])
    assert "Invalid duration" in str(e.value.code)


def test_gui_generate_from_chords_with_durations_and_slash():
    from riffgen import gui

    p = gui.generate_from_chords({"chords_text": "Am:0.5 F/A:0.25 C/E:1.5 G7#9", "bpm": "100", "bars": "1",
                                  "count": "4", "seed": "3"})
    assert [c["n"] for c in p["chords"]] == ["Am", "F/A", "C/E", "G7#9"]
    assert [(c["s"], c["e"]) for c in p["chords"]] == [(0, 960), (960, 1440), (1440, 4320), (4320, 6240)]
    assert len(p["candidates"]) == 4
