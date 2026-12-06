#!/usr/bin/env python3
"""Deterministic scale-model and print-bed dimension audit."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Range:
    low: float
    high: float


def named_value(text: str) -> tuple[str, float]:
    try:
        name, value = text.split("=", 1)
        value = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected NAME=NUMBER") from exc
    if not name or value <= 0:
        raise argparse.ArgumentTypeError("name must be non-empty and value must be positive")
    return name, value


def named_range(text: str) -> tuple[str, Range]:
    try:
        name, values = text.split("=", 1)
        low, high = (float(value) for value in values.split(":", 1))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected NAME=MIN:MAX") from exc
    if not name or low <= 0 or high < low:
        raise argparse.ArgumentTypeError("range must be positive and MAX must be at least MIN")
    return name, Range(low, high)


def part_value(text: str) -> tuple[str, tuple[float, float, float]]:
    try:
        name, values = text.split("=", 1)
        size = tuple(float(value) for value in values.lower().split("x"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected NAME=WIDTHxDEPTHxHEIGHT") from exc
    if not name or len(size) != 3 or any(value <= 0 for value in size):
        raise argparse.ArgumentTypeError("part dimensions must contain three positive values")
    return name, size


def bed_value(text: str) -> tuple[float, float]:
    try:
        size = tuple(float(value) for value in text.lower().split("x"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected WIDTHxDEPTH") from exc
    if len(size) != 2 or any(value <= 0 for value in size):
        raise argparse.ArgumentTypeError("bed dimensions must contain two positive values")
    return size


def range_result(value: float, reference: Range | None) -> tuple[str, float | None]:
    if reference is None:
        return "unrated", None
    if value < reference.low:
        return "below", (reference.low - value) / reference.low * 100
    if value > reference.high:
        return "above", (value - reference.high) / reference.high * 100
    return "within", 0.0


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert model dimensions to full size and check references/print-bed fit."
    )
    parser.add_argument("--scale", required=True, type=float,
                        help="scale denominator, e.g. 64 for 1:64")
    parser.add_argument("--dimension", action="append", default=[], type=named_value,
                        metavar="NAME=MODEL_MM", help="repeat for each model dimension")
    parser.add_argument("--reference", action="append", default=[], type=named_range,
                        metavar="NAME=MIN:MAX",
                        help="full-size range in metres; use square metres for NAME=area")
    parser.add_argument("--area-from", default="width,depth", metavar="WIDTH_NAME,DEPTH_NAME",
                        help="dimension names used to calculate full-size footprint area")
    parser.add_argument("--part", action="append", default=[], type=part_value,
                        metavar="NAME=WIDTHxDEPTHxHEIGHT", help="repeat for printable parts in mm")
    parser.add_argument("--bed", type=bed_value, metavar="WIDTHxDEPTH",
                        help="printer bed in mm; 90-degree rotation is considered")
    parser.add_argument("--margin", type=float, default=5.0,
                        help="recommended clear margin at every bed edge in mm (default: 5)")
    parser.add_argument("--json", action="store_true", help="write JSON instead of a table")
    args = parser.parse_args()

    if args.scale <= 0 or args.margin < 0:
        parser.error("scale must be positive and margin cannot be negative")
    dimensions = dict(args.dimension)
    references = dict(args.reference)
    if not dimensions and not args.part:
        parser.error("provide at least one --dimension or --part")

    rows = []
    for name, model_mm in dimensions.items():
        full_size = model_mm * args.scale / 1000
        verdict, deviation = range_result(full_size, references.get(name))
        rows.append({"name": name, "model_mm": model_mm, "full_size_m": full_size,
                     "reference": references.get(name), "verdict": verdict,
                     "deviation_percent": deviation})

    area_names = [name.strip() for name in args.area_from.split(",")]
    if len(area_names) != 2:
        parser.error("--area-from must contain two comma-separated dimension names")
    if all(name in dimensions for name in area_names):
        area = math.prod(dimensions[name] * args.scale / 1000 for name in area_names)
        verdict, deviation = range_result(area, references.get("area"))
        rows.append({"name": "area", "model_mm": None, "full_size_m2": area,
                     "reference": references.get("area"), "verdict": verdict,
                     "deviation_percent": deviation})

    parts = []
    for name, size in args.part:
        fits = None
        fits_with_margin = None
        if args.bed:
            w, d, _ = size
            bw, bd = args.bed
            fits = (w <= bw and d <= bd) or (w <= bd and d <= bw)
            usable_w, usable_d = bw - 2 * args.margin, bd - 2 * args.margin
            fits_with_margin = ((w <= usable_w and d <= usable_d) or
                                (w <= usable_d and d <= usable_w))
        parts.append({"name": name, "size_mm": size, "fits_bed": fits,
                      "fits_with_margin": fits_with_margin})

    checked = [row["verdict"] for row in rows if row["verdict"] != "unrated"]
    overall = ("review" if any(value in {"below", "above"} for value in checked)
               else "plausible" if checked else "unrated")
    if any(part["fits_bed"] is False or part["fits_with_margin"] is False for part in parts):
        overall = "review"
    result = {"scale": f"1:{args.scale:g}", "overall": overall,
              "dimensions": rows, "bed_mm": args.bed, "margin_mm": args.margin,
              "parts": parts}

    if args.json:
        def encode(item):
            if isinstance(item, Range):
                return {"min": item.low, "max": item.high}
            raise TypeError
        print(json.dumps(result, indent=2, default=encode))
        return

    print(f"Scale audit {result['scale']} — {overall.upper()}")
    print("name\tmodel mm\tfull size\treference\tresult")
    for row in rows:
        value = row.get("full_size_m", row.get("full_size_m2"))
        unit = "m" if "full_size_m" in row else "m²"
        reference = row["reference"]
        ref_text = "—" if reference is None else f"{reference.low:g}–{reference.high:g} {unit}"
        model_text = "—" if row["model_mm"] is None else f"{row['model_mm']:g}"
        print(f"{row['name']}\t{model_text}\t{value:.3f} {unit}\t{ref_text}\t{row['verdict']}")
    for part in parts:
        size = "×".join(f"{value:g}" for value in part["size_mm"])
        bed_result = "not checked"
        if args.bed:
            bed_result = "fits with margin" if part["fits_with_margin"] else (
                "fits, margin too small" if part["fits_bed"] else "does not fit")
        print(f"part {part['name']}\t{size} mm\t{bed_result}")


if __name__ == "__main__":
    main()
