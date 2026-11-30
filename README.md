# High-Pressure Die Casting and Simulation of Aluminium Alloys

## High-pressure die casting

In cold-chamber high-pressure die casting (HPDC), a plunger first advances molten aluminium through a partially filled shot sleeve. It then accelerates to fill the steel die through the runner and ingates. The first-stage speed affects whether the melt front advances smoothly or folds over and encloses air. Inside the die, the gate, cavity thickness and overflows influence how the front advances and where air accumulates. The die extracts heat as the casting solidifies, and holding pressure helps feed solidification shrinkage. Vacuum assistance was used for the physical castings.

## FLOW-3D simulation

### Model and parameters

The simulation used 226D, an Al–Si–Cu casting alloy, in a four-case comparison. The speeds are prescribed plunger speeds. Local melt velocities in the cavity and gates are separate solver outputs.

| Parameter | Values or modeled quantity |
| --- | --- |
| Cavity wall thickness | 2 and 5 mm |
| Plunger speed | 0.5 and 1.0 m/s |
| Grid spacing | 4 mm at the inlet, 2 mm in the runner and outflow channels, 1 mm at the ingates and cavity |
| Melt properties | Liquid density 2,445 kg/m³, viscosity 0.0013 Pa·s, heat capacity 1,056 J/(kg·K), conductivity 65 W/(m·K) |
| Solidification | Liquidus 593 °C, solidus 521 °C, latent heat of fusion 403 kJ/kg |
| Outputs compared | Shot-sleeve wave shape, cavity-fill sequence, local velocity magnitude, entrained-air fraction, and surface-defect tracer |

### Governing equations and numerical method

With an incompressible, Newtonian melt of constant density $\rho$ and dynamic viscosity $\mu$, conservation of mass and momentum give the Navier–Stokes equations

$$
\nabla\cdot\mathbf u=0,\qquad
\rho\left(\frac{\partial\mathbf u}{\partial t}+\mathbf u\cdot\nabla\mathbf u\right)
=-\nabla p+\mu\nabla^2\mathbf u+\rho\mathbf g .
$$

Here $\mathbf u$ is velocity, $p$ is pressure and $\mathbf g$ is gravity. The Reynolds number $\mathrm{Re}=\rho UL/\mu$ compares inertia with viscosity for a chosen speed $U$ and length $L$. A turbulence model can represent the effects of unresolved fluctuations. The images below plot velocity magnitude $|\mathbf u|$ and show free-surface shape.

FLOW-3D uses a structured Cartesian grid with finite-difference and face-flux approximations. A centered finite difference for a variable $\phi$ on uniform grid spacing $\Delta x$ is $(\phi_{i+1}-\phi_{i-1})/(2\Delta x)$. **FAVOR** represents the die geometry through the open volume and open face area of each grid cell. For a fixed, fully wetted cell without a mass source, the discrete continuity condition is $\sum_f A_f^{\mathrm{open}}\,\mathbf u_f\cdot\mathbf n_f=0$. **Volume of fluid** tracks how much of that available volume the melt occupies. A cell with melt fraction $0<F<1$ contains the free surface. Where capillarity is active, surface tension $\sigma$ relates the pressure jump to interface curvature $\kappa$ through $p_\ell-p_g=\sigma\kappa$ under the chosen sign convention.

A **finite-volume** balance integrates a conservation equation for $\phi$ over a cell of volume $V$. Over one time step $\Delta t$, the change stored in the cell and its outward face fluxes $\mathbf J_f$ balance the cell's source $s$.

$$
V\frac{\phi^{n+1}-\phi^n}{\Delta t}
+\sum_f A_f\,\mathbf J_f\cdot\mathbf n_f=Vs .
$$

Interior faces carry equal and opposite fluxes for their two neighbouring cells. In a **finite-element** formulation, one multiplies the differential equation by test functions and integrates it to obtain a weak form. For steady heat conduction with prescribed temperatures or insulated boundaries, interpolation with shape functions $N_j$ gives the discrete equation

$$
\sum_j T_j\int_\Omega k\,\nabla N_i\cdot\nabla N_j\,d\Omega
=\int_\Omega N_iq\,d\Omega .
$$

This finite-element example illustrates the distinction between nodal weak-form assembly and the structured-grid flow calculations used for the figures.

During filling, heat moves with the melt and conducts to the die. An enthalpy formulation accounts for the latent heat released as the liquid fraction $f_\ell$ falls

$$
\rho\left(\frac{\partial H}{\partial t}+\mathbf u\cdot\nabla H\right)
=\nabla\cdot(k\nabla T)+q,\qquad
H(T)=\int_{T_{\mathrm{ref}}}^{T}c_p(\theta)\,d\theta+L_f f_\ell(T).
$$

