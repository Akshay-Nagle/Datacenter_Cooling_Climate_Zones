# Energy-Water Trade-Offs and Waste-Heat-Assisted Atmospheric Water Harvesting in Climate-Adaptive Data Center Cooling Across U.S. Climate Zones

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.21938851.svg)](https://doi.org/10.5281/zenodo.21938851)

Akshay Nagle, Jinyue Jiang\*, Paul Westerhoff  
School of Sustainable Engineering and the Built Environment, Arizona State University, Tempe, Arizona 85287, USA  
\*Corresponding author: jjian128@asu.edu

This repository contains the EnergyPlus building energy models, the atmospheric water harvesting (AWH) simulation script, and the underlying output data for the manuscript submitted to *Energy and Climate Change* (Elsevier).

## About this study

Data centers are expanding fastest in regions where electricity and water are already scarce, yet a facility's cooling system locks in its electricity and water demand for decades. This study simulates one identical, non-optimized 10 MW reference data center across nine U.S. cities spanning ASHRAE climate zones 1 to 6, using EnergyPlus 25.1.0 and Typical Meteorological Year (TMYx) weather files (27 simulations: 9 cities x 3 systems):

| City | ASHRAE climate zone | TMYx station (WMO) |
|---|---|---|
| Miami, FL | 1A | 722020 |
| Houston, TX | 2A | 722430 |
| Phoenix, AZ | 1B | 722780 |
| Atlanta, GA | 3A | 722190 |
| San Diego, CA | 3B | 722900 |
| Dulles, VA | 4A | 724030 |
| Chicago, IL | 5A | 725300 |
| Denver, CO | 5B | 725650 |
| Minneapolis, MN | 6A | 726580 |

**Cooling architectures compared:**
- **ACC** — Air-Cooled Chiller: rejects heat directly to outdoor air; no on-site water use; efficiency governed by dry-bulb temperature.
- **WCC** — Water-Cooled Chiller: rejects heat through a cooling tower governed by wet-bulb temperature; more energy efficient than ACC, but consumes freshwater continuously.
- **Hybrid** — Staged evaporative cooling combining an air-side economizer, indirect evaporative cooling (IEC), direct evaporative cooling (DEC), and a water-cooled chiller controlled hour-by-hour via an EnergyPlus EMS program.

**Key findings:**
- The Hybrid system uses the least electricity and on-site water in every city, saving **1.9–5.7%** of annual facility electricity and **9.7–45%** of on-site water relative to WCC (largest electricity savings in Miami and Phoenix; largest water savings in San Diego and Denver).
- Waste-heat-assisted AWH is evaluated across all three cooling systems at 60 °C and 80 °C regeneration. Regenerated at 60 °C, AWH displaces **10–57%** of the Hybrid facility's on-site water demand at an added heat-pump electricity cost of **1.2–11%** of facility electricity use.
- Coupling Hybrid cooling with 60 °C AWH saves **24–70%** of on-site water relative to WCC, while total facility electricity changes by **-2.7% to +9.0%**.

**Metrics used throughout:**
- **PUE** (Power Usage Effectiveness) = Total facility electricity / IT-equipment electricity
- **WUE** (Water Usage Effectiveness) = On-site cooling makeup water (L) / IT-equipment electricity (kWh)

## Repository structure

```
.
├── README.md
├── LICENSE
├── LICENSE-DATA.txt
├── CITATION.cff
├── EnergyPlus City Models/
│   ├── All CSV Results/
│   ├── Atlanta GA 3A/
│   │   ├── ACC/                             # Air-Cooled Chiller: IDF + EnergyPlus outputs
│   │   ├── Water-Cooled Chillers/           # Water-Cooled Chiller: IDF + EnergyPlus outputs
│   │   └── Hybrid(IEC+DEC+Chilled water)/   # Hybrid system: IDF + EnergyPlus outputs
│   ├── Chicago IL 5A/                       (same internal layout)
│   ├── Denver CO 5B/                        (same internal layout)
│   ├── Dulles VA 4A/                        (same internal layout)
│   ├── Houston TX 2A/                       (same internal layout)
│   ├── Miami FL 1A/                         (same internal layout)
│   ├── Minneapolis MN 6A/                   (same internal layout)
│   ├── Phoenix AZ 1B/                       (same internal layout)
│   └── San Diego CA 3B/                     (same internal layout)
├── Weather Files/                           # TMYx weather files for all 9 cities (Climate.OneBuilding.Org)
├── AWH Simulation/
│   ├── AWH_Simulation_All_Systems.py        # Full AWH model for ACC, WCC, and Hybrid (60 °C and 80 °C)
│   └── AWH_Results/                         # Per-city, per-system AWH output CSVs and figures
├── Manuscript + SI/                         # Manuscript and Supplementary Information files
└── Research papers/                         # Reference library (excluded from repository licenses)
```

## Software and versions

- EnergyPlus 25.1.0
- Python 3.x with `pandas`, `numpy`, `matplotlib`

## Running the AWH simulation script

From the repository root, run:

```bash
python "AWH Simulation/AWH_Simulation_All_Systems.py"
```

This runs the AWH model across all nine cities, all three cooling systems (ACC, WCC, Hybrid), and both regeneration-temperature scenarios (60 °C and 80 °C), writing outputs to `AWH Simulation/AWH_Results/`.

## How the files map to the paper

- Reference facility and cooling-system parameters (Supplementary Tables S1–S2): `EnergyPlus City Models/{City}/{ACC, Water-Cooled Chillers, Hybrid(IEC+DEC+Chilled water)}/`
- AWH model (Main Text Section 2.3 / Equation 3; Supplementary Text S1 / Equations S1–S6; Tables S3–S4): `AWH Simulation/AWH_Simulation_All_Systems.py`
- AWH outputs and figures (Main Text Figures 4–5; Supplementary Figure S1): `AWH Simulation/AWH_Results/`
- Weather file identifiers and WMO stations (Supplementary Section S1.5): `Weather Files/`

## Data availability and citation

This repository is archived on Zenodo at [10.5281/zenodo.21938851](https://doi.org/10.5281/zenodo.21938851). Please cite both the associated article and the Zenodo archive when reusing code or data (see `CITATION.cff`).

## License

- **Source code** (`AWH Simulation/AWH_Simulation_All_Systems.py`): Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0; see `LICENSE`). Commercial use requires prior written permission from the authors.
- **Author-owned model and output files** (`EnergyPlus City Models/`, `AWH Simulation/AWH_Results/`): Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0; see `LICENSE-DATA.txt`). Commercial use requires prior written permission from the authors.
- **Weather files** (`Weather Files/`): TMYx weather files obtained from [Climate.OneBuilding.Org](https://climate.onebuilding.org/) (Lawrie and Crawley, 2026); excluded from the repository's CC BY-NC 4.0 grants.
- **Manuscript and third-party references** (`Manuscript + SI/`, `Research papers/`): excluded from the repository's CC BY-NC 4.0 grants; third-party publications remain subject to their respective publishers' terms.

## Contact

For questions about the models, data, or commercial licensing inquiries, please open a GitHub issue or contact the corresponding author (`jjian128@asu.edu`).
