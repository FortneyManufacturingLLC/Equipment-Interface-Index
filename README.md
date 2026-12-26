<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# AgOpenNexus Equipment Interface Index

Source-backed electrical needs of equipment connected to agricultural controllers, including section valves, rate valves, flow sensors, electric autosteer motors and hydraulic coils.

The catalog contains 21 candidate equipment records. Each record preserves exact known variant, separate power and command roles, voltage windows, operating conditions, current semantics and remaining electrical questions. Operating profiles describe the selected interface configuration. Autosteer research includes a Phidgets motor, HydraForce coil voltage options, Honeywell RTY060LVEAX/RTY060HVEAX wheel-angle sensor candidates and three GNSS receiver variants. GNSS profiles separate receiver update ceilings, delivered-message service rates, UART bit rates and I2C bus rates. [GNSS transport evidence](docs/gnss-transports.md)

Open [the offline browser](site/index.html) after cloning or downloading this repository. Search by model, application, capability ID or electrical claim.

The [pressure and flow input-conditioning cases](docs/pressure-flow-interfaces.md) add exact PT5404 current-loop burden limits and SM6000 analog, pulse and IO-Link alternatives with shared-contact constraints.

`data/equipment.json` owns equipment facts and connection requirements. `reference/capabilities.json` is a locked snapshot from Capability Contracts. `reference/contracts.lock.json` pins the registry, runtime, schemas and version by exact commit and hashes. [Contract integration and profile queries](docs/capability-contracts.md)

The board catalog indexes per-contact roles, complete pin groups and assembly constraints. [Board catalog](https://github.com/NexusCommons/Board-Capability-Index/tree/codex/initial-indexes)

## Validate and regenerate

[Electrical load cases for UFC coverage](docs/ufc-load-cases.md) collects the indexed section, rate, autosteer and GNSS current/voltage cases with their source conditions.

```powershell
python tools/catalog.py
python tools/catalog.py --check
python -m unittest discover -s tools -p 'test_*.py'
```

These commands use the Python standard library. Update shared definitions through Capability Contracts, then refresh both index snapshots and locks. The initial validator and browser tools are copied from that repository under GPL-3.0-only.

## Add a record

Add exact identity and source provenance before assigning electrical roles. Give every numeric claim its source semantics and conditions. Preserve unknown quantities as null. Run validation, tests and generation, then commit the data and generated site together.

Read [the data contract and coverage workflow](docs/data-model.md) and [the research backlog](docs/coverage-backlog.md).

Initial records carry source-reviewed or candidate evidence states. Assembly qualification requires an explicit test-backed evidence contract. Current tools present factual observations and open questions for engineering review.

## License

Documentation and data use CC-BY-SA-4.0. Tools use GPL-3.0-only. Third-party source designs and manufacturer literature retain their original rights and attribution. Original manufacturer PDFs and source-board images are linked through provenance records.

---

<sub>Supported by FortneyMFG</sub>
