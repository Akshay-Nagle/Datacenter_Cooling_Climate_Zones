#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# ============================================================================
# Waste-heat-driven AWH simulation -- Hybrid, WCC, and ACC couplings.
#
# CITATION PACKAGE (every external value used below, with its source)
# -------------------------------------------------------------------
# DEVICE SIDE (identical for all three couplings -- locked; not changed in this revision)
#   - Rieth, A.J., Wright, A.M., Skorupskii, G., Mancuso, J.L., Hendon, C.H.,
#     Dinca, M., 2019. Record-setting sorbents for reversible water uptake by
#     systematic anion exchanges in metal-organic frameworks. J. Am. Chem. Soc.
#     141, 13858-13866. doi:10.1021/jacs.9b06246
#     -> isotherm, heat of adsorption (57 kJ/mol), cyclic stability
#   - Shao, Z., Wang, Z.-S., Lv, H., et al., 2023. Modular all-day continuous
#     thermal-driven atmospheric water harvester with rotating adsorption
#     strategy. Appl. Phys. Rev. 10, 041409. doi:10.1063/5.0164055
#     -> device architecture, bed count, 120-min cycle at 80 C, fan-free
#        operation; SI: 90.6% desorption of adsorbed water after a 2 h desorption
#        time (measured at 80 C; applied to both scenarios -- flagged)
#   - Bagi, S., Wright, A.M., Oppenheim, J., Dinca, M., Roman-Leshkov, Y., 2021.
#     Accelerated synthesis of a Ni2Cl2(BTDD) metal-organic framework in a
#     continuous flow reactor for atmospheric water capture. ACS Sustainable
#     Chem. Eng. 9, 3996-4003. doi:10.1021/acssuschemeng.0c07055
#     -> scale-up synthesis pathway
#
# HYBRID / WCC CAPTURE SIDE (condenser-water loop, liquid-to-liquid heat exchanger)
#   - Source temperature = simulated condenser tower inlet node temperature
#     (EnergyPlus output); typical data-center condenser-coolant waste heat is
#     40-50 C in the review literature, so the 25-31 C loop modeled here is a
#     low-grade source:
#     Yuan, X., Liu, J., Sun, S., Lin, X., Fan, X., Zhao, W., Kosonen, R., 2025.
#     Data center waste heat for district heating networks: A review. Renew.
#     Sustain. Energy Rev. 219, 115863. doi:10.1016/j.rser.2025.115863
#     (waste-heat temperature levels: return warm water 15-60 C, return hot air
#     25-47 C, condenser coolant 40-50 C; air-cooled systems 15-50 C)
#   - RECOVERY_FRACTION = 0.85 (heat-exchanger capture): engineering assumption,
#     NO AWH-specific measurement exists -- flagged as an assumption in the paper.
#
# ACC CAPTURE SIDE -- refrigerant-side desuperheater (series with the air-cooled condenser)
#   - Capture fraction (ACC_SUPERHEAT_FRACTION = 0.15, range 0.10-0.25):
#     Lee, A.H.W., Jones, J.W., 1996. Thermal performance of a residential
#     desuperheater/water heater system. Energy Convers. Mgmt. 37(4), 389-397.
#     doi:10.1016/0196-8904(95)00195-6
#     -> "Desuperheaters are typically installed to capture 10-25% of the heat
#        normally rejected through the condenser"; desuperheater rate FALLS with
#        entering water temperature and RISES with outdoor temperature.
#        (Residential unit, laboratory test -- extrapolation to data-center
#        chillers is an assumption; stated as a limitation.)
#     Supporting manufacturer data (grey literature, SI only):
#       Kaltra, 2021. Heat recovery for air-cooled chillers (press release, 5 Nov
#       2021): desuperheater duty up to 30% of cooling capacity, hot-water supply
#       30-60 C. https://refindustry.com/news/kaltra-has-added-heat-recovery-to-
#       the-latest-generation-of-its-air-cooled-chillers/
#       Daikin Applied Europe. Heat recovery in chillers: overview and regulatory
#       framework (web article): partial recovery (desuperheater) up to ~20% of
#       total heat rejection, depending on ambient temperature, evaporator
#       conditions and desuperheater water temperature.
#       https://blog.daikinapplied.eu/news-center/heat-recovery-chillers-regulatory-framework
#   - Delivered-water (source) temperature (ACC_SOURCE_TEMP_FIXED_C = 43 C):
#     Electric Power Research Institute (EPRI), 2020. Commercial and Industrial
#     Heat Recovery Chillers. Product 3002018333, Palo Alto, CA.
#     -> hot water from heat-recovery chillers is typically ~105-110 F (41-43 C);
#        recovering heat raises condensing temperature and cooling energy.
#        EPRI describes a second-condenser heat-recovery chiller, i.e. an ANALOG
#        for a desuperheater; 43 C is therefore a conservative choice.
#     (Replaces the earlier, unsupported "outdoor drybulb + 25 K, capped at 60 C"
#      rule. Sensitivity in the SI: fixed 41/50 C, and 60 C manufacturer limit.
#      Water output changes by <8% across these cases; heat-pump electricity by
#      up to ~2x.)
#   - "No chiller energy penalty" for a series desuperheater is an ASSUMPTION
#     supported only by manufacturer descriptions (the Daikin Applied article
#     above: desuperheater installed in series with the air section); EPRI
#     documents a penalty for second-condenser heat-recovery chillers. Flagged.
#
# HEAT PUMP (compressor electricity only; balance-of-plant = 0 per Shao et al.)
#   - COP_EFFICIENCY_FACTOR = 0.45 of the Carnot COP (T_sink/(T_sink - T_source)):
#     Zuhlsdorf, B., Poulsen, J.L., Dusek, S., Wilk, V., Kraemer, J., Rieberer,
#     R., Verdnik, M., Demeester, T., Vieren, E., Magni, C., et al., 2023.
#     High-Temperature Heat Pumps. Task 1 - Technologies. Task Report. IEA Heat
#     Pump Centre (IEA HPT TCP Annex 58).
#     -> Lorenz efficiency of closed-cycle compression heat pumps in the case
#        studies: 0.35-0.59 (sink temperatures 115-240 C); 0.45 lies inside this
#        range. Lorenz efficiency approaches Carnot efficiency for no temperature
#        glide. Cases are above 100 C, so this is an analog for 60-80 C sinks.
#   - Heat pumps supplying up to ~100 C are established technology; mean lifts
#     reached by high-temperature heat pumps range from 26 K to 145 K:
#     IEA HPT TCP, 2024. Annex 58 High-Temperature Heat Pumps, final report
#     (Danish Technological Institute); Task 1 report above.
#   - General high-temperature heat pump cycles and refrigerants:
#     Wu, J., Yang, L., Zhang, C., 2025. High-temperature heat pumps: key
#     technologies and industrial applications toward carbon-neutral process
#     heating. Carbon Neutral Syst. 1, 21. doi:10.1007/s44438-025-00021-z
#
# WEATHER AND CLIMATE ZONES
#   - TMYx typical meteorological year files (Climate.OneBuilding.Org):
#     Lawrie, L.K., Crawley, D.B., 2026. Development of Global Typical
#     Meteorological Years (TMYx). https://climate.onebuilding.org
#   - ASHRAE climate zone labels (CITY_CONFIGS): ASHRAE Standard 169-2020,
#     Addendum a (approved 29 Oct 2021), Table A-3 (U.S. stations and climate
#     zones). The 2013 edition (reproduced in ANSI/ASHRAE/IES Standard 90.1-2022,
#     Annex 1) labels Phoenix 2B; later edition: Phoenix 1B, San Diego 3B.
#
# ELECTRICAL ACCOUNTING NOTE
#   - Only heat-pump compressor electricity is counted, balance-of-plant = 0
#     (Shao et al.: fan-free, natural convection). Shao et al.'s resistive-heater
#     energy figure (11,240 Wh/L, as previously quoted) is deliberately NOT
#     reused. TO VERIFY against Shao et al. main text before citing the number.
#
# TECHNICAL-POTENTIAL FRAMING (see manuscript Limitations)
#   - All recovered heat is credited as desorption heat (3,164 kJ/L = 0.88 kWh/L).
#     The lowest specific energy consumption reported for sorption water
#     generators is ca. 2.0 kWh(heat)/kg (Tu, Y., Wang, R., Zhang, Y., Wang, J.,
#     2018. Progress and expectation of atmospheric water harvesting. Joule
#     2(8), 1452-1475, doi:10.1016/j.joule.2018.07.015); more than ~3 kWh/kg for
#     the best single-stage experimental systems (Shuvo, I.I., Flores-Hernandez,
#     D.R., Boriskina, S.V., et al., 2026. Breaking the thermal limit of
#     atmospheric water harvesting technologies. Nat. Rev. Clean Technol.,
#     doi:10.1038/s44359-026-00154-5). The yields here are therefore a
#     technical-potential baseline, not a deployment forecast.
# ============================================================================

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# (A) Sorbent physics -- Ni2Cl2(BTDD), Rieth et al. (2019)
WATER_MOLAR_MASS_KG_PER_MOL = 0.018015
HEAT_OF_ADSORPTION_KJ_PER_MOL = 57.0                 # Rieth et al. (2019), stated directly
THERMAL_KJ_PER_L = HEAT_OF_ADSORPTION_KJ_PER_MOL / WATER_MOLAR_MASS_KG_PER_MOL  # ~3164 kJ/L

