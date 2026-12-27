<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# Electrical load cases for UFC coverage

The indexed candidates span sensor excitation, logic signalling, motor power and coil power. Each catalog record retains the exact source variant and operating conditions. The figures below are inputs to a selected installation case. Startup overlap, return paths, suppression, connector contacts, copper, thermal conditions and fault response remain part of the board-specific review.

## Section and rate control

| Catalog case | Source voltage | Published load/current case | Separate controller roles |
| --- | --- | --- | --- |
| EQ-TJ-01, TeeJet 344B BEC50515-22P | Nominal 12 V system, nominal-current table at 13.8 V | 1.1 A nominal. Family load case 1.7 A at 40 in-lb. Family statement below 2 A with startup/stall/duty scope unresolved | Red permanent positive, black return, white switched-positive command. Command-lead current remains unknown |
| EQ-TJ-02/03, TeeJet 344B/346B BE | Nominal 12 V system, table at 13.8 V | 1.1 A/1.75 A nominal respectively, startup/stall unknown | Two-wire reversing actuator drive |
| EQ-TJ-04/05, TeeJet AA344B/AA346B regulating motor | Nominal 12 V system, table at 13.8 V | 0.15 A/0.5 A nominal respectively, startup/stall unknown | Two-wire reversing actuator drive |
| EQ-TJ-06/07, TeeJet AA144A-1/AA145H-1 section solenoids | Nominal 12 V | Published draw 2.5 A/2.9 A respectively, timing and thermal scope unresolved | Switched coil supply, return and selected suppression |
| EQ-KZ-02, KZValve EH2 options | 9–18 V, nominal 12 V | 0.8–2.5 A operating,4.4–11.5 A startup,7.5 A stall. Variant/loading conditions remain attached to the record | Permanent supply and return, selected command polarity/topology. Positive-signal command minimum drive 10 mA is a separate requirement |

The TeeJet 344B 22 RPM mechanical shutoff response is 0.7 s. It supplies one component of a section-control timing budget. The complete controller-to-command-to-valve-to-flow closure timing requires its own evidence. Simultaneously starting multiple sections requires the selected actuators' startup magnitude and duration. [TeeJet catalog, printed pp144–145](https://www.teejet.com/-/media/dam/agricultural/usa/sales-material/catalog/cat52-us_11-valves_manifolds.pdf), [KZValve catalog, printed p75](https://idex.cachefly.net/KZV/KZValve_Catalog.pdf).

## Autosteer

| Catalog case | Source voltage | Published current case | Controller interface |
| --- | --- | --- | --- |
| EQ-PH-01, Phidgets 3269_3 motor | Rated 24 V | Rated 2.2 A, stall 10.8 A | Reversing motor-power output and return path sized for the selected operating/fault case |
| EQ-HF-01/02, HydraForce size-10 E-coil | Nominal 12 V/24 V | Initial 1.69 A/0.84 A respectively | Selected coil, valve, command method and suppression assembly |
| EQ-HW-01, Honeywell RTY060LVEAX | 4.5–5.5 V | Normal maximum 20 mA, output-ground-short supply maximum 25 mA | European pins 1 GND / 2 Vcc / 3 output,0.5–4.5 V standard ratiometric output |
| EQ-HW-02, Honeywell RTY060HVEAX | 10–30 V | Normal maximum 32 mA, output-ground-short supply maximum 47 mA | Same selected European pin roles,0.5–4.5 V non-ratiometric output |

Motor load current, hydraulic coil initial current and sensor excitation current retain their distinct source semantics. Installation linkage, sensor travel/calibration and actuator mechanics accompany the electrical case. [Phidgets motor specifications](https://www.phidgets.com/?prodid=993), [HydraForce coil table](https://www.hydraforce.com/globalassets/2.-products/product-pdf-override-files/coil_10-xxex-x_2026-07-22.pdf), [Honeywell RTY specifications](https://prod-edam.honeywell.com/content/dam/honeywell-edam/sps/siot/en-us/products/sensors/motion-position-sensors/magnetic-position-sensors/common/documents/sps-siot-rty-series-rtp-series-datasheet-32307665-b-en-ciid-154842.pdf).

## GNSS

| Catalog case | Bare-module supply | Published operating current | Additional boundary |
| --- | --- | --- | --- |
| EQ-UB-01, ZED-F9P-04B-01 HPG 1.32 | 2.7–3.6 V | Indicative 85 mA tracking,90 mA acquisition,130 mA acquisition peak under the documented all-constellation 25 °C case | Guaranteed all-condition supply maximum and startup inrush remain unknown. Backup and active antenna circuitry require separate power cases |
| EQ-UC-01/02, UM982/UM982C | 3.0–3.6 V including ripple | Typical 180 mA, operating maximum 300 mA at 3.3 V | Power-on inrush is warned about but lacks magnitude/duration. Antenna bias and carrier-board regulators require separate budgets |

The indexed UM982eb carrier input is 3.2–5 V. That carrier boundary includes its LDO, antenna boost, indicators and selected antenna-feed path. Receiver navigation/heading rates, UART baud, I2C host clock and delivered-message timing remain separately recorded in [the GNSS transport evidence](gnss-transports.md). Manufacturer hashes and table locators are retained in the catalog.

## Coverage case to complete

For each target machine, select exact records and count the simultaneously active instances. Bind permanent power, switched commands, reversing pairs, signal returns, feedback and transports to complete board resource groups. Sum operating loads and evaluate credible overlapping starts with their durations. Review the resulting cases against the chosen UFC assembly, connector, return and thermal limits.

The current gaps are quantified startup duration, exact command-current ceilings, guaranteed pulse-input timing, carrier-level GNSS current and per-message delivery under simultaneous transport traffic. These fields remain explicit unknowns in the indexes.

---

<sub>Supported by FortneyMFG</sub>
