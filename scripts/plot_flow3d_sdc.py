"""Plot comparable YZ sections from FLOW-3D surface-defect tracer exports."""

import argparse
from pathlib import Path

import matplotlib
import numpy as np
from scipy.interpolate import griddata
from scipy.spatial import QhullError

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read_export(path):
    rows = []
    reading_data = False
    with path.open(encoding="utf-8-sig") as export:
        for line_number, line in enumerate(export, start=1):
            content = line.strip()
            columns = content.lstrip("#! ").split()
            if not columns:
                continue

            labels = [item.strip(",:[]").lower() for item in columns]
            if labels[:2] == ["mesh", "block"]:
                reading_data = False
                continue
            if labels[:3] == ["x", "y", "z"] and labels[-1] == "scl2":
                reading_data = True
                continue
            if not reading_data or content.startswith(("#", "!")):
                continue

            try:
                if len(columns) not in (4, 5):
                    raise ValueError
                x, y, z, scl2 = map(float, (*columns[:3], columns[-1]))
            except ValueError:
                raise ValueError(f"{path}:{line_number}: expected X Y Z [field] scl2") from None
            rows.append((x, y, z, scl2))

    points = np.asarray(rows, dtype=float)
    if not points.size:
        raise ValueError(f"{path}: no samples found under an X Y Z [field] scl2 header")
    if not np.isfinite(points).all():
        raise ValueError(f"{path}: sample coordinates and values must be finite")
    if np.ptp(points[:, 0]) > 1e-6:
        raise ValueError(f"{path}: X varies by more than 1 µm. Export a single YZ plane.")
    return points


def interpolate_section(path, y_origin, z_origin, y_grid, z_grid):
    samples = read_export(path)
    yz_mm = (samples[:, 1:3] - [y_origin, z_origin]) * 1000
    # A coordinate printed in meters can land just below its nominal boundary.
    keep = (yz_mm[:, 0] >= y_grid[0, 0] - 1e-8) & (yz_mm[:, 1] >= -1e-8)
    section = {}
    for yz, value in zip(yz_mm[keep], samples[keep, 3]):
        key = tuple(yz)
        if not np.isclose(section.setdefault(key, value), value):
            raise ValueError(f"{path}: conflicting scl2 values at YZ position {key} mm")

    if len(section) < 3:
        raise ValueError(f"{path}: need at least three distinct samples in the displayed section")

    try:
        grid = griddata(
            np.array(list(section)),
            np.array(list(section.values())),
            (y_grid, z_grid),
            method="cubic",
        )
    except QhullError:
        raise ValueError(f"{path}: samples must span a two-dimensional section") from None
    if not np.isfinite(grid).any():
        raise ValueError(f"{path}: no interpolated samples inside the plot window")
    return grid


def save_comparison(cases, output, y_min, y_max, z_max, y_origin, z_origin, max_sdc):
    y_grid, z_grid = np.meshgrid(np.linspace(y_min, y_max, 500), np.linspace(0, z_max, 200))
    sections = [
        (label, interpolate_section(Path(path), y_origin, z_origin, y_grid, z_grid))
        for label, path in cases
    ]

    figure, axes = plt.subplots(
        len(sections), 1, figsize=(11, 2.3 * len(sections) + 0.7),
        sharex=True, sharey=True, squeeze=False, layout="constrained",
    )
    figure.suptitle("FLOW-3D surface defect concentration", fontsize=16, fontweight="bold")
    color_map = plt.colormaps["viridis"].with_extremes(bad="#e2e8f0", under="#111827")
    for axis, (label, section) in zip(axes[:, 0], sections):
        mesh = axis.pcolormesh(y_grid, z_grid, section, cmap=color_map, vmin=0.01,
                              vmax=max_sdc, shading="auto")
        axis.set_title(label, loc="left", fontsize=11, fontweight="bold")
        axis.set_ylabel("Z (mm)")
        axis.set(xlim=(y_min, y_max), ylim=(0, z_max))
    axes[-1, 0].set_xlabel("Y (mm)")
    figure.colorbar(mesh, ax=axes[:, 0], extend="both", label="scl2 (export units)")

    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=200)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", nargs=2, action="append", required=True, metavar=("LABEL", "EXPORT"),
                        help="Repeat once per YZ export, in display order.")
    parser.add_argument("--output", type=Path, default=Path("results/flow3d-sdc.png"))
    parser.add_argument("--y-origin-m", type=float, default=0.125)
    parser.add_argument("--z-origin-m", type=float, default=0.08425)
    parser.add_argument("--y-min-mm", type=float, default=20)
    parser.add_argument("--y-max-mm", type=float, default=180)
    parser.add_argument("--z-max-mm", type=float, default=5)
    parser.add_argument("--max-sdc", type=float, default=60)
    args = parser.parse_args()

    values = (args.y_origin_m, args.z_origin_m, args.y_min_mm, args.y_max_mm,
              args.z_max_mm, args.max_sdc)
    if not np.isfinite(values).all():
        parser.error("origins, plot limits and --max-sdc must be finite")
    if args.y_min_mm >= args.y_max_mm or args.z_max_mm <= 0 or args.max_sdc <= 0.01:
        parser.error("require y-min < y-max, z-max > 0 and max-sdc > 0.01")

    try:
        save_comparison(args.case, args.output, args.y_min_mm, args.y_max_mm, args.z_max_mm,
                        args.y_origin_m, args.z_origin_m, args.max_sdc)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
