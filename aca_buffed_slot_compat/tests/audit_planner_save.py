import argparse
import json
import math
import re
from pathlib import Path


NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)"
STATE_START = re.compile(r"^\t(\d+)=\{$")
VARIABLE = re.compile(rf"^\s*(zsgs_ip_[A-Za-z0-9_^]+)=({NUMBER})\s*$")


def brace_delta(line):
    in_quote = False
    escaped = False
    delta = 0
    for char in line:
        if escaped:
            escaped = False
            continue
        if char == "\\" and in_quote:
            escaped = True
        elif char == '"':
            in_quote = not in_quote
        elif not in_quote and char == "{":
            delta += 1
        elif not in_quote and char == "}":
            delta -= 1
    return delta


def parse_state(state_id, lines):
    text = "\n".join(lines)
    variables = {}
    for line in lines:
        match = VARIABLE.match(line)
        if match:
            variables[match.group(1)] = float(match.group(2))

    infra_match = re.search(
        rf"\n\s*infrastructure=\{{\s*\n\s*level=({NUMBER})", text
    )
    flags = set(re.findall(r"\n\s*(zsgs_ip_[A-Za-z0-9_]+)=\{", text))
    return {
        "id": state_id,
        "infra": float(infra_match.group(1)) if infra_match else 0.0,
        "variables": variables,
        "flags": flags,
    }


def parse_save(path):
    country_variables = {}
    states = []
    plan_mode = None
    in_states = False
    depth = 0
    state_id = None
    state_lines = []
    state_depth = None

    with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
        header = handle.readline().rstrip("\n")
        if header != "HOI4txt":
            raise ValueError(f"{path.name} is not a text HOI4 save")

        for line in handle:
            line = line.rstrip("\r\n")
            variable_match = VARIABLE.match(line)
            if variable_match:
                name = variable_match.group(1)
                if name.startswith("zsgs_ip_payback_to") or name in {
                    "zsgs_ip_assigned_civs",
                    "zsgs_ip_civ_speed",
                    "zsgs_ip_country_build_speed",
                    "zsgs_ip_energy_percent",
                    "zsgs_ip_energy_ratio",
                    "zsgs_ip_group_direct",
                    "zsgs_ip_group_to1",
                    "zsgs_ip_group_to2",
                    "zsgs_ip_group_to3",
                    "zsgs_ip_group_to4",
                    "zsgs_ip_group_to5",
                    "zsgs_ip_infra_speed",
                    "zsgs_ip_line_daily_output",
                    "zsgs_ip_mil_speed",
                    "zsgs_ip_projection_bonus",
                }:
                    country_variables[name] = float(variable_match.group(2))

            if "zsgs_ip_mode_civ={" in line:
                plan_mode = "civ"
            elif "zsgs_ip_mode_mil={" in line:
                plan_mode = "mil"

            if not in_states:
                if line == "states={":
                    in_states = True
                    depth = 1
                continue

            if state_id is None:
                match = STATE_START.match(line)
                if match and depth == 1:
                    state_id = int(match.group(1))
                    state_lines = [line]
                    state_depth = depth
            else:
                state_lines.append(line)

            depth += brace_delta(line)

            if state_id is not None and depth == state_depth:
                states.append(parse_state(state_id, state_lines))
                state_id = None
                state_lines = []
                state_depth = None

            if depth == 0:
                in_states = False

    return country_variables, states, plan_mode


