"""Small checks for the economy decisions and pressure curve."""

from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
decisions = (root / "common/decisions/bed_economy.txt").read_text()
ideas = (root / "common/ideas/bed_crisis.txt").read_text()
effects = (root / "common/scripted_effects/bed_economy_effects.txt").read_text()
actions = (root / "common/on_actions/bed_weekly.txt").read_text()
events = (root / "events/bed_economy.txt").read_text()

policies = ("bed_lower_rates", "bed_stimulus", "bed_raise_rates", "bed_austerity")
for policy in policies:
    idea = f"{policy}_idea"
    assert f"{policy} = {{" in decisions
    assert f"{idea} = {{" in ideas
    assert f"add_timed_idea = {{ idea = {idea} days = 90 }}" in decisions
    assert f"remove_ideas = {idea}" in decisions
    momentum = 1 if policy in ("bed_lower_rates", "bed_stimulus") else -1
    assert f"add_timed_idea = {{ idea = {idea} days = 90 }}\n\t\t\tadd_to_variable = {{ bed_momentum = {momentum} }}" in decisions
    if momentum > 0:
        assert f"add_timed_idea = {{ idea = {idea} days = 90 }}\n\t\t\tadd_to_variable = {{ bed_momentum = 1 }}\n\t\t\tbed_update_momentum = yes\n\t\t\tbed_apply_growth_pressure = yes" in decisions
    if momentum < 0:
        assert f"add_timed_idea = {{ idea = {idea} days = 90 }}\n\t\t\tadd_to_variable = {{ bed_momentum = -1 }}\n\t\t\tadd_to_variable = {{ bed_inflation = -5 }}" in decisions

assert decisions.count("days_re_enable = 0") == 6
assert decisions.count("bed_initialize_pressure = yes") == 6
assert "bed_initialize_pressure = yes" in actions
assert "set_variable = { bed_pressure = 25 }" in effects
assert "set_variable = { bed_momentum = 0 }" in effects
assert "set_variable = { bed_inflation = 0 }" in effects
assert "set_variable = { bed_economy_months = 0 }" in effects
assert "set_variable = { bed_economy_year_months = 0 }" in effects
assert "has_war = yes" in effects and "has_stability < 0.5" in effects
assert "set_variable = { bed_pressure_target = 25 }" in effects
for stage, increase in enumerate((5, 5, 15, 10, 10, 10, 10)):
    assert f"check_variable = {{ bed_momentum > {stage} }} }} add_to_variable = {{ bed_pressure_target = {increase} }}" in effects
assert "bed_pressure_change = { value = bed_momentum multiply = 5 }" in effects
assert "add_to_variable = { bed_pressure_target = bed_inflation }" in effects
assert "subtract_from_variable = { bed_pressure_target = bed_pressure_relief }" in effects
assert "set_variable = { bed_pressure_relief = 0 }" in effects
assert decisions.count("add_to_variable = { bed_pressure_relief = 5 }") == 2
assert decisions.count("clamp_variable = { var = bed_pressure_relief max = 20 }") == 2
assert "bed_update_pressure_idea = yes" in actions
assert "clamp_variable = { var = bed_momentum min = 0 max = 7 }" in effects
for level in range(1, 8):
    assert f"bed_momentum_{level} = {{" in ideas
    assert f"remove_ideas = bed_momentum_{level}" in effects
    assert f"add_ideas = bed_momentum_{level}" in effects
assert "bed_pressure_high = {" in ideas and "bed_pressure_severe = {" in ideas
assert "bed_deflation = {" in ideas
assert "political_power_gain = -0.10 consumer_goods_factor = 0.05 production_speed_buildings_factor = -0.05" in ideas
assert "bed_emergency_austerity = {" in decisions
assert "bed_tax_relief = {" in decisions
assert "bed_pressure = -30" in decisions
assert "bed_pressure = -20" in decisions
assert "bed_pressure = -35" in (root / "events/bed_economy.txt").read_text()
assert "bed_economy_months > 2" in actions
weights = re.findall(r"^\s*(\d+) = \{(?: country_event = \{ id = bed\.[234] \})? \}", actions, re.M)
assert list(map(int, weights)) == [10, 50, 20, 20]
for event_id, inflation in ((2, -5), (3, 3), (4, 10)):
    assert f"id = bed.{event_id}" in events
    assert f"add_to_variable = {{ bed_inflation = {inflation} }}" in events
assert "add_timed_idea = { idea = bed_deflation days = 90 }" in events
assert "add_to_variable = { bed_pressure = 15 }" in events
assert "bed_economy_year_months > 11" in actions
assert "check_variable = { bed_momentum > 2 }" in actions
assert "country_event = { id = bed.5 }" in actions
assert "id = bed.5" in events
assert "add_timed_idea = { idea = bed_economic_boom days = 360 }" in events
assert "bed_economic_boom = {" in ideas
assert "production_speed_buildings_factor = 0.10 industrial_capacity_factory = 0.10 industrial_capacity_dockyard = 0.05" in ideas
assert "set_variable = { bed_pressure_rise = 0.25 }" in actions
for stage, increase in enumerate((0.25, 0.15, 0.15, 0.05, 0.05), start=2):
    assert f"check_variable = {{ bed_momentum > {stage} }} }} add_to_variable = {{ bed_pressure_rise = {increase} }}" in actions
assert "multiply_variable = { bed_pressure_change = bed_pressure_rise }" in actions


def target(momentum, war=False, low_stability=False, inflation=0):
    stage_pressure = (0, 5, 10, 25, 35, 45, 55, 65)[momentum]
    return min(100, 25 + stage_pressure + 30 * war + 30 * low_stability + inflation)


assert [target(n) for n in range(8)] == [25, 30, 35, 50, 60, 70, 80, 90]
assert target(0, war=True) == 55
assert target(0, war=True, low_stability=True) == 85
assert target(0, inflation=13) == 38
pressure = 25
for stage in (1, 2):
    pressure += stage * 5
    assert pressure < 50
pressure += 3 * 5
assert pressure >= 50  # Growth alone first applies the industrial penalty at stage 3.
assert "bed_pressure_change = 0.25" in actions
rates = [0.25] * 3
for increase in (0.25, 0.15, 0.15, 0.05, 0.05):
    rates.append(round(rates[-1] + increase, 2))
assert rates == [0.25, 0.25, 0.25, 0.50, 0.65, 0.80, 0.85, 0.90]
pressure = 25
for _ in range(7):
    pressure += (target(0, war=True) - pressure) * 0.25
assert pressure >= 50  # War causes an industrial penalty without a decision.
pressure = 25
for _ in range(9):
    pressure += (target(0, war=True, low_stability=True) - pressure) * 0.25
assert pressure > 80  # Prolonged war and low stability can cause a crisis without a decision.

for path in [*root.glob("common/**/*.txt"), *root.glob("events/*.txt")]:
    depth = 0
    for line in path.read_text().splitlines():
        line = re.sub(r'"(?:\\.|[^"\\])*"', '""', line.split("#", 1)[0])
        depth += line.count("{") - line.count("}")
        assert depth >= 0, path
    assert depth == 0, path

for path in root.glob("localisation/*/*.yml"):
    assert path.read_bytes().startswith(b"\xef\xbb\xbf"), path

print("Economic decisions and script files checked")
