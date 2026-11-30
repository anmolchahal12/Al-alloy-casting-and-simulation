"""Rebuild the project figures and numerical tables from the versioned inputs."""

import subprocess
import sys
from pathlib import Path


def main():
    project = Path(__file__).resolve().parent
    scripts = (
        "plot_microstructure.py",
        "plot_mechanical.py",
        "assemble_simulation_figures.py",
    )
    for script in scripts:
        subprocess.run([sys.executable, str(project / "scripts" / script)], cwd=project, check=True)


if __name__ == "__main__":
    main()
