# Shared capability contracts

Capability Contracts owns capability ID meanings, metric dimensions, offered/requested claim schemas, operating-profile rules and the shared validation/matching runtime. Both reference indexes pin version 0.1.0 at `c07328e270835805fd9d3008d893b70f645b9b5e`. [Shared source](https://github.com/FortneyManufacturingLLC/Capability-Contracts/tree/c07328e270835805fd9d3008d893b70f645b9b5e)

`reference/contracts.lock.json` records the source repository, exact commit, version and SHA-256 of every distributed file. Each index keeps its historical registry path as a locked compatibility snapshot. The vendored runtime and schemas live under `reference/contracts/`. Normal catalog validation verifies the bundle before executing its runtime and works offline.

## Update the shared bundle

Edit definitions and behavior in Capability Contracts, commit and review that source, then refresh both indexes with the same exact commit.

```powershell
git clone --branch codex/initial-contracts https://github.com/FortneyManufacturingLLC/Capability-Contracts ../Capability-Contracts
python tools/sync_contracts.py --source ../Capability-Contracts --commit c07328e270835805fd9d3008d893b70f645b9b5e
```

The synchronization command reads committed Git blobs, so local uncommitted source edits cannot enter the pinned bundle. Commit the resulting snapshot, lock and regenerated site together. Existing registry IDs retain their meanings.

## Offers, requests and profiles

Each current record adds `capability_contract`. Its `offers` describe functions supplied by the record's endpoints. Its `requests` describe functions needed from a connected provider. A board can offer input interfaces and request external power. A sensor can request excitation and a compatible input while offering measured-position data.

Each claim carries its capability ID, endpoint, evidence, conditions, factual parameters, protocol/data attributes and explicit metrics. `operating_profiles` references the exact claims available together in that mode. `constraints.exclusive_sets` limits simultaneous choices. `constraints.shared_resources` models additive usage against a declared budget.

The original pin/requirement rows remain available. Mirrored endpoint, electrical parameter, group membership and condition observations are checked against those rows. Update the source row and its mirrored contract claim together so validation can detect drift. The catalog's shared validator checks the additive contracts and source references. Catalogs predating the additive `contracts_schema_version` marker retain their existing validation path.

## Rates and unknowns

Metrics carry explicit minimum/maximum bounds, units and guaranteed, configurable or unknown semantics. Update rates use frequency units, while latency and data age use time units. Bus bit rates have bandwidth units. The shared matcher converts supported compatible units.

An offered guaranteed interval must satisfy the requested interval. Configurable intervals can require selecting a suitable configuration. Every request uses one complete offered claim from the selected profile. Repeated use of one offered claim leaves joint allocation unresolved.

Actual board operating profiles retain unknown feasibility where secondary modes, assemblies or concurrent budgets remain open. Equipment profiles retain candidate status. Published typical sensor delay remains a factual parameter, while guaranteed update-rate/latency bounds remain unknown. Hardware compatibility also needs electrical, wiring, protocol, calibration and test evidence.

The shared repository includes an explicitly illustrative GPS provider with separate UART and I2C profiles, different data fields and rates, exclusivity and processing-budget constraints. Those example values belong to the illustrative model.

## Query catalog profiles

From a Board Capability Index checkout, this selection intentionally fails because the RC15 section modes share resources.

```powershell
python tools/contract_query.py select data/boards.json agopengps-rate-rc15 single-sections paired-sections
```

With sibling index checkouts pinned to the same contracts commit, compare a board profile's offers against an equipment profile's requests.

```powershell
python tools/contract_query.py match data/boards.json agopengps-aio-v4.5-standard cytron-steering ../Equipment-Interface-Index/data/equipment.json EQ-HW-01 published-interface
```

The current example returns unknown because the declared assembly conditions and electrical parameters require further evaluation. Valid selections and satisfied/configurable comparisons exit 0. Invalid, incompatible and unknown results exit 1. Compare the reverse direction separately to evaluate the equipment's offered feedback against controller requests.
