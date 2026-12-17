"""Check balance values and execute the relevant scripted effect branches."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read_script(path):
    tokens = iter(token for token in re.findall(
        r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}=<>]|[^\s{}=<>#"]+',
        (ROOT / path).read_text(encoding="utf-8-sig"),
    ) if not token.startswith("#"))

    def block(nested=False):
        result = []
        for key in tokens:
            if key == "}":
                assert nested, "Unexpected closing brace"
                return result
            operator, value = next(tokens), next(tokens)
            assert operator in ("=", ">", "<"), (key, operator)
            result.append((key, operator, block(True) if value == "{" else value))
        assert not nested, "Missing closing brace"
        return result

    return block()


def get(block, key):
    matches = [value for name, _, value in block if name == key]
    assert len(matches) == 1, (key, len(matches))
    return matches[0]


BALANCE = dict((key, value) for key, _, value in read_script(
    "common/scripted_effects/KOR_VK_balance_effects.txt"))
IDEAS = get(get(read_script("common/ideas/KOR_VK_balance_ideas.txt"), "ideas"), "country")
PERMANENT = {
    "KOR_VK_officer_corps", "KOR_VK_reconstruction_will",
    "KOR_VK_support_integration", "KOR_VK_national_resistance",
}


def condition(block, country, world):
    def check(key, operator, value):
        if key == "NOT":
            return not condition(value, country, world)
        if key == "OR":
            return any(check(*entry) for entry in value)
        if key == "date":
            boundary = tuple(map(int, value.split(".")))
            return world["date"] > boundary if operator == ">" else world["date"] < boundary
        if key == "original_tag":
            return country["tag"] == value
        if key == "exists":
            return country["exists"] == (value == "yes")
        if key == "has_idea":
            return value in country["ideas"]
        if key == "has_tech":
            return value in country["techs"]
        if key == "country_exists":
            return world[value]["exists"]
        if key == "has_global_flag":
            return value in world["flags"]
        if key == "state":
            return country["id"] == int(value)
        raise AssertionError(f"Unsupported test trigger: {key}")
    return all(check(*entry) for entry in block)


def execute(block, country, world):
    matched = False
    for key, _, value in block:
        if key == "if":
            matched = condition(get(value, "limit"), country, world)
            if matched:
                execute(value, country, world)
        elif key == "else_if":
            if not matched and condition(get(value, "limit"), country, world):
                execute(value, country, world)
                matched = True
        elif key == "else":
            if not matched:
                execute(value, country, world)
            matched = True
        elif key == "limit":
            continue
        elif key in BALANCE:
            execute(BALANCE[key], country, world)
        elif key == "add_ideas":
            country["ideas"].add(value)
        elif key == "remove_ideas":
            country["ideas"].discard(value)
        elif key == "set_technology":
            country["tech_grants"] += 1
            country["techs"].update(name for name, _, level in value if level == "1")
        elif key == "JAP":
            execute(value, world["JAP"], world)
        elif key == "every_owned_state":
            for state in country["states"]:
                if condition(get(value, "limit"), state, world):
                    execute(value, state, world)
        elif key == "add_extra_state_shared_building_slots":
            country["slots"] += int(value)
        elif key == "add_building_construction":
            assert get(value, "type") == "industrial_complex"
            assert get(value, "instant_build") == "yes"
            country["factories"] += int(get(value, "level"))
        elif key == "set_global_flag":
            world["flags"].add(value)
        else:
            raise AssertionError(f"Unsupported test effect: {key}")


def make_country(tag="KOR", exists=True):
    return dict(tag=tag, exists=exists, ideas=set(), techs=set(), tech_grants=0)


class BalanceTests(unittest.TestCase):
    def test_calendar_and_repeated_updates(self):
        country = make_country()
        for day, phase in [
            ((1936, 1, 1), 1936), ((1937, 12, 31), 1936),
            ((1938, 1, 1), 1938), ((1938, 12, 31), 1938),
            ((1939, 1, 1), 1939), ((1940, 12, 31), 1939),
            ((1941, 1, 1), 1941), ((1942, 12, 31), 1941),
            ((1943, 1, 1), 1943), ((1950, 7, 7), 1943),
        ]:
            with self.subTest(day=day):
                for _ in range(2):
                    execute(BALANCE["KOR_VK_apply_balance"], country, dict(date=day))
                    self.assertEqual(country["ideas"], PERMANENT | {f"KOR_VK_industrial_reform_{phase}"})
                self.assertEqual(country["tech_grants"], 1)

    def test_loading_later_save_and_country_scope(self):
        country = make_country()
        country["ideas"].add("KOR_VK_industrial_reform_1936")
        execute(BALANCE["KOR_VK_apply_balance"], country, dict(date=(1941, 6, 1)))
        self.assertEqual(country["ideas"], PERMANENT | {"KOR_VK_industrial_reform_1941"})
        for country in [make_country("JAP"), make_country(exists=False)]:
            execute(BALANCE["KOR_VK_apply_balance"], country, dict(date=(1936, 1, 1)))
            self.assertFalse(country["ideas"])
            self.assertFalse(country["techs"])

    def test_approved_modifiers(self):
        expected = {
            "army_morale_factor": .1, "army_strength_factor": .1,
            "army_org_factor": .05, "army_defence_factor": .1,
            "max_dig_in": 3, "war_support_factor": .15, "attrition": -.1,
            "army_org_regain": .1, "org_loss_at_low_org_factor": -.25,
            "planning_speed": .25, "dig_in_speed_factor": .3,
        }
        modifiers = get(get(IDEAS, "KOR_VK_national_resistance"), "modifier")
        self.assertEqual({key: float(value) for key, _, value in modifiers}, expected)
        officers = get(get(IDEAS, "KOR_VK_officer_corps"), "modifier")
        self.assertEqual({key: float(value) for key, _, value in officers}, {
            "experience_gain_factor": 10, "terrain_trait_xp_gain_factor": 5,
            "army_leader_start_level": 1, "army_leader_start_attack_level": 2,
            "army_leader_start_defense_level": 2, "army_leader_start_planning_level": 2,
            "army_leader_start_logistics_level": 2,
        })
        for year, output, research, efficiency in [
            (1936, -.1, -.1, -.03), (1938, -.05, -.05, 0),
            (1939, .1, .1, .03), (1941, .3, .2, .08), (1943, .5, .3, .15),
        ]:
            modifiers = dict((key, float(value)) for key, _, value in get(
                get(IDEAS, f"KOR_VK_industrial_reform_{year}"), "modifier"))
            self.assertEqual(modifiers["industrial_capacity_factory"], output)
            self.assertEqual(modifiers["industrial_capacity_dockyard"], output)
            self.assertEqual(modifiers["research_speed_factor"], research)
            self.assertEqual(modifiers.get("production_factory_max_efficiency_factor", 0), efficiency)
        for _, _, idea in IDEAS:
            keys = {key for key, _, value in get(idea, "modifier")}
            self.assertNotIn("local_resources_factor", keys)
            self.assertNotIn("production_lack_of_resource_penalty_factor", keys)

    def test_support_technology(self):
        tech = get(get(read_script("common/technologies/KOR_VK_support_integration.txt"), "technologies"), "KOR_VK_support_org_bonus")
        self.assertEqual(get(get(tech, "category_support_battalions"), "max_organisation"), "60")

    def test_hooks_and_localisation(self):
        hooks = get(read_script("common/on_actions/KOR_VK_on_actions.txt"), "on_actions")
        for key in ["on_release_as_free", "on_release_as_puppet", "on_weekly_KOR"]:
            self.assertEqual(get(get(get(hooks, key), "effect"), "KOR_VK_apply_balance"), "yes")
        startup = get(get(get(hooks, "on_startup"), "effect"), "every_country")
        self.assertEqual(get(startup, "KOR_VK_apply_balance"), "yes")
        languages = []
        for language in ["korean", "english"]:
            raw = (ROOT / f"localisation/{language}/KOR_VK_balance_l_{language}.yml").read_bytes()
            self.assertTrue(raw.startswith(b"\xef\xbb\xbf"))
            text = raw.decode("utf-8-sig")
            keys = re.findall(r'^ (\w+):0 "[^"\n]*"$', text, re.M)
            self.assertEqual(len(keys), len(set(keys)))
            for key, _, _ in IDEAS:
                self.assertIn(key, keys)
                self.assertIn(f"{key}_desc", keys)
            self.assertIn("KOR_VK_support_integration_tt", keys)
            languages.append(set(keys))
        self.assertEqual(*languages)


if __name__ == "__main__":
    unittest.main()
