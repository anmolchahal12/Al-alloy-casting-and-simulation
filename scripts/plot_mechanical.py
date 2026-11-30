#!/usr/bin/env python3
"""Analyze tensile, density and hardness data from the HPDC project."""

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import fmean, pstdev

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


PROJECT = Path(__file__).resolve().parents[1]
ALLOYS = {
    "AlSi9Cu3Fe": ("#136c87", "o", "226D · AlSi9Cu3Fe"),
    "AlMg4Fe2": ("#a04c22", "D", "Castaduct-42 · AlMg4Fe2"),
}
TENSILE_METRICS = [
    ("uts_mpa", "Ultimate tensile strength", "MPa"),
    ("yield_strength_mpa", "Yield strength", "MPa"),
    ("elongation_at_break_pct", "Elongation at break", "%"),
]
COMPARISONS = [
    ("4", "1", "Wall thickness: 5 to 2 mm"),
    ("4", "2", "Heat treatment: as cast to T6"),
    ("4", "5", "Feed speed: 0.5 to 1.2 m/s"),
    ("3", "6", "Wall thickness: 5 to 2 mm"),
    ("3", "7", "Heat treatment: as cast to T6"),
]
TENSILE_KEYS = [key for key, _, _ in TENSILE_METRICS]
INSTRUMENT_COLUMNS = {
    "load_N": "force_n",
    "stroke_mm": "stroke_mm",
    "stress_MPa": "stress_mpa",
    "strain_%": "strain_pct",
    "time_s": "time_s",
    "elongation (high resolution)_mm": "extensometer_extension_mm",
    "position_mm": "position_mm",
}


def read_csv(path, required, delimiter=","):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle, delimiter=delimiter)
        missing = set(required).difference(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path} is missing columns: {', '.join(sorted(missing))}")
        rows = list(reader)
    if not rows:
        raise ValueError(f"{path} has no data rows")
    return rows


def write_records(path, records, fields=None):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(records[0]), lineterminator="\n")
        writer.writeheader()
        for record in records:
            writer.writerow({key: f"{value:.6f}" if isinstance(value, float) else value
                             for key, value in record.items()})


def summarize_tensile(metadata, specimen_path):
    specimens = read_csv(specimen_path, ["condition_id", "specimen_id", *TENSILE_KEYS])
    conditions = {row["condition_id"] for row in metadata}
    groups = defaultdict(list)
    issues = []
    identities = set()
    for line, row in enumerate(specimens, start=2):
        location = f"{specimen_path}, row {line}"
        identity = row["condition_id"], row["specimen_id"]
        if identity[0] not in conditions or not identity[1] or identity in identities:
            raise ValueError(f"{location}: expected a known condition and unique specimen ID within it")
        identities.add(identity)
        measurements = {key: number(row, key, location) for key in TENSILE_KEYS}
        if min(measurements.values()) < 0:
            raise ValueError(f"{location}: tensile properties must be nonnegative")
        if measurements["uts_mpa"] < measurements["yield_strength_mpa"]:
            issues.append({
                "condition_id": identity[0], "specimen_id": identity[1],
                "uts_mpa": row["uts_mpa"], "yield_strength_mpa": row["yield_strength_mpa"],
                "reason": "Maximum engineering stress is below the recorded yield strength",
                "handling": "Exclude UTS from screened UTS statistics; retain source record and other metrics",
            })
            measurements["uts_mpa"] = None
        groups[identity[0]].append(measurements)

    summaries = []
    for condition in metadata:
        condition_id = condition["condition_id"]
        summary = {"condition_id": condition_id, "alloy": condition["alloy"],
                   "specimen_count": len(groups[condition_id])}
        for key in TENSILE_KEYS:
            values = [row[key] for row in groups[condition_id] if row[key] is not None]
            if not values:
                raise ValueError(f"{specimen_path}: no valid {key} values for condition {condition_id}")
            summary[key] = fmean(values)
            summary[f"{key}_population_sd"] = pstdev(values)
            summary[f"{key}_n"] = len(values)
            summary[f"reported_{key}"] = float(condition[key])
        summaries.append(summary)
    return summaries, issues