Entrained-air fraction and the surface-defect tracer describe different mechanisms. Air can be drawn into the liquid as a free-surface wave folds over. A defect model generates a tracer at the free surface and transports it through the liquid, representing the possible redistribution of surface contamination such as oxides. A generic conservative balance for a tracer concentration $c$ is

$$
\frac{\partial(Fc)}{\partial t}+\nabla\cdot(F\mathbf u c-FD\nabla c)=S.
$$

$D$ is an effective diffusivity and $S$ represents the model's source terms. The archived results support qualitative interpretation of air entrainment and tracer transport. Exact turbulence and capillary settings for the individual runs require the corresponding solver cases. [Numerical derivations and model settings](docs/casting-simulation.md) · [Flow Science defect-tracking study](https://www.flow3d.com/wp-content/uploads/2014/08/Tracking-Defects.pdf)

### Casting figures

![Casting geometry with the shot sleeve, runner, cavity and nested FLOW-3D mesh blocks](results/simulation/figure-04-mesh-geometry.png)

**Simulation Figure 4 · Mesh setup.** The spatial parameter was grid spacing, reduced from 4 mm at the inlet to 1 mm through the ingates and cavity. This puts about two cells across a grid-aligned 2 mm wall, which limits the resolution of narrow features.

![Liquid velocity and free-surface shape in the shot sleeve at the two plunger speeds](results/simulation/figure-06-shot-sleeve-velocity.png)

**Simulation Figure 6 · Shot-sleeve velocity.** The parameter varied was plunger speed, from 0.5 to 1.0 m/s. The lower speed produced a smoother front in the displayed case. The higher speed produced wave rollover, which can enclose air.

![Entrained-air volume-fraction maps in the 2 mm cavity at 0.5 and 1.0 m/s](results/simulation/figure-07-entrained-air-2mm.png)

**Simulation Figure 7 · Entrained air in the 2 mm cavity.** Wall thickness was fixed at 2 mm and plunger speed varied from 0.5 to 1.0 m/s. Much of the face shows a low predicted gas fraction, with higher local values near the sides.

![Entrained-air volume-fraction maps in the 5 mm cavity at 0.5 and 1.0 m/s](results/simulation/figure-08-entrained-air-5mm.png)

**Simulation Figure 8 · Entrained air in the 5 mm cavity.** Wall thickness was fixed at 5 mm and the same two speeds were compared. Higher local air fractions appear at the cavity edges and overflows. At 1.0 m/s more of the overflow is at the top of the displayed scale. This is a spatial comparison of the shown frames.

![Surface-defect tracer on the casting faces of the 2 and 5 mm cavities at 1.0 m/s](results/simulation/figure-09-surface-defect-face.png)

**Simulation Figure 9 · Surface-defect tracer on the casting face.** Plunger speed was fixed at 1.0 m/s and wall thickness varied from 2 to 5 mm. The 2 mm map shows a more distributed signal. In the 5 mm map the tracer is concentrated toward the edges.

![Surface-defect tracer on four YZ sections at both wall thicknesses and speeds](results/simulation/figure-10-surface-defect-section.png)

**Simulation Figure 10 · Surface-defect tracer in section.** Both wall thickness and speed were varied across all four cases. The sections show tracer within the casting, including areas with low tracer signal in the face views. The supplied Python processed the exported `scl2` field by converting YZ coordinates to millimetres, interpolating onto a common grid and applying a shared color scale. The displayed export indices differ, so physical time alignment is unverified. [Original Python extracted from Code.docx](scripts/flow3d_sdc_colab_original.py) · [Command-line version](scripts/plot_flow3d_sdc.py)

![Three stages of melt-velocity magnitude for each of the four cavity-filling cases](results/simulation/figure-11-velocity-filling.png)

**Simulation Figure 11 · Cavity-filling velocity.** The varied parameters were thickness and plunger speed. Each case shows three stages in display order. The 2 mm cases show a more direct advancing front. The 5 mm cases show backfilling at both speeds.

The FLOW-3D viewports were archived as images. The [gallery script](scripts/assemble_simulation_figures.py) rebuilds the figure layouts while retaining their scales. The current [solver assets](data/simulation/) contain the original images. Recomputing the fields and the Figure 10 interpolation requires the FLOW-3D cases and numerical exports. [Post-processing guide](docs/flow3d-postprocessing.md)

## Tensile testing

The physical experiment compared **226D, AlSi9Cu3(Fe)**, an Al–Si–Cu casting alloy, with **Castaduct-42, AlMg4Fe2**, an Al–Mg–Fe casting alloy. Both were tested at 2 and 5 mm wall thickness, and 5 mm plates were also tested after T6. A separate 5 mm 226D comparison varied first-stage plunger speed from 0.5 to 1.2 m/s.

