# Data and provenance

The input directories preserve the distinction between instrument measurements, reported condition values, and archived solver views. Python writes regenerated plots and derived numerical tables to [`results/`](../results/).

| Input | Contents | Used for |
| --- | --- | --- |
| [`tensile/source/`](tensile/source/) | Original instrument TXT files and the specimen workbook with personal metadata removed | Source measurements for the tensile analysis |
| [`tensile/`](tensile/) | Forty-two specimen records across seven conditions and two normalized instrument traces in acquisition order | Stress–strain plots, peak values, screened means, and condition comparisons |
| [`density/`](density/) | Available matched mass readings in air and water | Archimedes density calculations and replicate statistics |
| [`microstructure/`](microstructure/) | Two calibrated original optical fields corresponding to Figure 9 | Inspection of the full fields and scale bars alongside the original PDF figure |
| [`simulation/`](simulation/) | Image extracts of the FLOW-3D mesh and six archived result figures | Reproducible figure layouts using the original legends and solver views |
| [`reported/`](reported/) | Reference values transcribed from the project records | Comparison with calculated summaries and context for hardness and density |

The technical notes document the source locations, processing decisions, and which original outputs can be reproduced. [Mechanical analysis](../docs/mechanical-analysis.md) · [Optical microscopy](../docs/hpdc-experiment.md) · [Simulation](../docs/casting-simulation.md)

Use the [data intake guide](raw/README.md) for additional specimen or FLOW-3D exports.