def calculate_plan(state, country, kind):
    variables = state["variables"]
    slots = variables["zsgs_ip_projected_slots"]
    current_infra = state["infra"]
    cost = 10800.0 if kind == "civ" else 7200.0

    factory_modifier = country[f"zsgs_ip_{kind}_speed"]
    factory_modifier += variables["zsgs_ip_state_build_speed"]
    factory_modifier += variables[f"zsgs_ip_state_{kind}_speed"]
    factory_speed = max(0.01, 1.0 + factory_modifier)

    infra_modifier = country["zsgs_ip_infra_speed"]
    infra_modifier += variables["zsgs_ip_state_build_speed"]
    infra_modifier += variables["zsgs_ip_state_infra_speed"]
    infra_speed = max(0.01, 1.0 + infra_modifier)

    direct_per_factory = cost / factory_speed / (1.0 + 0.2 * current_infra)
    best_target = current_infra
    best_total = slots * direct_per_factory
    best_infra_time = 0.0
    accumulated_infra = 0.0

    for target in range(int(current_infra) + 1, 6):
        previous_level = target - 1
        accumulated_infra += 6000.0 / infra_speed / (1.0 + 0.2 * previous_level)
        factory_total = slots * cost / factory_speed / (1.0 + 0.2 * target)
        candidate = accumulated_infra + factory_total
        if candidate < best_total:
            best_target = float(target)
            best_total = candidate
            best_infra_time = accumulated_infra

    break_even = 0.0
    payback_work = 0.0
    if best_target != current_infra:
        improved_per_factory = cost / factory_speed / (1.0 + 0.2 * best_target)
        direct_elapsed_with_tolerance = 0.001
        infra_elapsed = best_infra_time
        while break_even < slots and direct_elapsed_with_tolerance < infra_elapsed:
            break_even += 1.0
            direct_elapsed_with_tolerance += direct_per_factory
            infra_elapsed += improved_per_factory
        payback_work = infra_elapsed

    return {
        "target": best_target,
        "full_work": best_total,
        "break_even_factories": break_even,
        "payback_work": payback_work,
        "factory_total_speed": factory_modifier,
        "infra_total_speed": infra_modifier,
    }


def close_enough(actual, expected, tolerance=0.02):
    return abs(actual - expected) <= tolerance


def construction_days(work, daily_output):
    if daily_output <= 0:
        return None
    return float(math.ceil(work / daily_output - 0.000001))


