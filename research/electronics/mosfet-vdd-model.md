# ROA — MOSFET VDD reference model

Date: 2026-11-27
Research context: Ring of Alefbet
Mode: ideal electrical analogy; not a measured result.

## Assumptions

- VDD = 1 V.
- Drain load resistor RD = 1 kΩ.
- NMOS source connected to ground; drain connected to VDD through RD.
- NMOS is on, with negligible drain-source on-resistance compared with RD.
- Gate is insulated and DC gate leakage is neglected.

## Calculated values

ID ≈ VDD / RD = 1 V / 1000 Ω = 1 mA.
IG = 0 mA in the ideal steady-state model.

The shell corresponds to the drain-source current path and the core corresponds to the insulated gate in this analogy. This mapping does not establish physical current in software or Git. A real MOSFET has finite on-resistance, leakage, and transient capacitive gate current.

Digital Verilog can represent switching behavior but does not independently calculate physical current. An analog SPICE or Verilog-AMS model with specified transistor parameters and gate voltage is required for an analog simulation; an instrument is required for a physical measurement.

| Claim | Status |
|---|---|
| Ideal drain-current calculation ≈ 1 mA | T |
| Ideal steady-state gate-current model = 0 mA | T |
| Actual analog simulation | U |
| Physical direct measurement | U |

No Lean proof or certificate claim follows from this analogy.