def summarize_density(metadata, recorded_density, measurement_path):
    measurements = read_csv(measurement_path, [
        "condition_id", "measurement_id", "mass_in_air_g", "mass_submerged_g", "water_density_g_cm3",
    ])
    recorded = {row["condition_id"]: row for row in recorded_density}
    groups = defaultdict(list)
    details = []
    identities = set()
    for line, row in enumerate(measurements, start=2):
        location = f"{measurement_path}, row {line}"
        identity = row["condition_id"], row["measurement_id"]
        if identity[0] not in recorded or not identity[1] or identity in identities:
            raise ValueError(f"{location}: expected a known condition and unique measurement ID within it")
        identities.add(identity)
        in_air = number(row, "mass_in_air_g", location)
        submerged = number(row, "mass_submerged_g", location)
        water_density = number(row, "water_density_g_cm3", location)
        if not in_air > submerged >= 0 or water_density <= 0:
            raise ValueError(f"{location}: expected a lower submerged mass and positive water density")
        density = water_density * in_air / (in_air - submerged)
        groups[identity[0]].append(density)
        details.append({**row, "density_g_cm3": density})

    summaries = []
    for condition in metadata:
        condition_id = condition["condition_id"]
        original = recorded[condition_id]
        values = groups[condition_id]
        reported_mean = float(original["mean_g_cm3"])
        reported_sd = float(original["standard_deviation_g_cm3"])
        summaries.append({
            "condition_id": condition_id,
            "alloy": condition["alloy"],
            "source": "buoyancy masses" if values else "reported summary",
            "measurement_count": len(values) if values else "",
            "mean_g_cm3": fmean(values) if values else reported_mean,
            "standard_deviation_g_cm3": pstdev(values) if values else reported_sd,
            "reported_mean_g_cm3": reported_mean,
            "reported_standard_deviation_g_cm3": reported_sd,
        })
    return summaries, details


def save_figure(fig, path):
    fig.savefig(path, dpi=190, facecolor="white")
    plt.close(fig)


def decorate_axis(ax, grid_axis="x"):
    ax.set_axisbelow(True)
    ax.grid(axis=grid_axis, color="#dbe3e9", linewidth=0.75)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#b8c6d1")
    ax.tick_params(length=0, pad=7)


def add_alloy_legend(fig):
    handles = [
        Line2D([], [], marker=marker, color=color, linestyle="none", label=label)
        for color, marker, label in ALLOYS.values()
    ]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.031, 0.89),
               frameon=False, ncol=2, handletextpad=0.4)


def plot_tensile(metadata, summaries, path):
    fig, axes = plt.subplots(1, 3, figsize=(11.7, 4.7), sharey=True)
    fig.subplots_adjust(left=0.236, right=0.975, top=0.70, bottom=0.16, wspace=0.34)
    fig.text(0.04, 0.925, "Tensile properties by casting condition", fontsize=19, weight="bold")
    add_alloy_legend(fig)

    positions = list(range(len(summaries)))
    for ax, (key, title, unit) in zip(axes, TENSILE_METRICS):
        lower = min(row[key] - row[f"{key}_population_sd"] for row in summaries)
        upper = max(row[key] + row[f"{key}_population_sd"] for row in summaries)
        low = 0 if unit == "%" else lower - 0.07 * (upper - lower)
        ax.set_xlim(low, low + 1.25 * (upper - low))
        ax.set_title(title, loc="left", pad=12, fontsize=11, weight="bold")
        ax.set_xlabel(unit)
        decorate_axis(ax)
        for position, row in zip(positions, summaries):
            color, marker, _ = ALLOYS[row["alloy"]]
            value, deviation = row[key], row[f"{key}_population_sd"]
            ax.errorbar(value, position, xerr=deviation, fmt=marker, markersize=6.5,
                        color=color, capsize=3, linewidth=1.3, zorder=3)
            ax.annotate(f"{value:.2f}", (value + deviation, position), xytext=(7, 0),
                        textcoords="offset points", va="center", color=color, fontsize=9)

    condition_labels = [
        f'#{row["condition_id"]} · {row["wall_thickness_mm"]} mm · '
        f'{row["heat_treatment"]} · {row["feed_speed_m_s"]} m/s'
        for row in metadata
    ]
    axes[0].set_yticks(positions, condition_labels)
    axes[0].set_ylim(len(summaries) - 0.43, -0.57)
    fig.text(0.04, 0.05, "Mean ± population SD. Six records per condition; condition 3 UTS uses five valid values.",
             color="#4d5e6c", fontsize=9)
    save_figure(fig, path)