ISOTHERM_MAX_CAPACITY_KG_PER_KG = 1.07                # Rieth et al. (2019), Table 3, at 35% RH
ISOTHERM_STEP_RH = 0.32                               # Rieth et al. (2019), Figure 3A inflection
ISOTHERM_FLOOR_RH = 0.25                              # qualitative floor; 25-32% ramp is a LINEAR
                                                      # INTERPOLATION, not a citation -- flagged in
                                                      # Limitations for Phoenix and Denver.
DESORPTION_COMPLETENESS = 0.906                       # Shao et al. (2023), measured at 80C; applied
                                                      # to both scenarios -- flagged.

# (B) Device -- Shao et al. (2023)
BEDS_PER_UNIT = 3                                     # (x/y)+1 formula: (240/120)+1 = 3
SORBENT_MASS_PER_PLATE_KG = 0.01582                   # 15.82 g, directly stated
SORBENT_MASS_PER_UNIT_KG = BEDS_PER_UNIT * SORBENT_MASS_PER_PLATE_KG
BALANCE_OF_PLANT_ELEC_KWH = 0.0                       # Shao et al.: fan-free, natural convection.

# (C) Regeneration scenarios
SCENARIOS = {
    "60C": {"T_target_C": 60.0, "cycle_min": 180.0,   # interpolated from Rieth 70C/3h -- flagged
            "report_as": "main_paper"},
    "80C": {"T_target_C": 80.0, "cycle_min": 120.0,   # Shao et al. (2023), directly measured
            "report_as": "supplementary_information"},
}

