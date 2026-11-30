# Casting simulation

Four FLOW-3D cases compare how cavity wall thickness and plunger speed affect filling of a high-pressure die casting. At 0.5 m/s the shot-sleeve melt front was smoother, while at 1.0 m/s the wave rolled forward. Inside the die, the 5 mm cavity showed stronger edge air indications and a different filling pattern than the 2 mm cavity. The section images show why a low tracer signal on the casting face gives an incomplete picture of the interior.

## Model setup

The plunger advances molten metal through the shot sleeve, runner and ingates. The advancing liquid can fold over or close around gas as it fills the cavity. Overflows receive metal and air ahead of the front. Heat flows from the melt into the die and changes how long the advancing metal stays fluid.

| Input | Archived setup |
| --- | --- |
| Cases | 2 and 5 mm cavity walls, each at 0.5 and 1.0 m/s prescribed plunger speed |
| Modeled alloy | 226D, AlSi9Cu3(Fe), with separate liquid and solid material properties |
| Liquid | Density 2,445 kg/m³, dynamic viscosity 0.0013 Pa·s, heat capacity 1,056 J/(kg·K), conductivity 65 W/(m·K) |
| Solid | Density 2,585 kg/m³, heat capacity 1,034 J/(kg·K), conductivity 139 W/(m·K) |
| Solidification | Liquidus 593 °C, solidus 521 °C, latent heat of fusion 403 kJ/kg, coherent solid fraction 0.15 |
| Grid and geometry | Imported STL with selected fillets and simplified overflow geometry. Reported spacing was 4 mm at the inlet, 2 mm at the sprue, runners and outflow channels, and 1 mm at the ingates and cavity. |
| Boundaries | Prescribed plunger velocity, Z-directed gravity, no-slip die surfaces, melt-to-die heat transfer and outlet/overflow outflow boundaries |
| Tracer input | Reported free-surface defect generation rate of 10 kg/(m²·s), a prescribed model input |