def plot_density_and_hardness(density, hardness, path):
    fig, (density_ax, hardness_ax) = plt.subplots(1, 2, figsize=(11.7, 4.9))
    fig.subplots_adjust(left=0.075, right=0.95, top=0.74, bottom=0.17, wspace=0.65)
    fig.text(0.04, 0.925, "Density and Vickers hardness", fontsize=19, weight="bold")
    add_alloy_legend(fig)

    for position, row in enumerate(density):
        color, marker, _ = ALLOYS[row["alloy"]]
        facecolor = color if row["measurement_count"] else "white"
        density_ax.errorbar(row["mean_g_cm3"], position, xerr=row["standard_deviation_g_cm3"],
                           fmt=marker, markersize=6, color=color, markerfacecolor=facecolor,
                           capsize=3, linewidth=1.3)
    density_ax.set_yticks(range(len(density)), [row["condition_id"] for row in density])
    density_ax.set_ylim(len(density) - 0.43, -0.57)
    density_ax.set_title("Density by casting condition", loc="left", pad=12, weight="bold")
    density_ax.set_xlabel("Density (g/cm³), mean ± standard deviation")
    density_ax.set_ylabel("Condition ID")
    decorate_axis(density_ax)

    means = [float(row["mean_hv10"]) for row in hardness]
    for position, (row, mean, color) in enumerate(zip(hardness, means, ("#647a89", "#136c87"))):
        hardness_ax.barh(position, mean, color=color, height=0.43)
        hardness_ax.annotate(row["mean_hv10"], (mean, position), xytext=(7, 0),
                            textcoords="offset points", va="center", color=color)
    hardness_ax.set_yticks(range(len(hardness)), [row["process"] for row in hardness])
    hardness_ax.set_ylim(len(hardness) - 0.55, -0.45)
    hardness_ax.set_xlim(0, max(means) * 1.24)
    hardness_ax.set_title("Hardness by casting process", loc="left", pad=12, weight="bold")
    hardness_ax.set_xlabel("Mean hardness (HV10)")
    decorate_axis(hardness_ax)
    fig.text(0.04, 0.05, "Filled markers use buoyancy masses. Open markers use reported summaries. Hardness uses 18 indents per specimen.",
             color="#4d5e6c", fontsize=9)
    save_figure(fig, path)


def write_comparisons(tensile, path):
    by_id = {row["condition_id"]: row for row in tensile}
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([
            "alloy", "baseline_condition_id", "comparison_condition_id", "parameter_change",
            "delta_uts_mpa", "delta_yield_strength_mpa", "delta_elongation_percentage_points",
        ])
        for baseline_id, comparison_id, change in COMPARISONS:
            baseline, comparison = by_id[baseline_id], by_id[comparison_id]
            differences = [
                f"{float(comparison[key]) - float(baseline[key]):.2f}"
                for key, _, _ in TENSILE_METRICS
            ]
            writer.writerow([baseline["alloy"], baseline_id, comparison_id, change, *differences])