# (D) Shared capture/heat-pump parameters
RECOVERY_FRACTION = 0.85      # HX capture efficiency; engineering assumption, no AWH-specific measurement (flagged; see header)
COP_EFFICIENCY_FACTOR = 0.45  # fraction of Carnot COP; Zuhlsdorf et al. (2023), IEA HPT Annex 58 Task 1: Lorenz efficiency 0.35-0.59 for closed-cycle HTHPs

# (D2) ACC desuperheater coupling parameters (full citations in file header; justify in SI S3)
ACC_SUPERHEAT_FRACTION = 0.15     # base; Lee and Jones (1996): desuperheaters typically capture 10-25% of condenser heat
ACC_SUPERHEAT_FRACTION_RANGE = (0.10, 0.25)   # sensitivity bounds = typical range in Lee and Jones (1996); water scales linearly with the fraction
ACC_SOURCE_TEMP_FIXED_C = 43.0    # delivered-water temperature; EPRI (2020) heat-recovery chiller hot water ~105-110 F (41-43 C); conservative analog; SI sensitivity 41/50/60 C
ACC_CHILLER_ON_MIN_KWH = 0.1      # chiller-on test: mean compressor power > 100 W (modeling convention)

AUTOSIZE_UNITS = True

# (E) System definitions -- EDIT path templates to your folder structure
SYSTEM_CONFIGS = {
    "Hybrid": {
        "mode": "condenser_water",
        "input_template": r"D:\Data Center Research\Multiple Cities - Fan ashrae\{label}\Hybrid(IEC+DEC+Chilled water)\{city}_Original Hybrid.csv",
    },
    "WCC": {
        "mode": "condenser_water",
        "input_template": r"D:\Data Center Research\Multiple Cities - Fan ashrae\{label}\Water-Cooled Chillers\{city}_WCC.csv",
    },
    "ACC": {
        "mode": "desuperheater",
        "input_template": r"D:\Data Center Research\Multiple Cities - Fan ashrae\{label}\ACC\{city}_ACC.csv",
    },
}

