<!-- SPDX-License-Identifier: CC-BY-SA-4.0 -->

# GNSS transport and service evidence

The equipment records describe bare receiver modules. Carrier-board VIN, antenna-bias power and controller electrical qualification need their own evidence. Exact source URLs, retrieved-file SHA-256 values and page/table locators are attached to each record in `data/equipment.json`.

## u-blox ZED-F9P-04B-01 with HPG 1.32

The selected all-constellation case tracks GPS, GLONASS, Galileo and BeiDou. Datasheet Table 2 publishes maximum RTK, PVT and raw-observation rates of 7, 9 and 15 Hz respectively. Its footnote limits the measured case to primary navigation output with secondary output disabled. Other constellation combinations have different ceilings. These receiver rates accompany both transport profiles as factual parameters. Guaranteed delivered-message update rate, latency and data age remain unknown until the selected configuration is verified. [Datasheet, p4 Table 2](https://content.u-blox.com/sites/default/files/ZED-F9P-04B_DataSheet_UBX-21044850.pdf)

UART1 and I2C support the same documented input/output protocols. UBX-NAV-PVT supplies navigation position, velocity and time after explicit message enablement. Default UART1 and I2C output uses NMEA messages. UBX output messages require configuration. UART supports the discrete rates 9600, 19200, 38400, 57600, 115200, 230400, 460800 and 921600 bit/s, with 8N1 framing. The UART1 candidate selects the documented default 38400 bit/s setting. I2C is a peripheral Fast-mode interface with a 400 kbit/s ceiling, selected explicitly in the I2C candidate. Alternative discrete UART settings require an explicit configuration. Standard-mode is unsupported. Port bandwidth, enabled message sizes/counts, host I2C polling and receiver buffer capacity determine delivered service timing. [Datasheet, p19 Table 23](https://content.u-blox.com/sites/default/files/ZED-F9P-04B_DataSheet_UBX-21044850.pdf), [Integration manual, pp48-50](https://content.u-blox.com/sites/default/files/ZED-F9P_IntegrationManual_UBX-18010802.pdf)

UART1 TXD/RXD use module pins 42/43. I2C SDA/SCL use pins 44/45. D_SEL open or high enables UART1 and I2C together. D_SEL low reallocates those four contacts to SPI. The catalog includes two coexisting transport profiles. Their common receiver output and joint bandwidth remain an engineering constraint. UART2 requires another host interface for operations including firmware upgrades and backup modes. [Datasheet, pp12 and 19](https://content.u-blox.com/sites/default/files/ZED-F9P-04B_DataSheet_UBX-21044850.pdf)

VCC operates from 2.7 to 3.6 V. Table 16 gives indicative all-constellation tracking, acquisition and acquisition-peak currents of 85, 90 and 130 mA at 25 °C. These are application-dependent indicative values. Guaranteed maximum supply demand and power-on inrush magnitude/duration remain unknown. Output logic levels are characterized at 2 mA. [Datasheet, pp14-15 Tables 15-16](https://content.u-blox.com/sites/default/files/ZED-F9P-04B_DataSheet_UBX-21044850.pdf)

## Unicore UM982 and UM982C

UM982 PN 2310415000002 is indexed from the Chinese R1.12 user manual. UM982C is indexed from its Chinese R1.1 user manual with installed hardware and firmware revision pending. Both manuals publish 20 Hz positioning/heading and 20 Hz raw observations. The hardware manuals leave per-UART message configuration, baud selection and delivered-message timing unresolved. Each of the three LVTTL UART interfaces has a candidate profile. [UM982 manual, printed pp5-7](https://www.unicorecomm.com/assets/upload/file/UM982_User%20Manual_CH_R1.12.pdf), [UM982C manual, printed pp5-7](https://www.unicorecomm.com/assets/upload/file/UM982C_User%20Manual_CH_R1.1.pdf)

Both modules require 3.0–3.6 V including ripple, with 50 mV maximum peak-to-peak ripple. Their operating tables give 180 mA typical and 300 mA maximum at 3.3 V. The manuals separately warn about power-on capacitor inrush and leave its magnitude/duration unspecified. Typical 600 mW power uses dual-antenna 10 Hz PVT plus 10 Hz RTK plus 10 Hz heading. Module supply and external antenna bias have separate design requirements. [UM982 manual, printed p14 Tables 2-3/2-4 and pp17-19](https://www.unicorecomm.com/assets/upload/file/UM982_User%20Manual_CH_R1.12.pdf), [UM982C manual, printed pp12-13 Tables 2-3/2-4](https://www.unicorecomm.com/assets/upload/file/UM982C_User%20Manual_CH_R1.1.pdf)

The UM982 R1.12 manual marks I2C and CAN reserved and currently unsupported. It restricts SPI to specific firmware. UM982C R1.1 uses conditional hardware/firmware language in its overview and reserved/currently-unsupported language in its interface-table footnote. The equipment catalog preserves this inconsistency and exposes UART profiles. Exact hardware/firmware support is still required before adding I2C, SPI or CAN service offers. [UM982 manual, printed pp4 and 7](https://www.unicorecomm.com/assets/upload/file/UM982_User%20Manual_CH_R1.12.pdf), [UM982C manual, printed pp3 and 7-8](https://www.unicorecomm.com/assets/upload/file/UM982C_User%20Manual_CH_R1.1.pdf)

The manufacturer UM982 evaluation-board manual separately publishes VIN 3.2–5 V. Its onboard regulators and antenna feed change the assembly power budget. The reviewed manual supplies no complete evaluation-board current rating. [Evaluation-board manual, printed pp6-8](https://www.unicorecomm.com/assets/upload/file/UM982eb_User_Manual_CH_R1_2.pdf)

## UFC coverage inputs

- Bind bare-module UART interfaces to controller logic thresholds, shared reference, protection and connector wiring.
- Select and qualify the complete navigation, heading, corrections and raw-observation message schedule for each installed firmware.
- Record delivered message rate, latency and data age with simultaneous traffic enabled.
- Budget module operating maximum where published, startup inrush, carrier regulators and both active antennas separately.
- Retain exact hardware/firmware identity and test evidence with the UFC coverage decision.