def plot_example_traces(trace_index, tensile, output_dir):
    index = read_csv(trace_index, ["trace_id", "condition_id", "trace_csv"])
    summaries = {row["condition_id"]: row for row in tensile}
    fig, (full, detail) = plt.subplots(1, 2, figsize=(11.7, 5), width_ratios=(1.65, 1))
    fig.subplots_adjust(left=0.09, right=0.965, top=0.72, bottom=0.175, wspace=0.35)
    fig.text(0.04, 0.925, "Engineering stress–strain response", fontsize=19, weight="bold")
    full.set_title("Two instrument export examples", loc="left", weight="bold", pad=12)
    detail.set_title("Castaduct-42 serrated flow", loc="left", weight="bold", pad=12)
    detail.set_xlim(2.48, 3.40)
    detail.set_ylim(220, 252)
    for ax in (full, detail):
        ax.set_xlabel("Engineering strain (%)")
        ax.set_ylabel("Engineering stress (MPa)")
        decorate_axis(ax, "both")

    peaks = []
    for entry in index:
        condition_id = entry["condition_id"]
        condition = summaries[condition_id]
        path = trace_index.parent / entry["trace_csv"]
        records = read_csv(path, ["strain_pct", "stress_mpa", "time_s"])
        strain, stress, times = [], [], []
        for line, row in enumerate(records, start=2):
            location = f"{path}, row {line}"
            strain.append(number(row, "strain_pct", location))
            stress.append(number(row, "stress_mpa", location))
            times.append(number(row, "time_s", location))
        if len(stress) < 2 or any(a >= b for a, b in zip(times, times[1:])) or max(stress) <= 0:
            raise ValueError(f"{path}: expected positive tensile stress and strictly increasing time samples")

        color, _, label = ALLOYS[condition["alloy"]]
        name = f'{entry["trace_id"]} · {label.split(" · ")[0]}'
        peak = max(range(len(stress)), key=stress.__getitem__)
        full.plot(strain, stress, color=color, linewidth=1.35, label=name)
        full.scatter(strain[peak], stress[peak], color=color, s=22, zorder=3)
        full.annotate(f"{stress[peak]:.2f} MPa", (strain[peak], stress[peak]), xytext=(3, 10),
                      textcoords="offset points", color=color, fontsize=9)
        if condition["alloy"] == "AlMg4Fe2":
            detail.plot(strain, stress, color=color, linewidth=1.15)
        peaks.append({
            "trace_id": entry["trace_id"], "associated_condition_id": condition_id,
            "alloy": condition["alloy"], "record_count": len(stress),
            "max_engineering_stress_mpa": stress[peak], "strain_at_peak_pct": strain[peak],
            "time_at_peak_s": times[peak], "last_recorded_strain_pct": strain[-1],
            "screened_condition_mean_uts_mpa": condition["uts_mpa"],
        })

    full.set_ylim(0, max(peak["max_engineering_stress_mpa"] for peak in peaks) * 1.12)
    fig.legend(*full.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.031, 0.89),
               frameon=False, ncol=2)
    fig.text(0.04, 0.048, "Examples are plotted in acquisition order. Markers show maximum recorded engineering stress.",
             color="#4d5e6c", fontsize=9)
    save_figure(fig, output_dir / "tensile-stress-strain.png")
    write_records(output_dir / "tensile-example-peaks.csv", peaks)


def plot_report(output_dir):
    data = PROJECT / "data"
    reported = data / "reported"
    metadata = read_csv(reported / "tensile.csv", [
        "condition_id", "alloy", "wall_thickness_mm", "heat_treatment", "feed_speed_m_s",
        *TENSILE_KEYS,
    ])
    recorded_density = read_csv(reported / "density.csv", [
        "condition_id", "mean_g_cm3", "standard_deviation_g_cm3",
    ])
    hardness = read_csv(reported / "hardness.csv", ["process", "mean_hv10"])
    tensile, issues = summarize_tensile(metadata, data / "tensile" / "specimens.csv")
    density, details = summarize_density(metadata, recorded_density, data / "density" / "buoyancy.csv")
    output_dir.mkdir(parents=True, exist_ok=True)
    plot_tensile(metadata, tensile, output_dir / "tensile-properties.png")
    plot_density_and_hardness(density, hardness, output_dir / "density-hardness.png")
    plot_example_traces(data / "tensile" / "traces.csv", tensile, output_dir)
    write_comparisons(tensile, output_dir / "tensile-comparisons.csv")
    write_records(output_dir / "tensile-condition-summary.csv", tensile)
    write_records(output_dir / "tensile-data-checks.csv", issues,
                  ["condition_id", "specimen_id", "uts_mpa", "yield_strength_mpa", "reason", "handling"])
    write_records(output_dir / "density-condition-summary.csv", density)
    write_records(output_dir / "density-measurements.csv", details)


def number(row, key, location):
    try:
        value = float(row[key])
    except (TypeError, ValueError):
        raise ValueError(f"{location}: {key} must be numeric") from None
    if not math.isfinite(value):
        raise ValueError(f"{location}: {key} must be finite")
    return value


