#!/usr/bin/env python3
"""Check Clausewitz structure, script APIs and mod references without running 1936–1945."""
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAME = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / ".local/share/Steam/steamapps/common/Hearts of Iron IV"
TOKEN = re.compile(r'\s+|\#[^\n]*|"(?:\\.|[^"\\])*"|[{}]|[<>!=]=?|[^\s{}=<>!"#]+')


@dataclass
class Entry:
    key: str
    op: str = ""
    value: object = None


def parse(text):
    tokens = []
    position = 0
    text = text.lstrip("\ufeff")
    for match in TOKEN.finditer(text):
        if match.start() != position:
            raise ValueError(f"invalid token at character {position}")
        position = match.end()
        token = match.group()
        if not token.isspace() and not token.startswith("#"):
            tokens.append(token)
    if position != len(text):
        raise ValueError(f"unterminated string at character {position}")
    index = 0

    def block(nested=False):
        nonlocal index
        entries = []
        while index < len(tokens):
            key = tokens[index]
            index += 1
            if key == "}":
                if nested:
                    return entries
                raise ValueError("unexpected closing brace")
            if key in ("{", "=", "<", ">", "!=", "<=", ">="):
                raise ValueError(f"expected key, found {key}")
            if index < len(tokens) and tokens[index] in ("=", "<", ">", "!=", "<=", ">="):
                op = tokens[index]
                index += 1
                if index == len(tokens) or tokens[index] == "}":
                    raise ValueError(f"missing value for {key}")
                value = tokens[index]
                index += 1
                if value == "{":
                    value = block(True)
                entries.append(Entry(key.strip('"'), op, value))
            else:
                entries.append(Entry(key.strip('"')))
        if nested:
            raise ValueError("unclosed block")
        return entries

    return block()


def walk(entries):
    for entry in entries:
        yield entry
        if isinstance(entry.value, list):
            yield from walk(entry.value)


def values(entries, key):
    return [entry.value for entry in entries if entry.key == key]


def value(entries, key):
    found = values(entries, key)
    assert len(found) == 1, f"expected exactly one {key}, found {len(found)}"
    return found[0]


def self_test():
    sample = parse('\ufeffa = { b = "quoted } # text" # comment {\n x > 1 x = 2 list = { foo bar } }')
    assert len(sample) == 1 and len(sample[0].value) == 4
    assert values(sample[0].value, "x") == ["1", "2"]
    assert value(sample[0].value, "b") == '"quoted } # text"'
    for broken in ['a = {', 'a = "unfinished', 'a = }', '}', 'a =']:
        try:
            parse(broken)
        except ValueError:
            pass
        else:
            raise AssertionError(f"parser accepted malformed script: {broken}")


