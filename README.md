# Automated Water Quality System

This starter monitor evaluates pH, turbidity, and total dissolved solids (TDS)
sensor readings. Its rule-based assessment flags readings outside monitored
limits, signals when distribution should stop, and gives cautious guidance for
possible treatment. Sensor hardware can pass readings to `assess_water` through
the `SensorReadings` data class, or readings can be checked from the command
line:

```sh
python water_quality.py --ph 7.2 --turbidity-ntu 0.5 --tds-mg-l 250
```

The command prints a JSON assessment with `status`, `stop_distribution`,
`flags`, `treatment_advice`, and `limitations`. Missing or non-finite sensor
values fail closed and stop distribution.

The configured pH screening range is 6.5–8.5, the turbidity target is 1 NTU,
and TDS above 500 mg/L is reported as a caution. A high TDS result alone does
not automatically stop distribution because TDS is a screening measure, not a
specific contaminant or a complete health test. Turbidity above the target
stops distribution; treatment suggestions are not a substitute for validated
treatment and retesting.

This is a deterministic decision-support prototype, not an AI model or a
certified water-safety system. These readings do not test for pathogens or
many chemical contaminants, and a passing assessment cannot establish that
water is potable. Use calibrated sensors, laboratory testing, and local
public-health and water-treatment guidance before distributing or drinking
water.

Run tests with:

```sh
python -m unittest
```