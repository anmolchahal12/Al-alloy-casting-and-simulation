import numpy as np
import matplotlib.pyplot as plt
from google.colab import files
from matplotlib.ticker import MultipleLocator
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from scipy.interpolate import griddata

# ============================================================
# PARSING
# ============================================================
def parse_flow3d_data(filename):
    """Parse FLOW-3D data"""
    y_data, z_data, scl2_data = [], [], []

    with open(filename, "r") as f:
        lines = f.readlines()

    reading_data = False

    for line in lines:
        line = line.strip()
        if not line:
            continue

        if ("x" in line.lower()) and ("y" in line.lower()) and ("z" in line.lower()) and ("scl2" in line.lower()):
            reading_data = True
            continue

        if "Mesh Block" in line:
            reading_data = False
            continue

        if reading_data:
            try:
                parts = line.split()
                if len(parts) == 5:
                    y_data.append(float(parts[1]))
                    z_data.append(float(parts[2]))
                    scl2_data.append(float(parts[4]))
                elif len(parts) == 4:
                    y_data.append(float(parts[1]))
                    z_data.append(float(parts[2]))
                    scl2_data.append(float(parts[3]))
            except (ValueError, IndexError):
                continue

    return np.array(y_data), np.array(z_data), np.array(scl2_data)

def process_file(filename, y_zero, z_zero, y_min=20):
    """Process single file"""
    y, z, scl2 = parse_flow3d_data(filename)

    if len(y) == 0:
        return None, None, None, filename

    y_mm = (y - y_zero) * 1000
    z_mm = (z - z_zero) * 1000

    mask = (z_mm >= 0) & (y_mm >= y_min)
    y_plot = y_mm[mask]
    z_plot = z_mm[mask]
    scl2_plot = scl2[mask]

    print(f"  ✓ {filename}: Z=[{z_plot.min():.2f}, {z_plot.max():.2f}] mm")

    return y_plot, z_plot, scl2_plot, filename

# ============================================================
# STACKED VERTICAL PLOT
# ============================================================
def plot_stacked(datasets, max_scl2=60):
    """Create stacked vertical comparison"""

    n_plots = len([d for d in datasets if d[0] is not None])

    fig, axes = plt.subplots(n_plots, 1, figsize=(14, 3*n_plots))
    if n_plots == 1:
        axes = [axes]

    # Custom colormap: black at 0, blue at tiny values, red at max
    cmap = plt.cm.jet
    cmap.set_bad('black')
    cmap.set_under('black')

    norm = Normalize(vmin=0.01, vmax=max_scl2)  # 0.01 starts blue

    plot_idx = 0
    for y_mm, z_mm, scl2_vals, filename in datasets:
        if y_mm is None:
            continue

        ax = axes[plot_idx]

        # Grid
        yi = np.linspace(y_mm.min(), y_mm.max(), 500)
        zi = np.linspace(0, 5, 200)
        yi_grid, zi_grid = np.meshgrid(yi, zi)

        # Interpolate
        points = np.column_stack([y_mm, z_mm])
        scl2_grid = griddata(points, scl2_vals, (yi_grid, zi_grid),
                            method='cubic', fill_value=np.nan)

        # Mask values <= 0 as NaN (will show black)
        scl2_grid = np.where(scl2_grid <= 0, np.nan, scl2_grid)
        scl2_grid = np.clip(scl2_grid, 0.01, max_scl2)

        # Plot
        contour = ax.pcolormesh(yi_grid, zi_grid, scl2_grid,
                               cmap=cmap, norm=norm, shading='gouraud')

        # Title
        case_name = filename.split('.txt')[0].replace(',', '.').replace(' ', ' ')
        ax.set_title(f"Surface Defect Concentration - {case_name}",
                    fontsize=11, fontweight="bold", loc='left')
        ax.set_ylabel("Z Position (mm)", fontsize=10)

        # Only show X-label on bottom plot
        if plot_idx == n_plots - 1:
            ax.set_xlabel("Y Position (mm)", fontsize=10)

        ax.set_xlim(20, 180)
        ax.set_ylim(0, 5)
        ax.set_facecolor("black")
        ax.xaxis.set_major_locator(MultipleLocator(20))
        ax.yaxis.set_major_locator(MultipleLocator(1))
        ax.grid(True, color="white", linestyle="--", linewidth=0.3, alpha=0.2)

        plot_idx += 1

    # Single colorbar on the right
    fig.subplots_adjust(right=0.92)
    cbar_ax = fig.add_axes([0.94, 0.15, 0.015, 0.7])
    cbar = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cbar_ax)
    cbar.set_label('scl2 Concentration', fontsize=10, fontweight='bold')

    plt.tight_layout(rect=[0, 0, 0.93, 1])
    plt.savefig("comparison_stacked.png", dpi=300, bbox_inches="tight", facecolor="white")
    plt.show()

    print("\n✓ Saved: comparison_stacked.png")

# ============================================================
# MAIN
# ============================================================
print("="*60)
print("FLOW-3D Stacked Comparison")
print("="*60)

print("\n📂 Upload 4 FLOW-3D files:")
uploaded = files.upload()

filenames = list(uploaded.keys())
filenames.sort()

print("\n" + "="*60)
print("Processing...")
print("="*60)

datasets = []
for fname in filenames:
    y_zero = 0.125
    z_zero = 0.08425
    result = process_file(fname, y_zero, z_zero, y_min=20)
    if result[0] is not None:
        datasets.append(result)

print("\n" + "="*60)
print("Creating stacked plot...")
print("="*60)
plot_stacked(datasets, max_scl2=60)

files.download("comparison_stacked.png")

print("\n" + "="*60)
print("✅ DONE!")
print("="*60)