The specimens were tested in uniaxial tension with an extensometer. Engineering stress is $\sigma_\mathrm e=F_\mathrm{load}/A_0$, and engineering strain is $\varepsilon_\mathrm e=\Delta L/L_0$, using the initial cross-section $A_0$ and gauge length $L_0$. Python plots the two recorded engineering channels in acquisition order. The peak stress in each example is its recorded ultimate tensile strength (UTS).

![Measured engineering stress–strain curves with a magnified view of the Castaduct-42 serrations](results/tensile-stress-strain.png)

**Tensile figure · Alloy response.** The example traces are associated with 2 mm as-cast 226D and 5 mm as-cast Castaduct-42, both at 0.5 m/s first-stage speed. The respective peak stresses are **300.52 MPa at 0.917% strain** and **274.41 MPa at 6.439% strain**. The different wall thicknesses also matter when comparing the curves. [Raw 226D trace](data/tensile/source/tensile-trace-01.txt) · [Raw Castaduct-42 trace](data/tensile/source/tensile-trace-03.txt) · [Python](scripts/plot_mechanical.py)

The main rising trend during plastic deformation reflects work hardening. The repeated short stress drops and recoveries in Castaduct-42 are consistent with the **Portevin–Le Chatelier effect**. Dissolved Mg can temporarily pin mobile dislocations. Stress builds until they break away, then drops as plastic strain advances locally. A longer decline after maximum load can also arise from necking, since engineering stress uses the original area. The two example exports end while load is still present. Elongation at break comes from the specimen workbook. [Castaduct-42 technical handbook](https://rheinfelden-alloys.eu/wp-content/uploads/2018/01/Handbook-Al-HPDC-Alloys-for-Structural-Casts_RHEINFELDEN-ALLOYS_2017_EN.pdf#page=31)

![Yield strength, ultimate tensile strength, and elongation for seven casting conditions](results/tensile-properties.png)

**Tensile summary · Process parameters.** The specimen records compare thickness, T6 heat treatment and first-stage plunger speed. For 5 mm 226D, T6 raised mean UTS from **299.00 to 370.83 MPa** and mean elongation at break from **0.94% to 2.98%**. Ageing precipitation and changes to eutectic silicon morphology can contribute to this response in Al–Si–Cu alloys. The 5 mm Castaduct-42 condition showed lower mean strength and elongation after T6. Castaduct-42 is designed for as-cast use, and identifying the mechanism behind its measured loss would require post-treatment characterization. [Al–Si–Cu heat-treatment study](https://www.mdpi.com/2075-4701/8/10/750)

In the 5 mm as-cast 226D pair, raising the first-stage speed from 0.5 to 1.2 m/s coincided with a drop in mean UTS from **299.00 to 266.83 MPa**. The simulated wave rollover illustrates how air could enter the melt. Pores can reduce the load-bearing section and concentrate stress, but testing that mechanism here would require matched casting conditions and measured pore fractions.

The workbook contains 42 specimen entries. One Castaduct-42 row gives UTS below yield strength. The original entry remains in the source workbook and CSV. Screening that UTS value raises the 5 mm baseline mean from **218.77 to 256.90 MPa**. Specimen means and example-curve peaks come from separate records. [Specimen workbook](data/tensile/source/tensile-specimen-metrics.xlsx) · [Specimen CSV](data/tensile/specimens.csv) · [Condition summary](results/tensile-condition-summary.csv) · [Tensile analysis](docs/mechanical-analysis.md)

## Microstructural characterization

![Original HPDC Figure 9, showing 226D on the left and Castaduct-42 on the right](results/microstructure/two-mm-alloy-comparison.png)

**HPDC Figure 9 · Two alloys under the same casting condition.** The left panel is **226D**, Sample 1. It shows primary α-Al dendrites, an interdendritic Al–Si eutectic and candidate intermetallic particles. The right panel is **Castaduct-42**, Sample 6. It shows an α-Al matrix and interdendritic features consistent with an Al–Fe eutectic and Fe-rich intermetallics. Both samples were 2 mm, as-cast and vacuum assisted, with a first-stage speed of 0.5 m/s. The image is the original PDF figure and retains its markings. Phase labels are based on optical morphology and alloy references. [Microscopy and materials](docs/hpdc-experiment.md)

## Data and reproduction

Run from the repository root with Python 3.10 or newer.

~~~bash
python -m pip install -r requirements.txt
python run_analysis.py
~~~

The command rebuilds the tensile plots and tables and the seven simulation figure layouts. The original optical image is supplied as a reference. The trace-normalization commands and measurement limitations are documented with the tensile analysis. [Raw tensile files](data/tensile/source/) · [Data index](data/README.md) · [Python scripts](scripts/) · [All figures and tables](results/) · [Combined discussion](docs/process-property-discussion.md)

Anmol Chahal contributed to optical microstructure interpretation and technical reporting. The measurement records and original simulation outputs are shared project material.