def normalize_export(source, output):
    if source.resolve() == output.resolve():
        raise ValueError("The output must be a different file from the original export")
    rows = read_csv(source, INSTRUMENT_COLUMNS, delimiter="\t")
    normalized = []
    for line, row in enumerate(rows, start=2):
        location = f"{source}, row {line}"
        if None in row:
            raise ValueError(f"{location}: unexpected extra fields")
        values = {key: (row[heading] or "").strip().replace(",", ".")
                  for heading, key in INSTRUMENT_COLUMNS.items()}
        for key in values:
            number(values, key, location)
        normalized.append(values)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_records(output, normalized)


def load_raw_tensile(manifest):
    rows = read_csv(manifest, [
        "specimen_id", "condition_id", "cross_section_mm2", "gauge_length_mm", "trace_csv",
    ])
    traces = {}
    for line, row in enumerate(rows, start=2):
        location = f"{manifest}, row {line}"
        specimen = (row["specimen_id"] or "").strip()
        condition = (row["condition_id"] or "").strip()
        trace_file = (row["trace_csv"] or "").strip()
        if not specimen or not condition or not trace_file or specimen in traces:
            raise ValueError(f"{location}: each specimen needs a unique ID, a condition ID and a trace path")
        area = number(row, "cross_section_mm2", location)
        gauge_length = number(row, "gauge_length_mm", location)
        if area <= 0 or gauge_length <= 0:
            raise ValueError(f"{location}: original cross section and gauge length must be positive")

        trace_path = manifest.parent / trace_file
        trace = read_csv(trace_path, ["force_n", "extension_mm"])
        strain_pct, stress_mpa = [], []
        for point, reading in enumerate(trace, start=2):
            trace_location = f"{trace_path}, row {point}"
            strain_pct.append(number(reading, "extension_mm", trace_location) / gauge_length * 100)
            stress_mpa.append(number(reading, "force_n", trace_location) / area)
        if len(stress_mpa) < 2 or max(stress_mpa) <= 0:
            raise ValueError(f"{trace_path}: expected at least two readings and positive maximum stress")
        if not all(map(math.isfinite, strain_pct + stress_mpa)):
            raise ValueError(f"{trace_path}: converted stress and strain must be finite")
        traces[specimen] = (condition, strain_pct, stress_mpa)
    return traces


def plot_raw_tensile(manifest, output_dir):
    traces = load_raw_tensile(manifest)
    output_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9.5, 5.7), layout="constrained")
    fig.suptitle("Engineering stress–strain curves", fontsize=19, weight="bold")
    ax.set_xlabel("Engineering strain (%)")
    ax.set_ylabel("Engineering stress (MPa)")
    decorate_axis(ax, "both")

    peaks = []
    for specimen, (condition, strain, stress) in traces.items():
        curve, = ax.plot(strain, stress, linewidth=1.55, label=f"{specimen} · condition {condition}")
        peak_index = max(range(len(stress)), key=stress.__getitem__)
        ax.scatter(strain[peak_index], stress[peak_index], color=curve.get_color(), s=25, zorder=3)
        peaks.append([specimen, condition, f"{stress[peak_index]:.6g}", f"{strain[peak_index]:.6g}"])

    ax.legend(loc="upper left", bbox_to_anchor=(1.015, 1), frameon=False)
    save_figure(fig, output_dir / "engineering-stress-strain.png")
    with (output_dir / "raw-tensile-peaks.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["specimen_id", "condition_id", "max_engineering_stress_mpa", "strain_at_peak_pct"])
        writer.writerows(peaks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command")
    report = commands.add_parser("report", help="Analyze the supplied project data (default)")
    report.add_argument("--output-dir", type=Path, default=PROJECT / "results")
    raw = commands.add_parser("raw", help="Plot engineering curves from normalized instrument exports")
    raw.add_argument("--manifest", type=Path, required=True)
    raw.add_argument("--output-dir", type=Path, default=PROJECT / "results" / "raw-tensile")
    normalize = commands.add_parser("normalize-export", help="Convert an original instrument TXT export to CSV")
    normalize.add_argument("source", type=Path)
    normalize.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "raw":
            plot_raw_tensile(args.manifest, args.output_dir)
        elif args.command == "normalize-export":
            normalize_export(args.source, args.output)
        elif args.command == "report":
            plot_report(args.output_dir)
        else:
            plot_report(PROJECT / "results")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