The archived run description and material settings substantiate heat transfer, entrained-air modeling, free-surface defect tracing and solidification. The configuration reference also shows a single-fluid, free-surface setup and illustrates RNG turbulence, explicit thermal stepping, air-entrainment coefficient 0.35 and a surface-tension dialog with a zero coefficient. The original case files are needed to verify the turbulence closure, numerical options and surface-tension coefficients for each run. The alloy designation is independently documented by the supplier. [226D alloy datasheet](https://www.zismann.de/images/zismann/Eigenschaften226D.pdf)

![FLOW-3D viewport with imported casting geometry, nested mesh blocks and gravity vector](../results/simulation/figure-04-mesh-geometry.png)

*Fig. 4. Casting geometry and mesh blocks from the archived setup. Mesh spacing by region is listed above. [Source viewport](../data/simulation/figure-04-mesh-geometry.png)*

## Governing physics and numerical methods

### Fluid motion and the free surface

For an incompressible, Newtonian melt with constant density $\rho$ and dynamic viscosity $\mu$, the baseline continuity and momentum equations are

$$
\nabla\cdot\mathbf u=0,\qquad
\rho\left(\frac{\partial\mathbf u}{\partial t}+\mathbf u\cdot\nabla\mathbf u\right)
=-\nabla p+\mu\nabla^2\mathbf u+\rho\mathbf g .
$$

Here $\mathbf u$ is melt velocity, $p$ is pressure and $\mathbf g$ is gravity. The local Reynolds number $\mathrm{Re}=\rho U L/\mu$ compares inertia with viscosity and depends on the characteristic speed and length chosen for the sleeve, gate or cavity. A turbulence closure, when active, supplies stresses from unresolved flow fluctuations. The images use velocity magnitude $|\mathbf u|$. Turbulence intensity would require velocity fluctuations or a modeled turbulence field. [Shot-sleeve flow and heat-transfer study](https://www.flow3d.com/wp-content/uploads/2014/08/Simulation-of-Flow-Pattern-and-Temperature-Profile-in-the-Shot-Sleeve-of-a-High-Pressure-Die-Casting-Process.pdf)

FLOW-3D places the solid geometry and moving melt interface on a structured Cartesian grid. FAVOR (Fractional Area/Volume Obstacle Representation) assigns the volume fraction open to fluid in each cell and the open fraction of each face. For a fixed, fully wetted cell without a mass source, the discrete incompressibility constraint becomes a sum of open-face volume fluxes,

$$
\sum_f A_f^{\mathrm{open}}\,\mathbf u_f\cdot\mathbf n_f=0.
$$

Volume of fluid (VOF) separately tracks metal occupancy within the available volume. A fraction $F=0$ marks an empty open cell, $F=1$ a full open cell and $0<F<1$ a free-surface cell. Advective face fluxes move the interface by transporting this fraction. Where capillarity is modeled, surface tension $\sigma$ sets the pressure jump $p_\ell-p_g=\sigma\kappa$ for the chosen curvature sign convention, and the contact angle specifies wall wetting. [Original VOF paper](https://www.sciencedirect.com/science/article/pii/0021999181901455), [FLOW-3D formulation with FAVOR and VOF](https://www.flow3d.com/wp-content/uploads/2014/04/Assessment-of-inlet-efficiency-through-a-3D-simulation-numerical-and-experimental-comparison.pdf)

The grid uses finite-difference approximations alongside face-flux balances. For uniform spacing $\Delta x$, a centered interior derivative is $(\phi_{i+1}-\phi_{i-1})/(2\Delta x)$. Pressure correction can enforce the discrete mass balance. A constant-density projection illustrates the idea. Compute a provisional velocity $\mathbf u^*$, correct it by $\mathbf u^{n+1}=\mathbf u^*-(\Delta t/\rho)\nabla p$, and take the divergence to obtain $\nabla^2p=(\rho/\Delta t)\nabla\cdot\mathbf u^*$. A cut-cell free-surface implementation also accounts for face fractions and boundary conditions. The projection is a general derivation. The exact pressure-solver settings remain unavailable for these cases. [Chorin’s finite-difference formulation](https://doi.org/10.1090/S0025-5718-1968-0242392-2)

### Heat transfer, solidification and defect fields

The enthalpy balance for the moving melt can be written as

$$
\rho\left(\frac{\partial H}{\partial t}+\mathbf u\cdot\nabla H\right)
=\nabla\cdot(k\nabla T)+q,\qquad
H(T)=\int_{T_{\mathrm{ref}}}^{T}c_p(\theta)\,d\theta+L_f f_\ell(T).
$$

$k$ is thermal conductivity, $c_p$ is specific heat, $q$ is a volumetric heat source, $L_f$ is latent heat of fusion and $f_\ell$ is the liquid fraction. Cooling through the liquidus–solidus interval releases latent heat as $f_\ell$ decreases. A wide 2 mm section has more die contact area per unit melt volume than a 5 mm section, so the thinner wall can cool more rapidly under comparable interfacial conditions. The archive identifies melt temperature, solid fraction and melt travel distance as selected outputs. Temperature and travel-distance fields or curves are unavailable in the supplied results.

- **Entrained air** is the model’s local gas volume fraction associated with air drawn into the liquid at its free surface. Plunger-induced wave rollover in the sleeve and flow-front interaction in the die are potential sources, and the displayed field can show where modeled air accumulates. [Flow Science air-entrainment model](https://flow3d.co.kr/wp-content/uploads/FSR_01-12_Air-Entrainment-Report.pdf)
- **Surface-defect concentration** tracks a transported scalar generated at the melt’s free surface, where oxide contamination can form. Motion of the melt can carry the modeled tracer below the visible face. Its values are separate from the entrained-air fraction. [Barkhudarov and Hirt, *Tracking Defects*](https://www.flow3d.com/wp-content/uploads/2014/08/Tracking-Defects.pdf), [paper mirror](https://www.flow3d.co.kr/wp-content/uploads/Lost-Form.pdf)

An illustrative conservative scalar balance for concentration $c$ per unit melt volume in a cell with no solid obstacle is

$$
\frac{\partial(Fc)}{\partial t}+
\nabla\cdot\left(F\mathbf u c-FD\nabla c\right)=a_\Gamma j_\Gamma .
$$

Here $F$ is the VOF melt occupancy, $D$ is an effective diffusivity, $a_\Gamma$ is free-surface area per unit computational volume and $j_\Gamma$ is a source flux per unit free-surface area. For entrained air, the source can depend on the local free-surface disturbance and turbulent kinetic energy. For oxide tracing, a prescribed surface production rate is one model. This generic balance shows how a surface source becomes a transported field in the melt. The commercial case files would be needed to establish the exact source, drift and diffusion options.

### How finite volume and finite element methods compare

A finite-volume discretization starts from a conservation equation. Integrate $\partial_t\phi+\nabla\cdot\mathbf J=s$ over a control volume of size $V$, apply the divergence theorem and approximate every face flux to obtain

$$
V\frac{\phi^{n+1}-\phi^n}{\Delta t}
+\sum_f A_f\,\mathbf J_f\cdot\mathbf n_f
=Vs.
$$

The same interior flux enters one cell and leaves its neighbor. This yields a directly conservative cell balance and explains the role of face fluxes in a finite-volume or cut-cell formulation.

A finite-element discretization starts from a weak form. For steady heat conduction with prescribed temperatures on part of the boundary and insulation elsewhere, multiply $-\nabla\cdot(k\nabla T)=q$ by a test function $N_i$, integrate by parts and substitute $T_h=\sum_jN_jT_j$. This gives

$$
\sum_j T_j\int_\Omega k\,\nabla N_i\cdot\nabla N_j\,d\Omega
=\int_\Omega N_iq\,d\Omega.
$$

Assembly over elements couples the nodal temperatures $T_j$ through the basis functions $N_j$. These derivations illustrate the available discretization concepts. The archived results below come from the structured-grid FLOW-3D cases.

## Results and figure gallery

The images retain the archived figure numbers. Figs. 6–9 and 11 show FLOW-3D viewports. Fig. 10 shows sections previously plotted from the exported scalar field. The [gallery script](../scripts/assemble_simulation_figures.py) lays out the archived images with case labels and their original color scales. [Image provenance](../data/simulation/README.md)

### Fig. 6 · Velocity and wave shape in the shot sleeve

![Two shot-sleeve velocity views, showing wave rollover at 1.0 m/s and a smoother melt wave at 0.5 m/s](../results/simulation/figure-06-shot-sleeve-velocity.png)

The 0.5 m/s view shows a smoother advancing melt surface. The 1.0 m/s view shows the wave crest rolling over and creating a path for air to become trapped. The color scale shows local liquid speed. The visible wave shape is the evidence for rollover.

### Fig. 7 · Entrained air in the 2 mm cavity

![Two FLOW-3D air fraction maps for the 2 mm cavity at 0.5 and 1.0 m/s](../results/simulation/figure-07-entrained-air-2mm.png)

Both 2 mm cases show low displayed values over much of the cavity face. Localized areas of higher air fraction appear along the side and lower-side regions. Their distribution changes between speeds. The maps provide spatial evidence, with total entrained air and physical end-of-fill alignment unavailable.

### Fig. 8 · Entrained air in the 5 mm cavity

![Two FLOW-3D air fraction maps for the 5 mm cavity at 0.5 and 1.0 m/s](../results/simulation/figure-08-entrained-air-5mm.png)

Both 5 mm cases show a stronger indication near the edges than the 2 mm cases. At 1.0 m/s the overflow reaches the top of the displayed scale across a wider section of its path. The sharp transitions around the low-color central region were flagged in the archive as a possible numerical artifact.

### Fig. 9 · Surface-defect tracer on the cavity face

![Surface-defect face maps at 1.0 m/s for the 2 and 5 mm walls](../results/simulation/figure-09-surface-defect-face.png)

At 1.0 m/s the 2 mm viewport displays moderate tracer signal across the face. The 5 mm viewport shows stronger edge localization and a low-signal central area. The tracer legend is separate from the entrained-air legend, and the figure supports a qualitative comparison of spatial patterns.

### Fig. 10 · Surface-defect tracer through the section

![Four YZ section contour maps, one per speed and thickness](../results/simulation/figure-10-surface-defect-section.png)

The plotted YZ sections show tracer inside the casting, including regions whose face maps show low signal. At each thickness the 0.5 m/s panel displays higher local tracer concentrations than its 1.0 m/s counterpart. The 2 mm, 0.5 m/s plot uses export index 36, while the other plots use index 9. The original black mask combines nonpositive and missing values. Both details limit time-based and quantitative comparisons. [Post-processing and input requirements](flow3d-postprocessing.md)

### Fig. 11 · Velocity magnitude through the fill sequence

![Twelve FLOW-3D velocity snapshots arranged as three filling stages for each of the four cases](../results/simulation/figure-11-velocity-filling.png)

The 2 mm images show a more direct advancing front. At both speeds the 5 mm views show metal along the edges and backward progression into the cavity. This suggests wall thickness strongly influenced the modeled filling path. Stage numbers denote visual order within a case. Physical times are unavailable, so the gallery does not establish an equal-time fill-rate comparison.

## Reproduction scope

Rebuild the figure gallery from the supplied image assets with the project's Python environment.

```bash
python scripts/assemble_simulation_figures.py
```

Rebuilding the numerical fields requires the STL geometry, FLOW-3D case definitions, mesh details, exports and physical times. The 1 mm cavity grid gives approximately two cells across a grid-aligned 2 mm section, so mesh sensitivity matters when interpreting narrow features. Matching predicted defect locations to physical pores or phases would additionally require specimens or defect maps taken under matched casting conditions.