# Zone labels: ASHRAE Standard 169-2020 Addendum a, Table A-3. Elevations are rounded values; the TMYx EPW headers differ by <10 m (effect on results <0.1%).
CITY_CONFIGS = {
    "ATL": {"elevation_m": 313.0, "label": "Atlanta GA 3A"},
    "MI":  {"elevation_m": 11.0,   "label": "Miami FL 1A"},
    "MSP": {"elevation_m": 256.0, "label": "Minneapolis MN 6A"},
    "SD":  {"elevation_m": 4.6,   "label": "San Diego CA 3B"},
    "CHI": {"elevation_m": 201.0, "label": "Chicago IL 5A"},
    "DEN": {"elevation_m": 1655.0,"label": "Denver CO 5B"},
    "PHX": {"elevation_m": 337.0, "label": "Phoenix AZ 1B"},
    "HOU": {"elevation_m": 33.0, "label": "Houston TX 2A"},
    "DUL": {"elevation_m": 95.0, "label": "Dulles VA 4A"},
}

OUTPUT_BASE_DIR = r"D:\Data Center Research\Multiple Cities - Fan ashrae\AWH_Results"
EPW_YEAR = 2024

COL_TIME  = "Date/Time"
COL_TDB   = "Environment:Site Outdoor Air Drybulb Temperature [C](Hourly)"
COL_TWB   = "Environment:Site Outdoor Air Wetbulb Temperature [C](Hourly)"
COL_REJ_J = "HeatRejection:EnergyTransfer [J](Hourly)"
COL_COND_FLOW = "CONDENSER TOWER INLET NODE:System Node Mass Flow Rate [kg/s](Hourly)"
COL_COND_TIN  = "CONDENSER TOWER INLET NODE:System Node Temperature [C](Hourly)"


def station_pressure_kpa(elevation_m, p0_kpa=101.325):
    return p0_kpa * (1.0 - 2.25577e-5 * elevation_m) ** 5.25588


def parse_energyplus_datetime(series, year=2024):
    s = series.astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    parts = s.str.split(" ", n=1, expand=True)
    md = parts[0].str.split("/", expand=True)
    tm = parts[1].str.split(":", expand=True)
    mm = md[0].astype(int); dd = md[1].astype(int)
    HH = tm[0].astype(int); MI = tm[1].astype(int); SS = tm[2].astype(int)
    is_24 = HH == 24
    HH = np.where(is_24, 0, HH)
    dt = pd.to_datetime({"year": year, "month": mm, "day": dd,
                         "hour": HH, "minute": MI, "second": SS}, errors="coerce")
    dt = dt + pd.to_timedelta(is_24.astype(int), unit="D")
    return dt


def p_ws_tetens_kpa_vec(T_C):
    return 0.61078 * np.exp((17.27 * T_C) / (T_C + 237.3))


def rh_from_tdb_twb_vec(Tdb_C, Twb_C, p_kpa):
    gamma = 0.00066 * (1.0 + 0.00115 * Twb_C)
    pws_wb = p_ws_tetens_kpa_vec(Twb_C)
    diff = np.maximum(0.0, Tdb_C - Twb_C)
    pv = pws_wb - gamma * p_kpa * diff
    pws_db = p_ws_tetens_kpa_vec(Tdb_C)
    pv = np.clip(pv, 0.0, pws_db)
    RH = pv / np.maximum(1e-9, pws_db)
    return np.clip(RH, 0.0, 1.0)


def working_capacity_kgkg(RH_frac):
    if RH_frac < ISOTHERM_FLOOR_RH:
        uptake = 0.0
    elif RH_frac < ISOTHERM_STEP_RH:
        frac = (RH_frac - ISOTHERM_FLOOR_RH) / (ISOTHERM_STEP_RH - ISOTHERM_FLOOR_RH)
        uptake = frac * ISOTHERM_MAX_CAPACITY_KG_PER_KG
    else:
        uptake = ISOTHERM_MAX_CAPACITY_KG_PER_KG
    return uptake * DESORPTION_COMPLETENESS


def cop_for_cycle(T_target_C, T_source_C):
    if T_source_C >= T_target_C:
        return float("inf")   # source hot enough: direct exchange, no compressor work
    T_target_K = T_target_C + 273.15
    T_source_K = T_source_C + 273.15
    return (T_target_K / (T_target_K - T_source_K)) * COP_EFFICIENCY_FACTOR


