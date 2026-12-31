from pathlib import Path


root = Path(__file__).parents[1]
ideas = (root / "common/ideas/buffed_slot_ideas.txt").read_text()
effects = (root / "common/scripted_effects/buffed_slot_effects.txt").read_text()
actions = (root / "common/on_actions/buffed_slot_on_actions.txt").read_text()

assert "buffed_slot_ai_limit" in ideas
assert "buffed_slot_ally_relief" in ideas
assert "global_building_slots_factor = -0.65" in ideas
assert "global_building_slots_factor = 0.50" in ideas
assert "has_subject = PREV" in effects
assert "is_in_faction_with = PREV" in effects
# any_country is a trigger: a nested limit is not evaluated and matches every AI country.
assert "any_country={is_ai=no" in "".join(effects.split())
assert actions.count("buffed_slot_sync_ally_relief = yes") == 2
assert "global_building_slots = 2" in ideas
assert "global_building_slots_factor = 49.0" in ideas

# Player slot range by vanilla state category base slots, capped at MAX_SHARED_SLOTS.
for base, expected in {0: 100, 1: 150, 2: 200, 4: 300, 6: 400, 8: 500, 10: 600, 12: 600}.items():
    assert min((base + 2) * (1 + 49), 600) == expected
