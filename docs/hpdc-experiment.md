# HPDC process and optical microstructure

## Process and specimens

The Frech DAK450-54 cold-chamber machine was used to make vacuum-assisted aluminium plates. A plunger advances the melt through the shot sleeve, accelerates to fill the cavity through the runner and gate, then applies holding pressure during early solidification. The clamps keep the steel die shut, the vacuum system evacuates air ahead of the metal, and ejectors release the plate. Rapid heat extraction near the die wall refines the solidification structure. A wave that folds over in the sleeve can entrain air before cavity filling. [Cooling-rate measurements on AlSi9Cu3](https://www.mdpi.com/2075-4701/11/2/186). [First-stage plunger speed and wave formation](https://journalmt.com/pdfs/mft/2023/04/07.pdf).

The casting matrix varied wall thickness from 2 to 5 mm and compared as-cast and T6 conditions in 226D (AlSi9Cu3(Fe)) and Castaduct-42 (AlMg4Fe2). The faster 1.2 m/s first-stage setting was tested on a 5 mm as-cast 226D plate. The standard first-stage setting was 0.5 m/s. Density by buoyancy, extensometer tensile testing and a separate HV10 comparison are covered in the [mechanical analysis](mechanical-analysis.md).

| Alloy | Selected supplier composition limits by mass |
| --- | --- |
| 226D, EN AC-46000 | 8.0–11.0% Si, 2.0–4.0% Cu, ≤1.3% Fe, ≤0.55% Mn |
| Castaduct-42 | 4.0–4.6% Mg, 1.5–1.7% Fe, ≤0.2% Si |

The recorded T6 procedure used a 450 °C hold for 5 h, a water quench and ageing at 200 °C for 2 h. The composition limits describe the grades supplied. Specimen-level composition measurements are unavailable. [226D alloy datasheet](https://lenaal.com.pl/en/wp-content/uploads/sites/2/2017/03/Alloy-properties.pdf) · [Castaduct-42 technical handbook](https://rheinfelden-alloys.eu/wp-content/uploads/2018/01/Handbook-Al-HPDC-Alloys-for-Structural-Casts_RHEINFELDEN-ALLOYS_2017_EN.pdf#page=30)

## Two-alloy optical comparison

![Annotated 1000× optical micrographs of 2 mm as-cast 226D and Castaduct-42, both with their original 20 µm scale bars](../results/microstructure/two-mm-alloy-comparison.png)

*Reconstructed from the original optical TIFFs corresponding to Fig. 9 in the HPDC technical record, §4.2. Both plates were as-cast, 2 mm thick, vacuum assisted and produced at 0.5 m/s first-stage plunger speed. Transverse sections were mounted, ground and polished before imaging with a Leica optical microscope. The comparison uses full interior fields from Sample 1 and Sample 6 at the same calibration.*

| Alloy | What the selected section shows | Phase interpretation |
| --- | --- | --- |
| 226D (AlSi9Cu3(Fe)) | Light primary α-Al dendrites, a pronounced darker interdendritic network and discrete compact or elongated particles. | The network is consistent with the Al–Si eutectic. Compact and elongated particles may be Fe/Mn-rich intermetallics. Cu-rich θ-Al₂Cu is a candidate for some interdendritic features. |
| Castaduct-42 (AlMg4Fe2) | A continuous light α-Al matrix, finer discontinuous interdendritic features and a conspicuous elongated particle in the selected field. | The supplier documents Mg in α-Al solid solution, with an Al–Fe eutectic containing Al₁₃Fe₄. Some elongated particles are consistent with Fe-rich intermetallics. |

Phase assignments combine optical morphology with the alloy references. Confirming individual phases would require compositional or diffraction evidence. A single field per alloy supports a qualitative comparison of microconstituents. [HPDC AlSi9Cu3(Fe) microstructure study](https://www.research.unipd.it/handle/11577/2906101). [Rheinfelden Castaduct-42 micrographs and composition](https://rheinfelden-alloys.eu/wp-content/uploads/2018/01/Handbook-Al-HPDC-Alloys-for-Structural-Casts_RHEINFELDEN-ALLOYS_2017_EN.pdf#page=30).

## Reproduce the figure

```bash
python scripts/plot_microstructure.py
```

The two unmodified 2560 × 1920 TIFFs are in [`data/microstructure/`](../data/microstructure/). The script measures the 371-pixel horizontal scale bar labelled 20 µm in each TIFF, giving approximately 0.0539 µm/px and a 138 × 104 µm field of view. Marker locations are selected by visual inspection. Both panels retain their original scale bars.
