# Mechanical properties of the die cast alloys

## Tensile response

![Engineering stress–strain curves for the two instrument exports with a magnified view of the serrated Castaduct-42 trace](../results/tensile-stress-strain.png)

| Instrument example | Associated condition | Readings | Peak engineering stress | Strain at peak |
| --- | --- | ---: | ---: | ---: |
| 226D (AlSi9Cu3Fe) | 1 | 9,193 | 300.52 MPa | 0.917% |
| Castaduct-42 (AlMg4Fe2) | 3 | 25,337 | 274.41 MPa | 6.439% |

The curves use the engineering strain and stress channels in the two [normalized instrument exports](../data/tensile/traces.csv). The parser retains every reading in acquisition order. It reads the peak directly from the stress channel and takes strain from the same row. The exports match the shape and approximate peaks of the project report's stress–strain graphic. Condition labels follow that graphic and the example export labels. No specimen-level link between the two exports and the tensile workbook was supplied. The last logged strain is included in the [peak table](../results/tensile-example-peaks.csv). Elongation at break comes from the specimen metrics because the two traces end with load still present. [226D raw instrument export](../data/tensile/source/tensile-trace-01.txt) · [Castaduct-42 raw instrument export](../data/tensile/source/tensile-trace-03.txt)

### Why the Castaduct-42 curve rises and drops repeatedly

The stress rises as the alloy work-hardens in plastic deformation. The small repeated drops in Castaduct-42 are consistent with the **Portevin–Le Chatelier effect**. Dissolved magnesium temporarily pins moving dislocations, so stress builds until they break free and localized plastic strain advances. Each release produces a short stress drop. The manufacturer documents this response for Castaduct-42. The magnified trace retains the recorded serrations without smoothing. A broader reduction in engineering stress after peak load can arise from necking, including while local true stress continues to rise. [Rheinfelden Alloys, Castaduct-42 mechanical properties and Fig. 3](https://rheinfelden-alloys.eu/wp-content/uploads/2018/01/Handbook-Al-HPDC-Alloys-for-Structural-Casts_RHEINFELDEN-ALLOYS_2017_EN.pdf#page=31) · [Tensile study of dynamic strain aging in Al–Mg alloys](https://doi.org/10.3390/ma15144965)

## Strength and ductility by casting condition

![Mean ultimate tensile strength, yield strength and elongation at break with standard deviations for seven casting conditions](../results/tensile-properties.png)

The 100 kN tensile tester used measured gauge dimensions and a digital extensometer. The [specimen dataset](../data/tensile/specimens.csv) has 42 recorded property rows across seven conditions, with six rows per condition. The plotted means and population standard deviations summarize those records. The tested 226D conditions reached **266.83–370.83 MPa** mean UTS and **0.66–2.98%** mean elongation at break. The tested Castaduct-42 conditions reached **215.15–256.90 MPa** screened mean UTS and **3.90–7.02%** mean elongation at break.

The original condition 3 mean of 218.77 MPa UTS includes a specimen entry of **28.1 MPa UTS and 138.5 MPa yield strength**. Since ultimate tensile strength is the maximum engineering stress reached, it cannot be below the yield strength in the same tensile test. The analysis retains the original entry and screens that UTS value from the calculated statistics, giving **256.90 MPa from five UTS records**. The six measured yield and elongation values remain in those respective summaries. The data lack the linked instrument record needed to determine a replacement for the flagged UTS. See the [data check](../results/tensile-data-checks.csv) and [condition summary](../results/tensile-condition-summary.csv) for the calculation and original comparator.

| Change from the alloy's 5 mm, as-cast, 0.5 m/s condition | 226D ΔUTS / Δelongation | Castaduct-42 ΔUTS / Δelongation |
| --- | ---: | ---: |
| Reduce wall thickness to 2 mm | +31.17 MPa / −0.12 pp | −5.50 MPa / −2.52 pp |
| Add T6 heat treatment | +71.83 MPa / +2.04 pp | −41.75 MPa / −3.12 pp |
| Increase feed speed to 1.2 m/s | −32.17 MPa / −0.27 pp | Unavailable |

Differences use unrounded specimen-derived means and express elongation changes in percentage points. The fast-feed condition uses 1.2 m/s from the recorded condition settings. The screened Castaduct-42 thickness difference is small relative to specimen scatter. The 226D T6 comparison showed the clearest combined gains in strength and elongation. Precipitation hardening and changes in eutectic silicon morphology are plausible contributors. In the single faster-feed comparison, lower strength and elongation coincide with the changed filling condition. The tensile records alone cannot identify the cause. See the [comparison CSV](../results/tensile-comparisons.csv) for yield strength changes and the [HPDC experiment](hpdc-experiment.md) for process and microscopy context.

## Density and Vickers hardness

![Density means and population standard deviations from buoyancy measurements or project summaries, and hardness averages for gravity casting and HPDC](../results/density-hardness.png)

The supplied [buoyancy masses](../data/density/buoyancy.csv) support 30 density calculations across conditions 4–7. Density is calculated as `water density × mass in air / (mass in air − submerged mass)` using the workbook value of 0.999247 g/cm³ at 14 °C. Conditions 1–3 retain the available project summaries. The original workbook used six readings to calculate standard deviations for conditions 6 and 7 even though it contained nine mass pairs per condition. Recalculation with all nine gives **0.008332** and **0.002365 g/cm³** respectively. The [density summary](../results/density-condition-summary.csv) includes both sets of values and identifies provenance for each condition.

Density clustered near **2.76–2.78 g/cm³** for 226D and **2.67–2.68 g/cm³** for Castaduct-42, consistent with the supplier reference values. The observed bulk density variation does not quantify porosity. In a separate comparison, gravity casting averaged **110 HV10** and HPDC **115.22 HV10**, with 18 indents per specimen. The HPDC specimen had a harder near-edge region. The hardness result and figure identify the processes directly, while the letter labels elsewhere in the source are inconsistent.

## Reproduce the analysis

```sh
python -m pip install -r requirements.txt
python scripts/plot_mechanical.py
```

The [Python script](../scripts/plot_mechanical.py) reads the normalized specimen properties, density mass pairs and two full instrument example exports. The [project report values](../data/reported/) supply casting conditions, numerical comparators and hardness summaries. The [original tensile exports](../data/tensile/source/) retain their original bytes under descriptive filenames. The [specimen workbook](../data/tensile/source/tensile-specimen-metrics.xlsx) preserves the seven sheets, cell values and formulas, with the creator, last-editor and local file-path metadata removed.

To regenerate the two trace CSVs from the original exports, run:

```sh
python scripts/plot_mechanical.py normalize-export data/tensile/source/tensile-trace-01.txt data/tensile/example-01.csv
python scripts/plot_mechanical.py normalize-export data/tensile/source/tensile-trace-03.txt data/tensile/example-03.csv
```

Normalization preserves the numeric fields and measurement order, converts decimal commas to decimal points and uses unit-bearing column names. See [raw data intake](../data/raw/) for the force and extensometer format for additional traces.
