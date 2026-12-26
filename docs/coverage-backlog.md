# Equipment coverage and next research

The catalog contains 19 candidate equipment records, including TeeJet section and regulating actuators, KZValve actuator options, HydraForce coil voltage options, a TeeJet flowmeter family, a Phidgets steering motor, two exact Honeywell rotary position sensors and three GNSS receiver variants.

Each record retains manufacturer variant, separate connection roles and published electrical semantics. Operating profiles select the active interface. Permanent load current, command current and return path require their own review. Unknown startup, stall, pulse timing and harness details remain open in the records.

## Section-control actuator detail

EQ-TJ-01 now records the manufacturer positively switched BEC red permanent supply, black return and white positive-command wiring roles. Its nominal 1.1 A at 13.8 V remains separate from the published 1.7 A at 40 in-lb and family less-than-2 A current statement. The 344B 22 RPM shutoff response is 0.7 s. Startup/stall current, command-lead draw and guaranteed end-to-end flow-closure timing remain unknown. The 20 s power-disconnect fuse-reset instruction supplies a reset procedure. [Manufacturer catalog, printed pp144-145](https://www.teejet.com/-/media/dam/agricultural/usa/sales-material/catalog/cat52-us_11-valves_manifolds.pdf)

## Autosteer sensor coverage

Honeywell RTY060LVEAX and RTY060HVEAX are manufacturer-listed 60-degree sensor candidates. The low-voltage option accepts 4.5–5.5 V and specifies 20 mA maximum normal supply current. The high-voltage option accepts 10–30 V and specifies 32 mA maximum normal supply current. Output-ground-short supply maxima are 25 mA and 47 mA respectively.

The selected standard-output models publish 0.5–4.5 V signal ranges. The LV output is ratiometric to its nominal 5 V supply. The HV output is non-ratiometric. European connector pin numbering is GND1, Vcc2 and Output3. North American options use different supply/return pin numbering. Manufacturer URLs, document hashes and locators are in each record.

Controller input loading, protection, fault behavior, linkage ratio, usable travel and calibration remain installation-specific qualification work.

## GNSS transport coverage

ZED-F9P-04B-01 HPG 1.32, UM982 PN 2310415000002 and UM982C have sourced supply/current limits, UART roles and manufacturer receiver update rates. The F9P also has an I2C profile. Per-message delivery, concurrent traffic and end-to-end timing remain explicit unknowns. UM982 I2C/CAN are reserved and unsupported in the reviewed manual. UM982C documentation has conditional/reserved-interface wording that requires exact hardware/firmware confirmation. [GNSS transport evidence](gnss-transports.md)

## Priorities

- Resolve per-port Unicore command configuration and message rates for the installed firmware, then qualify simultaneous navigation, heading, corrections and raw-observation traffic.
- Add hydraulic steering valves as exact valve, coil and suppression assemblies.
- Document engage valves, pressure/current kickout sensors, steering wheel drives and controller-ready interfaces.
- Add more flowmeter output topologies, pressure transmitters and work switches with exact supply, signal and timing requirements.
- Expand section and rate equipment across additional manufacturers with complete ordering codes and harness diagrams.
- Record external relay and motor-driver module control-input requirements separately from field-load ratings and supply consumption.
- Resolve startup and stall cases, overlapping-load budgets, command-loss behavior and power-loss behavior for selected UFC installation cases.

The board catalog's census tracks further controllers, relay interfaces, switch boxes and support hardware for research. [Board source census data](https://github.com/NexusCommons/Board-Capability-Index/blob/codex/initial-indexes/data/discovery.json)
