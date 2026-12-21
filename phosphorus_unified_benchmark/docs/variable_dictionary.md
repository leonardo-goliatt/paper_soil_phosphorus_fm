# Variable dictionary and Hedley mapping

Source: PANGAEA 10.1594/PANGAEA.883611 parameter table, Hou et al. (2018) Scientific Data 5, 180166. The flattened CSV repeats short names (P, P inorg, P org); suffixes follow PANGAEA parameter order and meaning comes from the Comment field of each parameter. Rows below follow that order. n is the non-missing count in the raw file of 802 rows.

| # | Raw column | PANGAEA meaning | n | Role in this paper |
|---|---|---|---|---|
| 1 | `Code` | Code: sample identifier | 802 | group |
| 2 | `Reference` | Reference/source: source publication, 98 values | 802 | group: reference split |
| 3 | `Country` | Country: 36 countries | 800 | group: country split |
| 4 | `Site` | Site: site name, missing on 276 rows | 526 | group: site split with fallback |
| 5 | `Latitude` | Latitude: origin latitude | 720 | context |
| 6 | `Longitude` | Longitude: origin longitude | 719 | context |
| 7 | `MAT` | MAT: mean annual temperature, origin, deg C | 604 | context, superseded by MAT_2 |
| 8 | `MAP` | MAP: mean annual precipitation, origin, mm | 667 | context, superseded by MAP_2 |
| 9 | `Elevation` | Elevation: origin elevation, m | 501 | context, superseded by Elev2 |
| 10 | `Slope` | Slope: origin slope, mixed units | 166 | excluded |
| 11 | `Vegetation type` | Vegetation type: origin free text, 30 values | 802 | context |
| 12 | `Stand age` | Stand age: origin free text | 634 | excluded |
| 13 | `Parent material` | Parent material: origin free text, 85 values | 728 | context |
| 14 | `Soil type` | Soil type: origin, mixed classification systems | 778 | context |
| 15 | `Soil class` | Soil class: classification system of Soil type | 749 | context |
| 16 | `Soil age` | Soil age: years, only 45 rows | 45 | excluded, denominator |
| 17 | `Comment` | Comment: site note | 554 | excluded |
| 18 | `Soil hori` | Soil horizon: horizon label or depth interval text | 802 | context |
| 19 | `-` | First extract with water: water-soluble Pi, mg/kg, 61 rows | 61 | target component, excluded as predictor |
| 20 | `P inorg` | P inorg: Resin: resin Pi, mg/kg | 551 | target component |
| 21 | `P inorg_2` | P inorg: Bicarbonate: HCO3 Pi, mg/kg | 593 | target component |
| 22 | `P inorg_3` | P inorg: First two: HCO3 Pi plus water/resin Pi, mg/kg, 162 rows | 162 | target component |
| 23 | `P org` | P org: Bicarbonate: HCO3 Po, mg/kg | 710 | TARGET labile_po |
| 24 | `P inorg_4` | P inorg: Hydroxide: OH Pi, mg/kg | 751 | TARGET moderately_labile_pi |
| 25 | `P org_2` | P org: Hydroxide: OH Po, mg/kg | 706 | TARGET moderately_labile_po |
| 26 | `P` | P: Apatite: 1 M HCl Pi, mg/kg | 709 | TARGET primary_mineral_p |
| 27 | `P inorg_5` | P inorg: Sonic: sonication Pi, mg/kg, 120 rows | 120 | excluded, denominator, part of occluded |
| 28 | `P org_3` | P org: Sonic: sonication Po, mg/kg, 118 rows | 118 | excluded, denominator, part of occluded |
| 29 | `P inorg_6` | P inorg: Conc. HCl: concentrated HCl Pi, mg/kg, 125 rows | 125 | excluded, denominator, part of occluded |
| 30 | `P org_4` | P org: Conc. HCl: concentrated HCl Po, mg/kg, 127 rows | 127 | excluded, denominator, part of occluded |
| 31 | `P_2` | P: Residue: residual P, mg/kg | 718 | excluded, part of occluded |
| 32 | `P org_5` | P org: Total: total organic P measured separately, mg/kg | 359 | excluded, target-adjacent |
| 33 | `P_3` | P: Sum of P fraction: sum of Hedley fractions, mg/kg | 397 | excluded, leakage against targets |
| 34 | `P_4` | P: Total P measured separately: soil total P, mg/kg | 389 | excluded, leakage, see protocol |
| 35 | `Comment_2` | Comment: P fractions: extraction variant notes | 249 | context, method heterogeneity flag |
| 36 | `pH` | pH: soil pH in water | 607 | predictor ph, core |
| 37 | `TOC` | TOC: total organic carbon, % | 652 | predictor toc_pct, core |
| 38 | `TN` | TN: total nitrogen, % | 476 | predictor tn_pct, rich set |
| 39 | `Al` | Al: DCB: dithionite-citrate-bicarbonate Al, mg/kg, 89 rows | 89 | excluded v1, denominator |
| 40 | `Fe` | Fe: DCB: DCB Fe, mg/kg, 129 rows | 129 | excluded v1, denominator |
| 41 | `Al_2` | Al: Oxalate: oxalate Al, mg/kg, 136 rows | 136 | excluded v1, expensive arm later |
| 42 | `Fe_2` | Fe: Oxalate: oxalate Fe, mg/kg, 164 rows | 164 | excluded v1, expensive arm later |
| 43 | `DBD` | DBD: dry bulk density, g/cm3, 123 rows | 123 | excluded v1, denominator |
| 44 | `Texture` | Texture: texture class text, 65 rows | 65 | excluded |
| 45 | `Sand` | Sand: sand, % | 332 | context, texture arm later |
| 46 | `Silt` | Silt: silt, % | 312 | context, texture arm later |
| 47 | `<2 µm` | Clay <2 um: clay, % | 386 | predictor clay_pct, texture sets |
| 48 | `Method comm` | Method comment: particle size method | 339 | context |
| 49 | `P_5` | P: Microbial biomass: microbial biomass P, mg/kg, 53 rows | 53 | excluded, target-adjacent |
| 50 | `Latitude 2` | Latitude 2: latitude, Google Earth filled when missing | 800 | predictor candidate, grouping fallback |
| 51 | `Longitude 2` | Longitude 2: longitude, Google Earth filled when missing | 800 | predictor candidate, grouping fallback |
| 52 | `MAT_2` | MAT_2: MAT reported or WorldClim filled, deg C | 801 | predictor mat_c, core |
| 53 | `MAP_2` | MAP_2: MAP reported or WorldClim filled, mm | 801 | predictor map_mm, core |
| 54 | `Aridity index` | Aridity index: CGIAR-CSI aridity index, higher is wetter | 800 | predictor aridity_index, core |
| 55 | `Elev2` | Elev2: elevation reported or WorldClim filled, m | 797 | predictor elevation_m, core |
| 56 | `Soil type_2` | Soil type_2: USDA soil type, 13 values | 753 | context, categorical arm later |
| 57 | `Parent material_2` | Parent material_2: grouped parent material, 9 values | 376 | context, categorical arm later |
| 58 | `Vegetation type_2` | Vegetation type_2: grouped vegetation, 8 values | 791 | context, categorical arm later |
| 59 | `Slope_2` | Slope_2: slope in degrees | 166 | excluded v1 |
| 60 | `Depth soil` | Depth soil: soil depth, values in cm despite declared m | 684 | predictor depth_cm, core |
| 61 | `Comment_3` | Comment_3: depth and horizon notes | 116 | context |
| 62 | `Code_2` | Code_2: depth code 0 organic to 5 unclear | 802 | context |
| 63 | `P_6` | P: Total P2: sum of fractions, else measured total, mg/kg | 784 | TARGET total_p, secondary |
| 64 | `P inorg_7` | P inorg: Available: resin Pi plus HCO3 Pi, or HCO3 Pi first extract, mg/kg | 747 | TARGET labile_pi |
| 65 | `P org_6` | P org: Sum HCO3 Po and OH Po: organic P aggregate, mg/kg | 652 | TARGET organic_p_agg, secondary |
| 66 | `P inorg_8` | P inorg: Primary P: HCl Pi aggregate, missing encoded as zero | 802 | REJECTED, use raw HCl Pi column |
| 67 | `P inorg_9` | P inorg: Secondary P: OH Pi aggregate, missing encoded as zero | 802 | REJECTED, use raw OH Pi column |
| 68 | `P_7` | P: Occluded P: total P minus extracted fractions, mg/kg | 743 | TARGET occluded_p |

## Target pools

Primary targets mirror the six Hedley pools of He et al. (2023): labile Pi, labile Po, moderately labile Pi, moderately labile Po, primary mineral P and occluded P. total_p and organic_p_agg are secondary targets. Total P never enters as a predictor in the primary arm: it is the sum of the target fractions, so it leaks the answer and costs the same laboratory work the model claims to replace. A declared secondary arm may add it later to quantify that leakage against He et al. (2023), where total P was the leading predictor.

## Leakage and cost notes

- Every P fraction column is target-side. None enters X.
- Microbial biomass P and total organic P are target-adjacent laboratory assays, excluded.
- Oxalate and DCB Al and Fe are laboratory extractions with small denominators, reserved for a declared expensive-predictor arm.
- Latitude and longitude stay out of the primary feature sets. They define grouping fallbacks and a later spatial arm, since coordinates can memorize reference and country.
