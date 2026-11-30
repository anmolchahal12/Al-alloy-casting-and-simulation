# High-Pressure Die Casting and Simulation of Aluminium Alloys

Python analysis of optical micrographs and tensile measurements from vacuum-assisted die-cast 226D and Castaduct-42 plates, alongside FLOW-3D comparisons of mould filling and defect indicators. The physical data cover 2 and 5 mm walls, first-stage plunger speed and T6 heat treatment.

## Microstructure

![Calibrated 1000× optical micrographs of 2 mm 226D and Castaduct-42](results/microstructure/two-mm-alloy-comparison.png)

Python rebuilt the Figure 9 comparison from the two original 1000× images at a common scale. The 226D field shows α-Al dendrites with interdendritic features consistent with Al–Si eutectic. The Castaduct-42 field shows an α-Al matrix with morphology consistent with an Al–Fe eutectic and Fe-rich intermetallics. The phase labels are optical interpretations. [Microstructure analysis](docs/hpdc-experiment.md) · [Source images](data/microstructure/) · [Python](scripts/plot_microstructure.py)

## Tensile response

![Engineering stress–strain curves from two tensile exports with a close-up of the Castaduct-42 serrations](results/tensile-stress-strain.png)

The two example traces peak at **300.52 MPa** for 226D and **274.41 MPa** for Castaduct-42. The repeated stress drops in Castaduct-42 are consistent with the Portevin–Le Chatelier effect. Across the specimen data, T6 raised mean 226D ultimate tensile strength (UTS) from **299.00 to 370.83 MPa** and mean elongation from **0.94% to 2.98%**. One Castaduct-42 entry lists tensile strength below yield. Its original value is preserved, and screening it raises the baseline mean UTS from **218.77 to 256.90 MPa**. [Measurements](data/tensile/) · [Condition summary](results/tensile-properties.png) · [Analysis](docs/mechanical-analysis.md) · [Python](scripts/plot_mechanical.py)

## Casting simulation

![Four FLOW-3D YZ sections comparing the surface-defect tracer across wall thickness and plunger speed](results/simulation/figure-10-surface-defect-section.png)

The four cases combine **2 and 5 mm** walls with **0.5 and 1.0 m/s** first-stage plunger speeds. The slower case shows a smoother shot-sleeve front, while the 5 mm cavity shows backfilling at both speeds. The Python gallery includes the mesh and all results in Figures 6–11, covering air entrainment, the face and section defect fields, and velocity sequences. The archived images support qualitative comparisons. Recomputing the fields requires the solver cases and exports. [Equations and figure gallery](docs/casting-simulation.md) · [Archived outputs](data/simulation/) · [Figure assembly](scripts/assemble_simulation_figures.py) · [Field post-processing](docs/flow3d-postprocessing.md)

[Combined discussion](docs/process-property-discussion.md) connects these observations to thickness, heat treatment and melt flow. Optical interpretation and technical reporting were project contributions by Anmol Chahal. The measurement records and original simulation outputs are shared project material.

## Run the Python analysis

With Python 3.10 or newer, run from the repository root.

```bash
python -m pip install -r requirements.txt
python run_analysis.py
```

The command rebuilds the tensile plots and tables, the optical comparison, and the seven simulation figure layouts. [Data and provenance](data/README.md) · [Generated figures and tables](results/) · [Python scripts](scripts/)