def main():
    self_test()
    documents = {}
    for folder in ("common", "events", "interface", "tests"):
        for path in (ROOT / folder).rglob("*"):
            if path.suffix in (".txt", ".gfx"):
                documents[path] = parse(path.read_text(encoding="utf-8-sig"))
    assert documents, "no mod scripts"
    effects, triggers, decisions, ideas, dynamic_modifiers, technologies, events, sprites = ({}, {}, {}, {}, {}, {}, {}, {})
    focuses, focus_trees, categories = {}, {}, {}
    for path, entries in documents.items():
        relative = str(path.relative_to(ROOT))
        if relative.startswith("common/scripted_effects/"):
            target = effects
        elif relative.startswith("common/scripted_triggers/"):
            target = triggers
        elif relative.startswith("common/decisions/categories/"):
            target = categories
        elif relative.startswith("common/national_focus/"):
            for entry in entries:
                if entry.key == "shared_focus":
                    identifier = value(entry.value, "id")
                    assert identifier not in focuses, f"duplicate focus {identifier}"
                    focuses[identifier] = entry.value
                elif entry.key == "focus_tree":
                    focus_trees[value(entry.value, "id")] = entry.value
            continue
        elif relative.startswith("common/decisions/"):
            target = decisions
            entries = [child for category in entries for child in category.value]
        elif relative.startswith("common/ideas/"):
            target = ideas
            entries = [idea for container in entries for group in container.value for idea in group.value]
        elif relative.startswith("common/dynamic_modifiers/"):
            target = dynamic_modifiers
        elif relative.startswith("common/technologies/"):
            target = technologies
            entries = [entry for container in entries for entry in container.value]
        elif relative.startswith("events/"):
            for event in entries:
                if event.key == "country_event":
                    identifier = value(event.value, "id")
                    assert identifier not in events, f"duplicate event {identifier}"
                    events[identifier] = event.value
            continue
        elif relative.startswith("interface/"):
            for entry in walk(entries):
                if entry.key.lower() == "spritetype":
                    identifier = value(entry.value, "name").strip('"')
                    assert identifier not in sprites, f"duplicate sprite {identifier}"
                    sprites[identifier] = entry.value
            continue
        else:
            continue
        for entry in entries:
            assert entry.key not in target, f"duplicate definition {entry.key} in {relative}"
            target[entry.key] = entry.value

    localization = {}
    for language in ("english", "korean"):
        files = list((ROOT / "localisation" / language).glob("*.yml"))
        assert files, f"missing {language} localization"
        localization[language] = set()
        for path in files:
            raw = path.read_bytes()
            assert raw.startswith(b"\xef\xbb\xbf"), f"missing UTF-8 BOM: {path}"
            lines = raw.decode("utf-8-sig").splitlines()
            assert lines[0] == f"l_{language}:"
            for line in lines[1:]:
                match = re.fullmatch(r'\s+([\w.]+):0 "(?:[^"\\]|\\.)*"', line)
                assert match, f"invalid localization: {path}: {line}"
                key = match[1]
                assert key not in localization[language], f"duplicate loc {language}:{key}"
                localization[language].add(key)
        required = set(decisions) | set(technologies) | set(ideas) | set(dynamic_modifiers) | set(focuses) | set(categories)
        required |= {identifier + "_desc" for identifier in decisions.keys() | technologies.keys() | focuses.keys()}
        required |= {"b45_faction_name", "b45_military_burden_category_desc", "b45_postwar_desc", "b45_military_burden_desc"}
        for entries in events.values():
            for entry in walk(entries):
                if entry.key in ("title", "desc", "name") and isinstance(entry.value, str) and entry.value.startswith("b45."):
                    required.add(entry.value)
        assert required <= localization[language], f"missing {language} loc: {sorted(required - localization[language])}"

    # Phase 4: repeating AI diplomacy decision cycle (no focus tree, national trees untouched).
    assert not (ROOT / "common/national_focus").exists(), "diplomacy is a decision bundle, not a focus tree"
    assert not any(e.key == "load_focus_tree" for entries in documents.values() for e in walk(entries)), "national focus trees must not be replaced"
    diplomacy = {k: decisions[k] for k in decisions if k in {
        "b45_new_world_order", "b45_superpower_status", "b45_loss_of_hegemony", "b45_independent_course", "b45_seek_protector",
        "b45_status_quo", "b45_political_upheaval", "b45_political_continuity", "b45_adopt_democracy_course",
        "b45_adopt_communism_course", "b45_adopt_fascism_course", "b45_adopt_neutrality_course", "b45_preventive_war",
        "b45_regime_subversion", "b45_peaceful_coexistence", "b45_cycle_end"}}
    assert len(diplomacy) == 16, f"expected 16 diplomacy decisions, found {sorted(diplomacy)}"
    for identifier, entries in diplomacy.items():
        assert any(e.key == "b45_diplomacy_decision_user" for e in value(entries, "visible")), f"{identifier} not AI-gated"
        assert any(e.key == "set_country_flag" and isinstance(e.value, list) and value(e.value, "flag") == "b45_dip_step_cooldown"
                   for e in value(entries, "complete_effect")), f"{identifier} lacks step pause"
    user = triggers["b45_diplomacy_decision_user"]
    assert any(e.key == "is_ai" and e.value == "yes" for e in walk(user))
    major_gate = lambda identifier: any(e.key == "is_major" for e in walk(value(diplomacy[identifier], "available")))
    assert major_gate("b45_superpower_status") and major_gate("b45_seek_protector")
    assert not any(e.key in ("num_of_factories", "num_of_civilian_factories") for d in diplomacy.values() for e in walk(value(d, "available"))), "factory-count great-power test"
    cycle = value(diplomacy["b45_cycle_end"], "complete_effect")
    assert any(e.key == "country_event" and value(e.value, "id") == "b45.22" for e in cycle)
    stage_flags = {e.value for d in diplomacy.values() for e in walk(value(d, "complete_effect")) if e.key == "set_country_flag" and isinstance(e.value, str)}
    cleared = {e.value for e in walk(effects["b45_reset_diplomacy_cycle_effect"]) if e.key == "clr_country_flag"}
    assert stage_flags <= cleared, f"reset leaves stage flags set: {sorted(stage_flags - cleared)}"

    assert len(technologies) == 88
    for branch in ("industry", "electronics", "infantry", "support", "armor", "artillery", "air", "naval"):
        for year in range(1950, 2001, 5):
            identifier = f"b45_{branch}_{year}"
            entries = technologies[identifier]
            assert value(entries, "start_year") == str(year)
            assert value(value(entries, "ai_will_do"), "factor") == "10"
            assert f"GFX_{identifier}_medium" in sprites
            if year > 1950:
                assert any(e.key == f"b45_{branch}_{year - 5}" for e in value(entries, "dependencies"))
            if year < 2000:
                assert value(value(entries, "path"), "leads_to_tech") == f"b45_{branch}_{year + 5}"

    # Catch misspelled mod effect/trigger/event/technology references across all entry points.
    definitions = set(effects) | set(triggers)
    for path, entries in documents.items():
        for entry in walk(entries):
            if entry.key.startswith("b45_") and entry.value in ("yes", "no"):
                assert entry.key in definitions, f"unknown mod script {entry.key}: {path}"
            if entry.key in ("activate_mission", "remove_mission", "has_active_mission"):
                assert entry.value in decisions, f"unknown mission {entry.value}: {path}"
            if entry.key == "country_event" and isinstance(entry.value, list):
                identifier = value(entry.value, "id")
                assert identifier in events, f"unknown event {identifier}: {path}"
            if entry.key == "leads_to_tech":
                assert entry.value in technologies, f"unknown technology {entry.value}"

    # Phase 1-2 contracts: nothing deletes factories, units, ships or equipment.
    forbidden = {"set_equipment_fraction", "destroy_ships", "destroy_unit", "delete_unit", "delete_units",
                 "delete_unit_template_and_units", "change_division_template", "damage_building", "set_building_level"}
    for path, entries in documents.items():
        for entry in walk(entries):
            assert entry.key not in forbidden, f"forbidden destructive effect {entry.key}: {path}"
            if entry.key == "remove_building":
                kind = value(entry.value, "type")
                assert kind == "arms_factory", f"remove_building {kind} is not allowed: {path}"
    removers = [name for name, entries in effects.items() if any(e.key == "remove_building" for e in walk(entries))]
    assert removers == ["b45_finish_conversion_effect"], f"unexpected factory removal in {removers}"
    finish = list(walk(effects["b45_finish_conversion_effect"]))
    keys = [e.key for e in finish]
    assert keys.index("remove_building") < keys.index("add_building_construction"), "swap must free the slot before building"
    restores = [e for e in finish if e.key == "add_building_construction" and value(e.value, "type") == "arms_factory"]
    assert restores, "a failed civilian build must restore the military factory"
    assert value(decisions["b45_convert_military_industry"], "days_remove") == "30"
    for name in ("b45_demobilization_expire_effect", "b45_enter_postwar_effect", "b45_demobilization_progress_effect"):
        assert not any(e.key in ("add_ideas", "remove_building", "add_equipment_to_stockpile") for e in walk(effects[name])), f"{name} must not force laws or remove assets"
    assert "b45_minor_war_can_end" not in triggers and "b45_end_minor_wars_effect" not in effects, "forced minor peace was removed"
    assert not any(e.key == "white_peace" for entries in documents.values() for e in walk(entries)), "no forced white peace"
    assert any(e.key == "has_country_flag" and e.value == "b45_postwar_done" for e in walk(effects["b45_enter_postwar_effect"]))
    assert any(e.key == "has_country_flag" and e.value == "b45_demobilization_rewarded" for e in walk(effects["b45_demobilization_success_effect"]))

    # Burden: every country from game start, outside the 1945 gate, capped, never stacked.
    burden = effects["b45_update_military_burden_effect"]
    assert not any(e.key == "b45_system_enabled" for e in walk(burden))
    assert any(e.key == "has_dynamic_modifier" for e in walk(burden))
    for variable, floor in (("b45_burden_slots", "-0.25"), ("b45_burden_construction", "-0.40"), ("b45_burden_factory", "-0.40"), ("b45_burden_dockyard", "-0.40")):
        clamps = [e.value for e in walk(burden) if e.key == "clamp_variable" and value(e.value, "var") == variable]
        assert clamps and value(clamps[0], "min") == floor and value(clamps[0], "max") == "0", f"{variable} must be capped"
    for variable in ("b45_army_capacity", "b45_navy_capacity"):
        clamps = [e.value for e in walk(burden) if e.key == "clamp_variable" and value(e.value, "var") == variable]
        assert clamps and float(value(clamps[0], "min")) > 0, f"{variable} needs a positive minimum"
    assert not any(e.key == "num_of_factories" for e in walk(burden)), "capacity must use owned buildings, not 1.5 x factories"
    war_factors = [e.value for e in walk(burden) if e.key == "set_temp_variable" and isinstance(e.value, list) and e.value[0].key == "b45_war_factor"]
    assert war_factors and all(float(f[0].value) > 0 for f in war_factors), "war must not remove the burden"
    on_actions = [e for path, entries in documents.items() if "on_actions" in path.parts for e in entries]
    monthly = value(value(on_actions[0].value, "on_monthly"), "effect")
    gated = [e for block in walk(monthly) if block.key == "if" for e in walk(block.value) if e.key == "b45_system_enabled"]
    top = value(monthly, "if")
    assert any(e.key == "b45_update_military_burden_effect" for e in top), "monthly burden must run outside the 1945 gate"
    assert not any(e.key == "b45_system_enabled" for e in value(top, "limit")), "monthly burden must not require 1945"
    modifier = dynamic_modifiers["b45_military_burden"]
    assert {e.key for e in modifier} >= {"global_building_slots_factor", "production_speed_buildings_factor", "industrial_capacity_factory", "industrial_capacity_dockyard"}
    assert not values(modifier, "enable"), "burden modifier must always be enabled"

    if (GAME / "script_documentation.json").exists():
        api = json.loads((GAME / "script_documentation.json").read_text())
        builtin = set(api["effects"]) | set(api["triggers"]) | {"if", "else_if", "else", "hidden_effect"}
        scopes = {"ROOT", "FROM", "PREV", "THIS", "OWNER", "CONTROLLER", "capital_scope", "faction_leader", "overlord"}
        def check_effects(entries, path):
            for entry in entries:
                key = entry.key
                is_scope = key in scopes or key.isdigit() or key.startswith(("event_target:", "var:"))
                assert key in builtin or key in effects or is_scope, f"unknown effect {key}: {path}"
                if isinstance(entry.value, list) and (is_scope or key in ("if", "else_if", "else", "hidden_effect", "for_each_scope_loop") or key.startswith(("every_", "random_"))):
                    check_effects([e for e in entry.value if e.key not in ("limit", "tooltip", "random_select_amount", "display_individual_scopes", "array", "break")], path)
        for path, entries in documents.items():
            if "scripted_effects" in path.parts:
                for entry in entries:
                    check_effects(entry.value, path)
        def check_triggers(entries, path):
            for entry in entries:
                key = entry.key
                is_scope = key in scopes or key.isdigit() or key.startswith(("event_target:", "var:"))
                is_building = key in ("arms_factory", "industrial_complex", "dockyard", "infrastructure")
                assert key in api["triggers"] or key in triggers or key in ("AND", "OR", "NOT", "hidden_trigger") or is_scope or is_building, f"unknown trigger {key}: {path}"
                if isinstance(entry.value, list) and (is_scope or key in ("AND", "OR", "NOT", "hidden_trigger") or key.startswith(("any_", "all_"))):
                    check_triggers([e for e in entry.value if e.key != "tooltip"], path)
        for path, entries in documents.items():
            if "scripted_triggers" in path.parts:
                for entry in entries:
                    check_triggers(entry.value, path)
            for entry in walk(entries):
                if entry.key in ("limit", "available", "visible", "trigger", "target_trigger", "target_root_trigger", "activation", "cancel_trigger", "enable", "allow", "allowed", "abort", "target_root_trigger") and isinstance(entry.value, list):
                    check_triggers(entry.value, path)
        vanilla_techs = set()
        for path in (GAME / "common/technologies").glob("*.txt"):
            for container in parse(path.read_text(encoding="utf-8-sig")):
                if container.key == "technologies":
                    vanilla_techs.update(e.key for e in container.value)
        for path, entries in documents.items():
            for entry in walk(entries):
                if entry.key == "has_tech":
                    assert entry.value in vanilla_techs | technologies.keys(), f"missing prerequisite {entry.value}: {path}"
            for entry in walk(entries):
                if entry.key in ("immediate", "complete_effect", "timeout_effect", "cancel_effect", "remove_effect", "on_research_complete", "effect", "completion_reward") and isinstance(entry.value, list):
                    check_effects(entry.value, path)
        sprite_names = set(re.findall(r'\bname\s*=\s*"(GFX_[^"]+)"', "\n".join(p.read_text(encoding="utf-8-sig", errors="replace") for p in (GAME / "interface").rglob("*.gfx")))) | set(sprites)
        for path, entries in documents.items():
            for entry in walk(entries):
                if entry.key in ("icon", "picture") and isinstance(entry.value, str) and entry.value.startswith("GFX_"):
                    assert entry.value in sprite_names, f"missing sprite {entry.value}: {path}"
        for entries in sprites.values():
            texture = value(entries, "texturefile").strip('"')
            assert (GAME / texture).is_file(), f"missing vanilla texture {texture}"
        print("Installed-game API, sprite and texture checks passed.")
    else:
        print("Installed game unavailable: skipped API and vanilla asset checks.")
    print(f"PASS: {len(documents)} scripts, {len(effects)} effects, {len(decisions)} decisions, {len(events)} events, {len(technologies)} technologies, two complete localizations.")
    print("Static checks do not establish in-game scope, balance or performance behavior.")


if __name__ == "__main__":
    main()
