"""Assemble the archived FLOW-3D geometry and comparison figures."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


INK = "#14283b"
MUTED = "#475569"


def create_figure(title, subtitle, size):
    figure = plt.figure(figsize=size, facecolor="white")
    figure.text(0.055, 0.948, title, size=20, weight="bold", color=INK, va="top")
    figure.text(0.055, 0.891, subtitle, size=10.5, color=MUTED, va="top")
    return figure


def add_image(figure, position, source, crop=None, clear_lower_left=None):
    axis = figure.add_axes(position)
    if crop is not None:
        left, top, right, bottom = crop
        source = source[top:bottom, left:right]
    if clear_lower_left is not None:
        left_width, start_row = clear_lower_left
        source = source.copy()
        source[start_row:, :left_width] = 255
    axis.imshow(source, interpolation="none")
    axis.set_axis_off()
    return axis


def save_figure(figure, output, caption):
    figure.text(0.055, 0.04, caption, size=9.5, color=MUTED, va="bottom")
    figure.savefig(output, dpi=180, facecolor="white")
    plt.close(figure)


def cavity_comparison(source_dir, output_dir, filename, title, subtitle, labels, crops, caption):
    source = plt.imread(source_dir / filename)
    figure = create_figure(title, subtitle, (9.5, 5.35))
    for center, label, crop in zip((0.275, 0.6), labels, crops[:2]):
        figure.text(center, 0.818, label, ha="center", size=12, weight="bold", color=INK)
        add_image(figure, [center - 0.151, 0.12, 0.302, 0.66], source, crop)
    add_image(figure, [0.762, 0.29, 0.202, 0.41], source, crops[2])
    save_figure(figure, output_dir / Path(filename).with_suffix(".png"), caption)


def full_image(source_dir, output_dir, filename, title, subtitle, size, caption):
    source = plt.imread(source_dir / filename)
    figure = create_figure(title, subtitle, size)
    add_image(figure, [0.055, 0.09, 0.89, 0.77], source)
    save_figure(figure, output_dir / Path(filename).with_suffix(".png"), caption)


def shot_sleeve_comparison(source_dir, output_dir):
    filename = "figure-06-shot-sleeve-velocity"
    source = plt.imread(source_dir / f"{filename}.jpg")
    figure = create_figure(
        "Melt-velocity magnitude in the shot sleeve",
        "Free-surface shape at the two prescribed plunger speeds",
        (9.5, 4.65),
    )
    views = (
        ("1.0 m/s plunger", 0.71, (246, 128, 592, 208)),
        ("0.5 m/s plunger", 0.38, (655, 128, 1002, 208)),
    )
    for label, y, crop in views:
        figure.text(0.055, y + 0.07, label, size=12, weight="bold", color=INK)
        add_image(figure, [0.055, y - 0.16, 0.65, 0.21], source, crop)
    add_image(figure, [0.749, 0.24, 0.18, 0.50], source, (42, 17, 200, 253))
    save_figure(
        figure, output_dir / f"{filename}.png",
        "Cropped FLOW-3D views with the original velocity scale. The displayed frames have unverified physical times.",
    )


def velocity_comparison(source_dir, output_dir):
    filename = "figure-11-velocity-filling"
    source = plt.imread(source_dir / f"{filename}.jpg")
    figure = create_figure(
        "Melt-velocity magnitude during cavity filling",
        "Each condition shows three displayed stages of the filling sequence.",
        (13, 7.4),
    )
    groups = (
        ("2 mm · 0.5 m/s", 0.054, 0.51, ((84, 16, 209, 272), (214, 45, 349, 272), (350, 16, 493, 272))),
        ("5 mm · 0.5 m/s", 0.46, 0.51, ((505, 16, 625, 272), (627, 42, 754, 272), (756, 15, 901, 272))),
        ("2 mm · 1.0 m/s", 0.054, 0.115, ((69, 319, 199, 602), (198, 319, 325, 602), (324, 319, 477, 602))),
        ("5 mm · 1.0 m/s", 0.46, 0.115, ((505, 420, 641, 602), (633, 319, 799, 602), (799, 319, 962, 602))),
    )
    for label, x, y, crops in groups:
        figure.text(x, y + 0.298, label, size=12.5, weight="bold", color=INK)
        for stage, crop in enumerate(crops):
            position = [x + 0.125 * stage, y, 0.118, 0.277]
            # The last row's middle view borders a wider neighboring view below its overflow.
            clear_corner = (8, 101) if label == "5 mm · 1.0 m/s" and stage == 1 else None
            axis = add_image(figure, position, source, crop, clear_corner)
            left, top, right, bottom = crop
            width = right - left
            axis.set_xlim(width / 2 - 84, width / 2 + 84)
            axis.set_ylim(bottom - top + 5, bottom - top - 285)
            figure.text(position[0] + position[2] / 2, y - 0.013, f"Stage {stage + 1}",
                        size=8.5, color=MUTED, ha="center", va="top")
    add_image(figure, [0.85, 0.335, 0.13, 0.34], source, (965, 193, 1113, 427))
    save_figure(
        figure, output_dir / f"{filename}.png",
        "Cropped FLOW-3D views with the original velocity scale. Stage numbers denote display order within each condition.",
    )


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=root / "data/simulation")
    parser.add_argument("--output-dir", type=Path, default=root / "results/simulation")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    full_image(
        args.source_dir, args.output_dir, "figure-04-mesh-geometry.png",
        "Casting geometry and mesh blocks", "FLOW-3D setup viewport",
        (10, 7.3), "Imported casting geometry, block boundaries, dimensional axes and gravity direction.",
    )
    shot_sleeve_comparison(args.source_dir, args.output_dir)
    speeds = ("0.5 m/s plunger", "1.0 m/s plunger")
    cavity_comparison(
        args.source_dir, args.output_dir, "figure-07-entrained-air-2mm.jpg",
        "Entrained air in the 2 mm cavity", "Effect of plunger speed on the displayed air distribution",
        speeds, ((258, 3, 470, 359), (507, 3, 717, 359), (57, 110, 251, 326)),
        "Cropped FLOW-3D views. The original source labels the display Time Frame 1.00000.",
    )
    cavity_comparison(
        args.source_dir, args.output_dir, "figure-08-entrained-air-5mm.jpg",
        "Entrained air in the 5 mm cavity", "Effect of plunger speed on the displayed air distribution",
        speeds, ((251, 2, 464, 359), (475, 2, 690, 359), (46, 82, 234, 290)),
        "Cropped FLOW-3D views with the original volume-fraction scale (0 to 0.05).",
    )
    cavity_comparison(
        args.source_dir, args.output_dir, "figure-09-surface-defect-face.jpg",
        "Surface-defect tracer on the cavity face", "Wall-thickness comparison at 1.0 m/s plunger speed",
        ("2 mm wall", "5 mm wall"), ((243, 4, 444, 352), (487, 4, 697, 352), (43, 87, 219, 273)),
        "Cropped FLOW-3D views with the original tracer scale (0 to 50).",
    )
    full_image(
        args.source_dir, args.output_dir, "figure-10-surface-defect-section.jpg",
        "Surface-defect tracer across the casting section",
        "Four YZ sections · common scl2 display scale",
        (11.5, 9.7),
        "Original Python contour plot. Black combines nonpositive and missing values. Physical snapshot times are unverified.",
    )
    velocity_comparison(args.source_dir, args.output_dir)
    print(f"Saved seven simulation figures in {args.output_dir}")


if __name__ == "__main__":
    main()
