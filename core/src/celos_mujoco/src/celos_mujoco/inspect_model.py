"""Command-line inspection for official OpenArm V2 MuJoCo scenes."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from .mapping import load_joint_mapping, validate_joint_mapping
from .model import Scene, load_model, simulate_steps, summarize_model


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scene",
        choices=[scene.value for scene in Scene],
        default=Scene.PEDESTAL_POSITION.value,
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=0,
        help="Run this many headless simulation steps before reporting.",
    )
    parser.add_argument("--names", action="store_true", help="Print named objects.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the model inspector."""

    args = _parser().parse_args(argv)
    if args.steps < 0:
        raise SystemExit("--steps must be non-negative")

    if args.steps:
        model, _ = simulate_steps(args.scene, args.steps)
    else:
        model = load_model(args.scene)

    mapping = load_joint_mapping()
    validate_joint_mapping(mapping, model)
    summary = summarize_model(args.scene, model)
    summary["mapping"] = "valid"
    summary["simulated_steps"] = args.steps

    if args.json:
        print(json.dumps(summary, indent=2, sort_keys=True))
        return 0

    dimensions = summary["dimensions"]
    print(f"scene: {summary['scene']}")
    print(f"path: {summary['path']}")
    print(
        "dimensions: "
        + ", ".join(f"{name}={value}" for name, value in dimensions.items())
    )
    print(f"mapping: {summary['mapping']}")
    print(f"simulated_steps: {args.steps}")

    if args.names:
        for category, names in summary["names"].items():
            print(f"{category} ({len(names)}):")
            for name in names:
                print(f"  - {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