def find_col(df, *needles):
    """Case-insensitive substring match for EnergyPlus CSV column names."""
    for col in df.columns:
        low = col.lower()
        if all(n.lower() in low for n in needles):
            return col
    return None


def prepare_hourly(df, system_key, p_kpa):
    """Build unified columns: chiller_on (bool), T_source_C, waste_heat_kWh."""
    mode = SYSTEM_CONFIGS[system_key]["mode"]
    df["datetime"] = parse_energyplus_datetime(df[COL_TIME], year=EPW_YEAR)
    df["Tdb_C"] = pd.to_numeric(df[COL_TDB], errors="coerce")
    df["Twb_C"] = pd.to_numeric(df[COL_TWB], errors="coerce")
    df = df.dropna(subset=["datetime", "Tdb_C", "Twb_C"]).sort_values("datetime").reset_index(drop=True)
    df["RH_frac"] = rh_from_tdb_twb_vec(df["Tdb_C"].to_numpy(), df["Twb_C"].to_numpy(), p_kpa)
    df["RH_percent"] = df["RH_frac"] * 100.0

    if mode == "condenser_water":
        df["Qrej_J"] = pd.to_numeric(df[COL_REJ_J], errors="coerce").fillna(0.0)
        df["cond_flow"] = pd.to_numeric(df[COL_COND_FLOW], errors="coerce").fillna(0.0)
        df["T_source_C"] = pd.to_numeric(df[COL_COND_TIN], errors="coerce").fillna(df["Tdb_C"])
        df["chiller_on"] = df["cond_flow"] > 1e-6
        df["waste_heat_kWh"] = (df["Qrej_J"] / 3.6e6) * RECOVERY_FRACTION

    elif mode == "desuperheater":
        col_qevap = find_col(df, "Chiller Evaporator Cooling Rate")
        col_w     = find_col(df, "Chiller Electricity Rate")
        if col_qevap is None or col_w is None:
            raise KeyError(f"[{system_key}] missing chiller output variables; add "
                           f"'Chiller Evaporator Cooling Rate' and 'Chiller Electricity Rate' "
                           f"Output:Variable objects to the IDF and rerun.")
        q_evap_kWh = pd.to_numeric(df[col_qevap], errors="coerce").fillna(0.0) / 1000.0
        w_kWh      = pd.to_numeric(df[col_w], errors="coerce").fillna(0.0) / 1000.0
        q_rej_kWh  = q_evap_kWh + w_kWh          # exact energy balance
        df["chiller_on"] = w_kWh > ACC_CHILLER_ON_MIN_KWH
        # Fixed delivered-water temperature (EPRI 2020 analog, see header). Capture fraction: Lee and Jones (1996), 10-25% typical.
        df["T_source_C"] = ACC_SOURCE_TEMP_FIXED_C
        df["waste_heat_kWh"] = q_rej_kWh * ACC_SUPERHEAT_FRACTION * RECOVERY_FRACTION
    else:
        raise ValueError(f"unknown mode {mode}")
    return df


def run_bed_aware_cycles(df, scen, sorbent_mass_kg_fleet=None):
    """Bed-aware accumulator: partial desorption progress persists in the bed
    across chiller-off gaps (unvalidated against partial-cycle kinetics --
    flagged); only completed cycles are credited with water."""
    cycle_min = scen["cycle_min"]
    is_on = df["chiller_on"].to_numpy()
    T_source_arr = df["T_source_C"].to_numpy()
    RH_arr = df["RH_frac"].to_numpy()
    heat_arr = df["waste_heat_kWh"].to_numpy()
    month_arr = df["datetime"].dt.month.to_numpy()

    cycle_records = []
    acc_minutes = acc_heat_kWh = acc_T_weighted = acc_RH_weighted = 0.0
    acc_month = None
    n_hours_in_progress = 0

    for i in range(len(df)):
        if not is_on[i]:
            continue
        acc_minutes += 60.0
        acc_heat_kWh += heat_arr[i]
        acc_T_weighted += T_source_arr[i]
        acc_RH_weighted += RH_arr[i]
        n_hours_in_progress += 1
        if acc_month is None:
            acc_month = month_arr[i]

        if acc_minutes >= cycle_min:
            T_source = acc_T_weighted / n_hours_in_progress
            RH_avg = acc_RH_weighted / n_hours_in_progress
            cop = cop_for_cycle(scen["T_target_C"], T_source)
            if np.isinf(cop):
                Q_hot_max_kWh = acc_heat_kWh
            else:
                Q_hot_max_kWh = acc_heat_kWh * cop / (cop - 1.0)
            if sorbent_mass_kg_fleet is None:
                Q_delivered_kWh = Q_hot_max_kWh
            else:
                wc = working_capacity_kgkg(RH_avg)
                Q_bed_capacity_kWh = sorbent_mass_kg_fleet * wc * THERMAL_KJ_PER_L / 3600.0
                Q_delivered_kWh = min(Q_hot_max_kWh, Q_bed_capacity_kWh)
            elec_kWh = Q_delivered_kWh / cop if (cop > 0 and not np.isinf(cop)) else 0.0
            water_L = Q_delivered_kWh * 3600.0 / THERMAL_KJ_PER_L
            cycle_records.append({"month": acc_month, "T_source_C": T_source, "RH_frac": RH_avg,
                                  "cop": cop if not np.isinf(cop) else np.nan,
                                  "water_L": water_L, "heat_pump_elec_kWh": elec_kWh,
                                  "Q_hot_max_kWh": Q_hot_max_kWh})
            acc_minutes = acc_heat_kWh = acc_T_weighted = acc_RH_weighted = 0.0
            acc_month = None
            n_hours_in_progress = 0
    return pd.DataFrame(cycle_records), n_hours_in_progress


