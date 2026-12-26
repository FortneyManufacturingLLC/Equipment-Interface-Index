# Initial coverage and next research

The first seed reviews the main 23-position field connector of four designs, totaling 92 positions.

| Design | Source baseline | Reviewed scope |
| --- | --- | --- |
| AIO v4.5 Standard | AgOpenGPS-Official/Boards `c8a3da731059fe27af254af68d6dc0db7dc03939` | J2 AMPSEAL |
| AIO v4.5 Micro | Same commit | J2 AMPSEAL |
| RC11-2 | AgOpenGPS-Official/Rate_Control `4c3933daf50ff783478453acdddedc1778007b5d` | J12 AMPSEAL |
| RC15 | Same commit | J2 AMPSEAL, both published section modes |

Connector mating-face versus wire-side captions remain unresolved. The UI therefore presents numerical pin order. Pin orientation must be confirmed before producing wiring harness instructions.

RC15 publishes 14 single section outputs or seven paired outputs. Reviewed firmware at SK21/AOG_RC `40c741f2f1238a98d281eaf955860207ace72bd4`, `Relays.ino` case 5, handles eight logical section states. The records preserve both the published map and this implementation discrepancy. Its 3.6 A peak annotation lacks duration, temperature and channel/system allocation.

AIO Standard and Micro have byte-identical source pinout images, while their release-note lock-current claims differ. Both source drawings label pin 6 LOCK/RIGHT, while the reviewed schematics connect RIGHT. The extra LOCK interpretation remains open.

## Expand the board census

Create a source-backed inventory of current and historical AgOpenGPS board releases, including other AIO revisions and connector formats, standalone autosteer designs, legacy controller boards and additional rate/section designs. Add exact revision records incrementally. The four seeds are the initial reviewed set.

## Complete each assembly

Review auxiliary connectors, serial/IMU/GNSS interfaces, alternative connector populations and power paths. Record actual installed driver/transceiver options and matching firmware. Establish continuous and concurrent-load envelopes through assembly-level evidence.

## Expand the equipment census

Priorities include additional electric steering motors and wheel drives, wheel-angle sensors, hydraulic steering valves, engage valves, pressure/current kickout sensors, work switches, flowmeters, section valves, regulating valves and pump drivers. Exact ordering codes, connectors and harness diagrams must accompany electrical requirements. The first equipment seed includes a Phidgets motor and HydraForce coil options for autosteer research. Wheel-angle sensor manufacturer specifications remain a research gap.
