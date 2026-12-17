from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
upstream = Path("/home/firecomputer/.local/share/Steam/steamapps/workshop/content/394360/3789876653")
text = (root / "common/scripted_effects/zsgs_industrial_planner_effects.txt").read_text()
counter = text.split("zsgs_ip_count_free_factory_slots = {", 1)[1].split(
    "\nzsgs_ip_capture_current_slots = {", 1
)[0]

thresholds = [int(n) for n in re.findall(r"industrial_complex size > (\d+) include_locked = no", counter)]
counts = [int(n) for n in re.findall(r"set_variable = \{ zsgs_ip_counted_slots = (\d+) \}", counter)]
assert sorted(thresholds) == list(range(600))
assert sorted(counts) == [0] + list(range(601))  # Extra zero clamps tracked construction.
assert counter.count("subtract_from_variable = { zsgs_ip_counted_slots = zsgs_ip_tracked_factory_outstanding }") == 1
assert counter.count("zsgs_ip_reconcile_tracked_construction = yes") == 1

lines = [line.strip() for line in counter.splitlines()]


def parse(index):
    line = lines[index]
    if line.startswith("set_variable = { zsgs_ip_counted_slots = "):
        return int(re.search(r"= (\d+) }", line).group(1)), index + 1
    assert line == "if = {"
    threshold = int(re.search(r"size > (\d+)", lines[index + 1]).group(1))
    yes, index = parse(index + 2)
    assert lines[index:index + 2] == ["}", "else = {"]
    no, index = parse(index + 2)
    assert lines[index] == "}"
    return (threshold, yes, no), index + 1


def evaluate(node, slots):
    if isinstance(node, int):
        return node
    threshold, yes, no = node
    return evaluate(yes if slots > threshold else no, slots)


tree, _ = parse(lines.index("if = {"))
assert all(evaluate(tree, slots) == min(slots, 600) for slots in range(651))

# Mixed arms factories repay infrastructure routes; this block is the only other
# change to the upstream effects file.
route_marker = "\t\t\t# Mixed civilian-mode arms factories also repay an infrastructure route.\n"
route_end = "\t\t\tsubtract_from_variable = { zsgs_ip_tracked_mil_outstanding = zsgs_ip_completed_tracked_mils }"
head, tail = text.split(route_marker, 1)
route_block, tail = tail.split(route_end, 1)
assert "zsgs_ip_completed_route_mils" in route_block
unpatched = head + route_end + tail

source = upstream / "common/scripted_effects/zsgs_industrial_planner_effects.txt"
if source.exists():
    original = source.read_text()
    assert unpatched.split("zsgs_ip_count_free_factory_slots = {", 1)[0] == original.split("zsgs_ip_count_free_factory_slots = {", 1)[0]
    assert unpatched.split("\nzsgs_ip_capture_current_slots = {", 1)[1] == original.split("\nzsgs_ip_capture_current_slots = {", 1)[1]

print("ACA slot counter: 0–600 slots and upstream code verified")

# Mixed construction.
auto = (root / "common/scripted_effects/zsgs_industrial_planner_auto_effects.txt").read_text()
chooser = auto.split("zsgs_ip_choose_auto_factory_type = {", 1)[1].split("\nzsgs_ip_execute_automatic_package = {", 1)[0]
assert "less_than_or_equals" in chooser
assert chooser.count("free_building_slots = { building = arms_factory size > 0 include_locked = no }") == 2
assert chooser.count("free_building_slots = { building = industrial_complex size > 0 include_locked = no }") == 1
execute = auto.split("\nzsgs_ip_execute_automatic_package = {", 1)[1].split("\nzsgs_ip_queue_one_best_auto_candidate = {", 1)[0]
assert "zsgs_ip_choose_auto_factory_type = yes" in execute
assert "free_building_slots = { building = industrial_complex" not in execute
assert "add_to_variable = { zsgs_ip_auto_current_mode_tracked_buildings = zsgs_ip_auto_tracked_mil_buildings }" in auto
triggers = (root / "common/scripted_triggers/zsgs_industrial_planner_triggers.txt").read_text()
civ_open = triggers.split("zsgs_ip_mode_civ }", 1)[1].split("AND = {", 1)[0]
assert "zsgs_ip_tracked_mil_outstanding" in civ_open


def pick(ratio, civ, mil):
    return "mil" if (mil + 1) * 100 <= ratio * (civ + mil + 1) else "civ"


for ratio in (0, 25, 50, 75, 100):
    civ = mil = 0
    for _ in range(40):
        if pick(ratio, civ, mil) == "mil":
            mil += 1
        else:
            civ += 1
        assert mil * 100 <= ratio * (civ + mil)  # Never overshoots the target share.
    assert abs(mil / 40 * 100 - ratio) <= 2.5, (ratio, mil)

decisions = (root / "common/decisions/zsgs_industrial_planner_decisions.txt").read_text()
for ratio in (0, 25, 50, 75, 100):
    assert f"zsgs_ip_auto_mix_mil_{ratio} = {{" in decisions
    assert f"set_variable = {{ zsgs_ip_mix_mil_ratio = {ratio} }}" in decisions

print("Mixed construction: chooser, ratio rule, and decisions verified")


def entries(path):
    return dict(re.findall(r'^ ([^ :]+): "(.*)"$', path.read_text(encoding="utf-8-sig"), re.M))


def macros(s):
    return sorted(re.findall(r"\[[^]]+\]|\$[^$]+\$|§[A-Za-z!]", s))


english = entries(root / "localisation/english/zsgs_industrial_planner_l_english.yml")
for language in ("korean", "simp_chinese"):
    path = root / f"localisation/{language}/zsgs_industrial_planner_l_{language}.yml"
    assert path.read_bytes().startswith(b"\xef\xbb\xbf")
    translated = entries(path)
    assert english.keys() == translated.keys(), language
    if language != "korean":
        continue  # Upstream Chinese text already differs in some macros.
    for key, value in english.items():
        assert macros(value) == macros(translated[key]), (language, key)
        prose = re.sub(r"\[[^]]+\]|\$[^$]+\$|§[A-Za-z!]", "", translated[key]).replace("ACA", "")
        assert not re.search(r"[A-Za-z]{3}", prose), key

print("Localization: keys and dynamic tokens verified")