def run_city_system_scenario(system_key, city_key, scenario_key, input_path=None, out_dir=None):
    cfg = CITY_CONFIGS[city_key]
    scen = SCENARIOS[scenario_key]
    p_kpa = station_pressure_kpa(cfg["elevation_m"])

    in_path = input_path or SYSTEM_CONFIGS[system_key]["input_template"].format(
        label=cfg["label"], city=city_key)
    out_root = Path(out_dir or OUTPUT_BASE_DIR) / system_key / city_key
    out_root.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(in_path, engine="python")
    df.columns = [c.strip() for c in df.columns]
    df = prepare_hourly(df, system_key, p_kpa)

    # PASS 1 (uncapped) -> fleet autosizing to richest completed cycle
    cyc_uncapped, _ = run_bed_aware_cycles(df, scen, sorbent_mass_kg_fleet=None)
    if not cyc_uncapped.empty:
        max_wc = ISOTHERM_MAX_CAPACITY_KG_PER_KG * DESORPTION_COMPLETENESS
        single_unit_kWh = SORBENT_MASS_PER_UNIT_KG * max_wc * THERMAL_KJ_PER_L / 3600.0
        peak_Q_hot_kWh = cyc_uncapped["Q_hot_max_kWh"].max()
        fleet_units = max(1, int(np.ceil(peak_Q_hot_kWh / max(single_unit_kWh, 1e-9))))
    else:
        fleet_units = 1
    sorbent_mass_kg_fleet = SORBENT_MASS_PER_UNIT_KG * fleet_units

    # PASS 2 (capped) -> production
    cyc_df, residual_wasted_hours = run_bed_aware_cycles(df, scen, sorbent_mass_kg_fleet=sorbent_mass_kg_fleet)

    hourly_out = df[["datetime", "Tdb_C", "Twb_C", "RH_frac", "RH_percent",
                     "chiller_on", "T_source_C", "waste_heat_kWh"]].copy()
    hourly_out.to_csv(out_root / f"{system_key}_{city_key}_{scenario_key}_hourly.csv", index=False)

    df["month"] = df["datetime"].dt.month
    monthly_rh = df.groupby("month").agg(
        Monthly_Mean_RH_percent=("RH_percent", "mean"),
        Monthly_Mean_Tdb_C=("Tdb_C", "mean"),
        Chiller_On_Hours=("chiller_on", "sum"),
    ).reset_index()

    if not cyc_df.empty:
        monthly_prod = cyc_df.groupby("month").agg(
            Total_Water_L=("water_L", "sum"),
            Total_HeatPump_Elec_kWh=("heat_pump_elec_kWh", "sum"),
            Completed_Cycles=("water_L", "count"),
            Mean_COP=("cop", "mean"),
        ).reset_index()
        monthly = monthly_rh.merge(monthly_prod, on="month", how="left")
    else:
        monthly = monthly_rh.copy()
        monthly["Total_Water_L"] = 0.0
        monthly["Total_HeatPump_Elec_kWh"] = 0.0
        monthly["Completed_Cycles"] = 0
        monthly["Mean_COP"] = np.nan
    monthly[["Total_Water_L", "Total_HeatPump_Elec_kWh", "Completed_Cycles"]] = \
        monthly[["Total_Water_L", "Total_HeatPump_Elec_kWh", "Completed_Cycles"]].fillna(0.0)

    monthly["system"] = system_key
    monthly["city"] = city_key
    monthly["scenario"] = scenario_key
    monthly["T_target_C"] = scen["T_target_C"]
    monthly.to_csv(out_root / f"{system_key}_{city_key}_{scenario_key}_monthly.csv", index=False)

    total_water_L = cyc_df["water_L"].sum() if not cyc_df.empty else 0.0
    total_elec_kWh = cyc_df["heat_pump_elec_kWh"].sum() if not cyc_df.empty else 0.0
    total_chiller_on_hours = int(df["chiller_on"].sum())

    annual = pd.DataFrame({
        "system": [system_key], "city": [city_key], "scenario": [scenario_key],
        "T_target_C": [scen["T_target_C"]], "cycle_min": [scen["cycle_min"]],
        "recovery_fraction": [RECOVERY_FRACTION],
        "cop_efficiency_factor": [COP_EFFICIENCY_FACTOR],
        "fleet_units_autosized": [fleet_units],
        "total_chiller_on_hours": [total_chiller_on_hours],
        "pct_year_chiller_on": [100.0 * total_chiller_on_hours / len(df)],
        "wasted_block_hours": [float(residual_wasted_hours)],
        "pct_chiller_on_hours_wasted": [100.0 * residual_wasted_hours / max(total_chiller_on_hours, 1)],
        "completed_cycles": [len(cyc_df)],
        "total_water_L": [total_water_L],
        "total_water_L_per_day": [total_water_L / 365.0],
        "total_heat_pump_elec_kWh": [total_elec_kWh],
    })
    annual.to_csv(out_root / f"{system_key}_{city_key}_{scenario_key}_annual_summary.csv", index=False)

    print(f"[{system_key}/{city_key}/{scenario_key}] chiller-on={total_chiller_on_hours}h "
          f"({100*total_chiller_on_hours/len(df):.1f}%), cycles={len(cyc_df)}, "
          f"water={total_water_L:.1f}L/yr, hp_elec={total_elec_kWh:.1f}kWh/yr")
    return monthly


