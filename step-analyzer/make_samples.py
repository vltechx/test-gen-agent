"""Build the two sample parts with build123d and save them as STEP files in samples/.

Run once (the STEP files are committed, so you only need this if you change a part):
    .venv/bin/python make_samples.py
"""

from pathlib import Path

from build123d import Align, Axis, Box, Cylinder, Part, Pos, Rot, export_step, fillet

SAMPLES = Path(__file__).parent / "samples"
MIN = (Align.MIN, Align.MIN, Align.MIN)  # place a box's corner at the origin instead of its center


def make_plate() -> Part:
    """80 x 50 x 5 mm plate with two 8 mm through holes, 50 mm apart."""
    plate = Box(80, 50, 5)  # centered on the origin
    for x in (-25, 25):
        # The cutter is taller than the plate so it pokes out both sides: a clean through hole.
        plate -= Pos(x, 0, 0) * Cylinder(radius=4, height=10)
    return plate


def make_bracket() -> Part:
    """L-bracket, 5 mm thick and 40 mm wide.

    Base leg 60 mm long, upright leg 50 mm tall, 5 mm inner fillet at the bend.
    Two 6 mm holes in the base and one in the upright.
    """
    base = Box(60, 40, 5, align=MIN)
    upright = Pos(0, 0, 5) * Box(5, 40, 45, align=MIN)
    bracket = base + upright

    # The inside corner of the bend: the edge that runs along Y at x = 5, z = 5.
    inner_edge = (
        bracket.edges()
        .filter_by(Axis.Y)
        .filter_by_position(Axis.X, 4.9, 5.1)
        .filter_by_position(Axis.Z, 4.9, 5.1)
    )
    bracket = fillet(inner_edge, radius=5)

    for y in (10, 30):
        bracket -= Pos(40, y, 0) * Cylinder(radius=3, height=20)  # vertical holes in the base
    bracket -= Pos(2.5, 20, 32) * Rot(0, 90, 0) * Cylinder(radius=3, height=20)  # horizontal hole in the upright
    return bracket


def main() -> None:
    SAMPLES.mkdir(exist_ok=True)
    for name, part in (("plate_two_holes", make_plate()), ("bracket", make_bracket())):
        path = SAMPLES / f"{name}.step"
        export_step(part, str(path))
        print(f"wrote {path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path}")


if __name__ == "__main__":
    main()