def audit(path):
    country, states, mode = parse_save(path)
    required_country = {
        "zsgs_ip_civ_speed",
        "zsgs_ip_infra_speed",
        "zsgs_ip_line_daily_output",
        "zsgs_ip_mil_speed",
    }
    missing_country = sorted(required_country - country.keys())
    if missing_country:
        raise ValueError(f"Missing country snapshots: {', '.join(missing_country)}")

    mismatches = []
    audited = 0
    groups = {"direct": 0, "to1": 0, "to2": 0, "to3": 0, "to4": 0, "to5": 0}
    payback_groups = {
        f"to{target}": {"factories": [], "days": []} for target in range(1, 6)
    }
    for state in states:
        variables = state["variables"]
        required_state = {
            "zsgs_ip_projected_slots",
            "zsgs_ip_state_build_speed",
            "zsgs_ip_state_civ_speed",
            "zsgs_ip_state_infra_speed",
            "zsgs_ip_state_mil_speed",
        }
        if not required_state.issubset(variables) or variables["zsgs_ip_projected_slots"] <= 0:
            continue
        audited += 1

        calculations = {}
        for kind in ("civ", "mil"):
            expected = calculate_plan(state, country, kind)
            calculations[kind] = expected
            comparisons = {
                "target": variables.get(f"zsgs_ip_{kind}_target"),
                "full_work": variables.get(f"zsgs_ip_{kind}_full_work"),
                "break_even_factories": variables.get(
                    f"zsgs_ip_{kind}_break_even_factories"
                ),
                "payback_work": variables.get(f"zsgs_ip_{kind}_payback_work"),
                "factory_total_speed": variables.get(f"zsgs_ip_{kind}_total_speed"),
                "infra_total_speed": variables.get("zsgs_ip_infra_total_speed"),
            }
            for field, actual in comparisons.items():
                if actual is None or not close_enough(actual, expected[field]):
                    mismatches.append(
                        {
                            "state": state["id"],
                            "plan": kind,
                            "field": field,
                            "saved": actual,
                            "recalculated": expected[field],
                        }
                    )

        selected_kind = mode if mode in {"civ", "mil"} else None
        if selected_kind:
            expected = calculations[selected_kind]
            target = int(expected["target"])
            current = int(state["infra"])
            group = "direct" if target == current else f"to{target}"
            groups[group] += 1

            daily_output = country["zsgs_ip_line_daily_output"]
            expected_payback_days = construction_days(
                expected["payback_work"], daily_output
            )
            expected_full_days = construction_days(expected["full_work"], daily_output)
            if group != "direct":
                payback_groups[group]["factories"].append(
                    expected["break_even_factories"]
                )
                if expected_payback_days is not None:
                    payback_groups[group]["days"].append(expected_payback_days)

            selected_comparisons = {
                "selected_target": (variables.get("zsgs_ip_selected_target"), target),
                "selected_full_work": (
                    variables.get("zsgs_ip_selected_full_work"),
                    expected["full_work"],
                ),
                "selected_break_even_factories": (
                    variables.get("zsgs_ip_selected_break_even_factories"),
                    expected["break_even_factories"],
                ),
                "selected_payback_work": (
                    variables.get("zsgs_ip_selected_payback_work"),
                    expected["payback_work"],
                ),
                "selected_full_plan_days": (
                    variables.get("zsgs_ip_selected_full_plan_days"),
                    expected_full_days,
                ),
                "selected_payback_days": (
                    variables.get("zsgs_ip_selected_payback_days"),
                    expected_payback_days,
                ),
            }
            for field, (actual, recalculated) in selected_comparisons.items():
                if recalculated is None:
                    continue
                if actual is None or not close_enough(actual, recalculated):
                    mismatches.append(
                        {
                            "state": state["id"],
                            "plan": selected_kind,
                            "field": field,
                            "saved": actual,
                            "recalculated": recalculated,
                        }
                    )

    group_mismatches = []
    if mode:
        for group, expected in groups.items():
            actual = country.get(f"zsgs_ip_group_{group}")
            if actual is None or not close_enough(actual, expected):
                group_mismatches.append(
                    {"group": group, "saved": actual, "recalculated": expected}
                )
        for target in range(1, 6):
            group = f"to{target}"
            values = payback_groups[group]
            if not values["factories"]:
                continue
            expected_values = {
                f"zsgs_ip_payback_to{target}_factory_min": min(values["factories"]),
                f"zsgs_ip_payback_to{target}_factory_max": max(values["factories"]),
            }
            if values["days"]:
                expected_values.update(
                    {
                        f"zsgs_ip_payback_to{target}_days_min": min(values["days"]),
                        f"zsgs_ip_payback_to{target}_days_max": max(values["days"]),
                    }
                )
            for name, expected in expected_values.items():
                actual = country.get(name)
                if actual is None or not close_enough(actual, expected):
                    group_mismatches.append(
                        {
                            "group": group,
                            "field": name,
                            "saved": actual,
                            "recalculated": expected,
                        }
                    )

    return {
        "save": path.name,
        "mode": mode,
        "audited_states": audited,
        "country_snapshot": country,
        "formula_mismatches": mismatches,
        "group_mismatches": group_mismatches,
        "status": "PASS" if not mismatches and not group_mismatches else "FAIL",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("saves", nargs="+", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()

    failed = False
    results = []
    for save in args.saves:
        result = audit(save)
        results.append(result)
        failed = failed or result["status"] != "PASS"

    if args.details:
        print(json.dumps(results, indent=2, ensure_ascii=True))
    else:
        for result in results:
            print(
                f"{result['save']}: {result['status']} "
                f"mode={result['mode']} states={result['audited_states']} "
                f"formula_mismatches={len(result['formula_mismatches'])} "
                f"group_mismatches={len(result['group_mismatches'])}"
            )
            for mismatch in result["formula_mismatches"][:10]:
                print("  " + json.dumps(mismatch, ensure_ascii=True))
            for mismatch in result["group_mismatches"]:
                print("  " + json.dumps(mismatch, ensure_ascii=True))

    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
