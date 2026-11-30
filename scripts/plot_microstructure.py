#!/usr/bin/env python3
"""Rebuild the annotated optical comparison from the original microscope exports."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PROJECT = Path(__file__).resolve().parents[1]
FRAME_SIZE = (2560, 1920)
SCALE_BAR_LENGTH_UM = 20
SCALE_BAR_SEARCH = (2000, 1879, 2560, 1880)  # Row through the bar below its text.
PANELS = (
    (
        "S1_1000x_inner.tif", "226D  /  AlSi9Cu3(Fe)", "Sample 1", "#08647d",
        (
            ("Primary α-Al dendrite", (0.28, 0.34), (0.18, 0.40)),
            ("Interdendritic Al–Si eutectic", (0.84, 0.47), (0.75, 0.40)),
            ("Compact intermetallic candidate", (0.44, 0.14), (0.53, 0.22)),
        ),
    ),
    (
        "S6_1000x_inner.tif", "Castaduct-42  /  AlMg4Fe2", "Sample 6", "#a04c22",
        (
            ("Primary α-Al matrix", (0.53, 0.30), (0.44, 0.21)),
            ("Al–Fe eutectic candidate", (0.75, 0.52), (0.83, 0.42)),
            ("Elongated Fe-rich intermetallic candidate", (0.72, 0.62), (0.62, 0.70)),
        ),
    ),
)


def load_field(path):
    with Image.open(path) as source:
        if source.size != FRAME_SIZE:
            raise ValueError(f"{path.name} must be a {FRAME_SIZE[0]} × {FRAME_SIZE[1]} image")
        frame = source.convert("RGB")

    scale_row = np.asarray(frame.convert("L").crop(SCALE_BAR_SEARCH))[0]
    edges = np.diff(np.pad((scale_row < 32).astype(np.int8), 1))
    starts = np.flatnonzero(edges == 1)
    stops = np.flatnonzero(edges == -1)
    bar_pixels = int((stops - starts).max(initial=0))
    if not 300 <= bar_pixels <= 450:
        raise ValueError(f"Could not identify the native 20 µm bar in {path.name}")
    return frame, bar_pixels


def plot_comparison(source_dir, output):
    figure = plt.figure(figsize=(11.6, 6.7), facecolor="#f5f7f8")
    figure.text(0.055, 0.938, "Optical microstructure of HPDC aluminium alloys",
                fontsize=21, fontweight="bold", color="#162d3a")
    figure.text(0.055, 0.892, "2 mm plates   ·   As-cast   ·   Vacuum assisted   ·   1000× optical microscopy",
                fontsize=11, color="#435766")

    fields = []
    for left, (name, alloy, sample, color, features) in zip((0.055, 0.520), PANELS):
        frame, bar_pixels = load_field(source_dir / name)
        um_per_pixel = SCALE_BAR_LENGTH_UM / bar_pixels
        field_width, field_height = (pixels * um_per_pixel for pixels in frame.size)
        fields.append((bar_pixels, field_width, field_height))
        print(f"{name} | {um_per_pixel:.5f} µm/px | {field_width:.1f} × {field_height:.1f} µm")

        figure.text(left, 0.839, f"{alloy}   ·   {sample}", fontsize=13,
                    fontweight="bold", color=color)
        axis = figure.add_axes((left, 0.259, 0.425, 0.552))
        axis.imshow(frame, interpolation="antialiased", aspect="equal")
        axis.set_anchor("NW")
        axis.set_axis_off()

        for number, (label, point, marker) in enumerate(features, 1):
            axis.annotate(
                str(number), xy=(point[0], 1 - point[1]), xytext=(marker[0], 1 - marker[1]),
                xycoords="axes fraction", textcoords="axes fraction", ha="center", va="center",
                fontsize=9, fontweight="bold", color="white",
                bbox={"boxstyle": "circle,pad=0.28", "fc": color, "ec": "white", "lw": 1},
                arrowprops={"arrowstyle": "->", "color": color, "lw": 1.15, "shrinkB": 1},
            )
            key_y = 0.230 - 0.045 * (number - 1)
            figure.text(left + 0.004, key_y, str(number), fontsize=9, fontweight="bold",
                        color=color, va="center")
            figure.text(left + 0.027, key_y, label, fontsize=10, color="#162d3a", va="center")

    first, second = fields
    if first[0] != second[0]:
        raise ValueError("The two fields have different native scale-bar lengths")
    figure.text(0.055, 0.052,
                f"Full interior fields   ·   {first[1]:.0f} × {first[2]:.0f} µm each"
                "   ·   Original 20 µm bars   ·   Phase labels based on optical morphology",
                fontsize=9, color="#435766")
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=180, facecolor=figure.get_facecolor())
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, default=PROJECT / "data" / "microstructure")
    parser.add_argument("--output", type=Path,
                        default=PROJECT / "results" / "microstructure" / "two-mm-alloy-comparison.png")
    args = parser.parse_args()
    plot_comparison(args.source_dir, args.output)


if __name__ == "__main__":
    main()
