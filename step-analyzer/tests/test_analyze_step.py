"""Tests for analyze_step.py, using the STEP files in samples/ (made by make_samples.py)."""

import math
from pathlib import Path

import pytest
from build123d import Box, Cylinder, Pos

from analyze_step import StepFileError, analyze_shape, analyze_step

SAMPLES = Path(__file__).parent.parent / "samples"

# Expected volumes worked out by hand from the dimensions in make_samples.py.
PLATE_VOLUME = 80 * 50 * 5 - 2 * (math.pi * 4**2 * 5)  # plate minus two Ø8 holes, 5 mm deep
BRACKET_PROFILE = 60 * 5 + 5 * 45 + (5**2 - math.pi * 5**2 / 4)  # L cross-section + material added by the r5 fillet
BRACKET_VOLUME = 40 * BRACKET_PROFILE - 3 * (math.pi * 3**2 * 5)  # extruded 40 mm, minus three Ø6 holes, 5 mm deep


@pytest.mark.parametrize(
    ("filename", "volume", "holes"),
    [
        ("plate_two_holes.step", PLATE_VOLUME, 2),
        ("bracket.step", BRACKET_VOLUME, 3),
    ],
)
def test_sample_volume_and_holes(filename: str, volume: float, holes: int) -> None:
    report = analyze_step(SAMPLES / filename)

    assert report.volume_mm3 == pytest.approx(volume, rel=1e-6)
    assert report.hole_count == holes
    assert report.solid_count == 1


def test_bracket_fillet_is_not_a_hole() -> None:
    report = analyze_step(SAMPLES / "bracket.step")

    fillets = [c for c in report.cylinders if c.radius_mm == pytest.approx(5)]
    assert len(fillets) == 1
    assert fillets[0].inner and not fillets[0].is_hole  # faces its axis, but only wraps 90°


def test_boss_is_not_a_hole() -> None:
    """An outer cylinder (a pin sticking up) wraps 360° but faces away from its axis."""
    plate_with_boss = Box(40, 40, 5) + Pos(0, 0, 5) * Cylinder(radius=5, height=10)

    report = analyze_shape(plate_with_boss)

    assert report.hole_count == 0
    assert [c.inner for c in report.cylinders] == [False]


def test_missing_file_raises() -> None:
    with pytest.raises(StepFileError, match="file not found"):
        analyze_step(SAMPLES / "does_not_exist.step")