def plot_rh_vs_production(all_monthly, scenario_key, out_dir):
    sub = all_monthly[all_monthly["scenario"] == scenario_key]
    fig, ax = plt.subplots(figsize=(9, 6))
    for (system_key, city_key), grp in sub.groupby(["system", "city"]):
        ax.scatter(grp["Monthly_Mean_RH_percent"], grp["Total_Water_L"],
                   label=f"{system_key} {CITY_CONFIGS[city_key]['label']}", alpha=0.7, s=18)
    ax.set_xlabel("Monthly mean relative humidity (%)")
    ax.set_ylabel("Monthly water production (L)")
    ax.set_title(f"RH vs. AWH water production -- {scenario_key} scenario")
    ax.legend(fontsize=7)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out_path = Path(out_dir) / f"RH_vs_Production_{scenario_key}.png"
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    print(f"Saved plot: {out_path}")


def run_all(systems=("Hybrid", "WCC", "ACC"), cities=None, scenarios=None, out_dir=None):
    cities = cities or list(CITY_CONFIGS)
    scenarios = scenarios or list(SCENARIOS)
    all_monthly = []
    for system_key in systems:
        for city_key in cities:
            for scenario_key in scenarios:
                try:
                    m = run_city_system_scenario(system_key, city_key, scenario_key, out_dir=out_dir)
                    all_monthly.append(m)
                except FileNotFoundError as e:
                    print(f"[{system_key}/{city_key}/{scenario_key}] SKIPPED -- {e}")
    if all_monthly:
        combined = pd.concat(all_monthly, ignore_index=True)
        combined_dir = Path(out_dir or OUTPUT_BASE_DIR) / "Combined"
        combined_dir.mkdir(parents=True, exist_ok=True)
        combined.to_csv(combined_dir / "All_Systems_Cities_Monthly_Summary.csv", index=False)
        for scenario_key in scenarios:
            plot_rh_vs_production(combined[combined.system.isin(systems)], scenario_key, combined_dir)


if __name__ == "__main__":
    run_all()
