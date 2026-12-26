# Catalog contracts

Capability Contracts owns shared capability IDs. Each index keeps a locked registry snapshot at its existing path. Definitions describe electrical roles. Voltage, current, protection, timing and assembly limits belong to each board binding or equipment requirement. A future GPIO-L/M/H profile can reference these roles and declare model-specific ratings.

## Board records

`data/boards.json` identifies the exact source revision and reviewed connector scope. Each numbered position carries its printed label, schematic fact, direction, capability IDs, source locators and parameter claims. A complete connector position map can coexist with partial review of the full board.

`capability_groups` consumes multiple physical positions together. H-bridge terminals, CAN conductors and the wheel-angle interface require their complete group and supporting configuration. `assembly_conditions`, `shared_constraints`, `resource_groups` and `modes` retain population choices, jumpers, mutually exclusive uses and firmware limitations.

Record IDs remain stable for an exact hardware design. A materially different hardware revision receives a separate record. Corrections to research use Git history and retain their source baseline. Catalog edits do not imply a new physical-board revision.

## Equipment records

The Equipment Interface Index owns manufacturer/model/ordering-variant records. Each connection role names the capability required from a controller. Permanent supply, switched load power, command lead, return and feedback have separate requirements where the source supports that distinction.

Both indexes vendor the same Capability Contracts registry, runtime and schemas. `reference/contracts.lock.json` identifies the exact source commit, version and file hashes. Shared definitions and rules are edited in Capability Contracts. [Offer/request and operating-profile integration](capability-contracts.md)

## Electrical claims

Every parameter has `name`, `value`, `unit`, `kind`, `conditions` and `source_ids`. A value is a number, an inclusive two-number published range, or `null`. Unknown kinds contain `unknown` and retain a null value. Zero is a measured or specified value and requires its own evidence.

Kinds preserve the source semantics, including nominal, operating, idle, startup, stall, initial coil current, minimum command drive and duration. A minimum command-drive requirement does not establish maximum command current. A component peak rating, fuse size or connector rating does not establish continuous board capacity.

Numeric claims require source references. Sources use immutable Git commit URLs where available. Manufacturer documents include a retrieved-file SHA-256 and page/table locator. The repository stores extracted factual observations and links. Third-party source files retain their original licenses.

## Evidence and qualification

The initial board state is `source-reviewed`. The initial equipment state is `candidate`. Sources establish what the reviewed document or circuit says. Electrical compatibility also requires assembly identity, operating envelope, timing, concurrent budgets and test evidence. Qualification should be added through an explicit evidence contract when real assemblies and tests are available.

The initial pinout renderer uses `documented` statuses directly. It never invokes the SRS conformance evaluator. Dashed capability boxes mark sourced allocations whose full electrical qualification remains open.

## Coverage review

1. Select exact equipment variants and operating cases for an installation.
2. Gather all required connection roles, including grounds, excitation and feedback.
3. Bind each role to board pins and complete resource groups in one assembly and firmware mode.
4. Compare voltage windows, signal topology, polarity, command thresholds, current semantics, startup duration, inductive suppression and safe states.
5. Budget concurrent continuous loads, overlapping starts, return paths, connector contacts, copper and thermal conditions.
6. Record each case as supported by evidence, requiring an adapter, unresolved, or outside the selected board envelope. Preserve every unresolved field.
7. Use those cases to choose UFC pin coverage and numeric board requirements. Reference the selected catalog commit and equipment IDs from the UFC SRS and verification records.

The tools validate data integrity and offer/request contracts, render profile-aware views and expose shared profile-selection/matching queries. Coverage decisions retain their explicit engineering evidence and unresolved electrical conditions.
