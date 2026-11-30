# FLOW-3D section post-processing

The original Google Colab workflow made four stacked YZ maps of the FLOW-3D surface-defect tracer field, `scl2`. The source was transcribed from `Code.docx`, with Word indentation normalized to Python spaces. In Colab, run the script and upload the four section exports. It sorts them by filename, builds the stacked plot and downloads `comparison_stacked.png`. [Original Colab script](../scripts/flow3d_sdc_colab_original.py)

![Four original FLOW-3D YZ section maps with a shared concentration legend](../results/source/reported-flow3d-sdc.png)

*The original PNG is byte-identical to the output embedded next to the code in `Code.docx`. It also matches the plot reproduced as Fig. 10 in the casting simulation record (PDF p. 14). The 2 mm and 0.5 m/s panel is labeled export 36, while the other panels are labeled export 9. Physical snapshot times remain unverified.*

## Rebuild the image gallery

`python scripts/assemble_simulation_figures.py` formats Figs. 4 and 6–11 from the [archived image assets](../data/simulation/README.md). It writes the PNGs shown in the [casting simulation analysis](casting-simulation.md#results-and-figure-gallery), retaining the original viewport color scales and the Fig. 10 raster plot.

## Rebuild from solver exports

The local Python CLI retains the coordinate offsets, cubic interpolation and shared display range. It validates the export shape, reports malformed samples and displays unfilled interpolation regions separately from low concentrations. [Local command-line script](../scripts/plot_flow3d_sdc.py)

Save one YZ section per case as a whitespace-delimited UTF-8 text export. The supported layouts are `X Y Z scl2` and `X Y Z field scl2`, where `field` is an unused column. X, Y and Z are in metres. The file may contain multiple `Mesh Block` sections with repeated headers. Keep case metadata alongside each export, including speed, wall thickness, section plane and physical solver time. The software display name and export units should be recorded with the field.

```bash
python scripts/plot_flow3d_sdc.py \
  --case '2 mm | 0.5 m/s' data/raw/flow3d/2mm-0.5mps.txt \
  --case '2 mm | 1.0 m/s' data/raw/flow3d/2mm-1.0mps.txt \
  --case '5 mm | 0.5 m/s' data/raw/flow3d/5mm-0.5mps.txt \
  --case '5 mm | 1.0 m/s' data/raw/flow3d/5mm-1.0mps.txt \
  --output results/simulation/flow3d-sdc-from-exports.png
```

The defaults shift Y and Z by 0.125 m and 0.08425 m, respectively, then display Y = 20–180 mm and Z = 0–5 mm. The script interpolates the selected samples to a 500 × 200 grid. Gray marks points outside the interpolation support, values below 0.01 use the under-range color and values above 60 saturate at the top of the shared scale. The interpolator uses the convex hull of the samples and can bridge gaps or overshoot sharp gradients. Interpret narrow features using the original mesh or an appropriate geometry mask.

The four archived section images support qualitative spatial comparisons. Their source text exports and physical time metadata are required to regenerate the scalar fields or establish frame alignment. The tracer represents a model for surface-derived defects, while confirmation of inclusions or porosity requires physical characterization. [Barkhudarov and Hirt, *Tracking Defects*](https://www.flow3d.com/wp-content/uploads/2014/08/Tracking-Defects.pdf), [paper mirror](https://www.flow3d.co.kr/wp-content/uploads/Lost-Form.pdf)
