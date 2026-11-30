# Raw data intake

Keep additional instrument and simulation exports here for local analysis. The versioned [original tensile files](../tensile/source/) contain the two supplied instrument exports and specimen workbook. The [data index](../README.md) also lists the optical fields and archived solver views.

## Tensile tests

Save the original instrument exports and create a normalized CSV for each individual tensile test. Use UTF-8, comma delimiters and decimal points. Preserve the acquisition order so that the stress drops remain visible.

The **manifest** CSV has this header:

```csv
specimen_id,condition_id,cross_section_mm2,gauge_length_mm,trace_csv
```

Each `specimen_id` identifies one tested coupon. Its `condition_id` can match the [casting condition IDs](../reported/tensile.csv). `cross_section_mm2` is the measured original gauge cross-sectional area, for example width × thickness for a rectangular coupon. `gauge_length_mm` is the extensometer's original gauge length. `trace_csv` is the path to the normalized data, relative to the manifest directory or absolute.

Each **trace** CSV has this header:

```csv
force_n,extension_mm
```

Use zero-referenced tensile force in newtons and zero-referenced gauge extension in millimetres from the extensometer. Retain the complete tensile segment through the maximum load. Use the instrument's test records to resolve extensometer removal, machine resets, or a change to crosshead displacement before normalizing the trace. Additional acquisition data such as time can stay in separate columns.

```sh
python scripts/plot_mechanical.py raw \
  --manifest data/raw/tensile/manifest.csv \
  --output-dir results/raw-tensile
```

This plots engineering stress (`force_n / cross_section_mm2`, in MPa) against engineering strain (`100 × extension_mm / gauge_length_mm`, in percent). It also exports maximum engineering stress and the strain at that point for each supplied trace. Yield strength and elongation at break require a verified yield procedure and fracture endpoint or the corresponding instrument results.

## Simulation exports

See the [FLOW-3D postprocessing guide](../../docs/flow3d-postprocessing.md) for the input fields, section selection, and commands used to plot the surface-defect scalar.
