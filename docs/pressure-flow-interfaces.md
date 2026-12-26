# Pressure and flow input-conditioning cases

## ifm PT5404

PT5404 is the selected 0–10 bar, two-wire 4–20 mA pressure transmitter. The datasheet identifies M12 pin1 brown as L+ and pin2 white as OUT. Its alternative PT53xx arrangement uses a different output contact. The controller receiver completes the two-wire loop return. [Manufacturer datasheet, pp1–3](https://media.ifm.com/dam/f36c181f-e6cb-4b49-be10-4a6723bf11ab/Original/PT5404-01_EN-GB.pdf).

Excitation is 8.5–36 V. The published maximum loop load is `(Ub − 8.5 V) / 21.5 mA`, with examples of 160 ohm at 12 V and 720 ohm at 24 V. A hypothetical 250 ohm receiver exceeds the published 12 V load allowance. Total receiver and wiring burden, supply tolerance and fault behavior belong in the selected UFC input case. The 1 ms analog step-response value remains separate from acquisition rate and delivered data age. [Manufacturer electrical and response specifications](https://media.ifm.com/dam/f36c181f-e6cb-4b49-be10-4a6723bf11ab/Original/PT5404-01_EN-GB.pdf).

## ifm SM6000

SM6000 uses an 18–30 V SELV/PELV supply and lists 95 mA consumption at 24 V. The output-load contribution and all-condition supply maximum remain unresolved. Its 200 mA switching-output rating describes drive capacity. The 5 s power-on delay supplies a readiness interval with inrush still unspecified. [Manufacturer datasheet, pp1–2](https://media.ifm.com/dam/8444924b-7af3-453a-9a67-2825bc397287/Original/SM6000-03_EN-GB.pdf).

| Contact | Source role | Profile choices |
| --- | --- | --- |
| M12.1 brown | L+ | Sensor supply |
| M12.3 blue | L− | Common return |
| M12.2 white | OUT2 | 4–20 mA with maximum 500 ohm receiver load, or 0–10 V with minimum 2000 ohm load |
| M12.4 black | OUT1 | Quantity pulse output, or IO-Link C/Q |

The matrix preserves exclusivity on each shared output. Functions on separate output contacts retain candidate joint-configuration status. The pulse width is configurable from 10 ms to 2 s. Output frequency also depends on flow and pulse scaling. IO-Link uses COM2 at 38.4 kbit/s, revision1.1, master port typeA and a minimum 5 ms process cycle. The published flow response is 150 ms at dAP=0,T19. Process transport timing and physical measurement response retain their different meanings. [Manufacturer timing, IO-Link and wiring tables, pp2–5](https://media.ifm.com/dam/8444924b-7af3-453a-9a67-2825bc397287/Original/SM6000-03_EN-GB.pdf).

The selected meter covers 0.1–25 L/min conductive liquids with conductivity at least20 µS/cm and viscosity below70 mm²/s at40°C. Fluid, process fitting and pressure/installation compatibility need their own review. An IO-Link profile requires a real master physical layer. A configurable digital GPIO or UART role alone supplies insufficient interface evidence. [Manufacturer application and installation data](https://media.ifm.com/dam/8444924b-7af3-453a-9a67-2825bc397287/Original/SM6000-03_EN-GB.pdf).

---

<sub>Supported by FortneyMFG</sub>
