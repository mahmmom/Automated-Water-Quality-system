"""Rule-based water quality monitoring for sensor readings."""

import argparse
from dataclasses import asdict, dataclass
import json
import math
from typing import List, Optional


@dataclass
class SensorReadings:
    ph: Optional[float]
    turbidity_ntu: Optional[float]
    tds_mg_l: Optional[float]


@dataclass
class Assessment:
    status: str
    stop_distribution: bool
    flags: List[str]
    treatment_advice: List[str]
    limitations: List[str]

    def to_dict(self):
        return asdict(self)


LIMITATIONS = [
    "These sensor checks do not test for bacteria, viruses, or other contaminants.",
    "A passing result does not establish that water is safe to drink; use approved "
    "testing and local public-health guidance.",
]


def assess_water(readings: SensorReadings) -> Assessment:
    """Assess available readings; missing or invalid safety data fails closed."""
    values = {
        "pH": readings.ph,
        "turbidity": readings.turbidity_ntu,
        "TDS": readings.tds_mg_l,
    }
    flags = []
    treatment_advice = []
    stop_distribution = False

    for name, value in values.items():
        if (
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not math.isfinite(value)
            or (name == "pH" and not 0 <= value <= 14)
            or (name != "pH" and value < 0)
        ):
            flags.append(f"{name} reading is missing or invalid.")
            stop_distribution = True

    if stop_distribution:
        treatment_advice.append(
            "Restore or verify the missing sensor readings before considering "
            "distribution; do not infer safety from incomplete data."
        )
        return Assessment(
            status="unsafe",
            stop_distribution=True,
            flags=flags,
            treatment_advice=treatment_advice,
            limitations=LIMITATIONS,
        )

    if readings.ph < 6.5 or readings.ph > 8.5:
        flags.append("pH is outside the monitored range of 6.5–8.5.")
        treatment_advice.append(
            "Hold distribution and have a qualified water-treatment operator "
            "investigate and correct pH using a validated process, then retest."
        )
        stop_distribution = True

    if readings.turbidity_ntu > 1:
        flags.append("Turbidity exceeds the monitored target of 1 NTU.")
        if readings.turbidity_ntu <= 5:
            treatment_advice.append(
                "Keep water out of distribution. Settling and suitable filtration "
                "may reduce suspended particles; apply an approved disinfection "
                "step where required and retest before use."
            )
        else:
            treatment_advice.append(
                "Keep water out of distribution and seek qualified treatment "
                "support; substantial turbidity needs validated treatment and "
                "retesting."
            )
        stop_distribution = True

    if readings.tds_mg_l > 500:
        flags.append("TDS exceeds the 500 mg/L aesthetic screening level.")
        treatment_advice.append(
            "Confirm the result and identify dissolved constituents. Reverse "
            "osmosis can reduce many dissolved solids, but treatment must match "
            "the contaminant and be followed by testing."
        )

    if stop_distribution:
        status = "unsafe"
    elif flags:
        status = "caution"
    else:
        status = "within_monitored_limits"

    return Assessment(
        status=status,
        stop_distribution=stop_distribution,
        flags=flags,
        treatment_advice=treatment_advice,
        limitations=LIMITATIONS,
    )


def main():
    parser = argparse.ArgumentParser(
        description="Assess pH, turbidity, and TDS sensor readings."
    )
    parser.add_argument("--ph", type=float, required=True)
    parser.add_argument("--turbidity-ntu", type=float, required=True)
    parser.add_argument("--tds-mg-l", type=float, required=True)
    args = parser.parse_args()

    result = assess_water(
        SensorReadings(
            ph=args.ph,
            turbidity_ntu=args.turbidity_ntu,
            tds_mg_l=args.tds_mg_l,
        )
    )
    print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    main()
