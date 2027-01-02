import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def focus_block(text: str, focus_id: str) -> str:
    start = text.index(f"id = {focus_id}")
    end = text.find("\n\tfocus = {", start)
    return text[start:] if end == -1 else text[start:end]


def idea_block(text: str, idea_id: str) -> str:
    start = text.index(f"\n\t\t{idea_id} = {{")
    depth = 0
    for end in range(text.index("{", start), len(text)):
        depth += text[end] == "{"
        depth -= text[end] == "}"
        if depth == 0:
            return text[start : end + 1]
    raise ValueError(f"Unclosed idea block: {idea_id}")


def main() -> None:
    focuses = (ROOT / "common/national_focus/soviet.txt").read_text(encoding="utf-8-sig")
    soviet_ideas = (ROOT / "common/ideas/SOV.txt").read_text(encoding="utf-8-sig")
    history = (ROOT / "history/countries/SOV - Soviet union.txt").read_text(encoding="utf-8-sig")
    ideas = (ROOT / "common/ideas/zz_sov_national_buffs.txt").read_text()
    modifiers = (ROOT / "common/dynamic_modifiers/zz_sov_five_year_plan_rewards.txt").read_text()
    red_army_modifiers = (ROOT / "common/dynamic_modifiers/zz_sov_red_army_buffs.txt").read_text()
    german_ideas = (ROOT / "common/ideas/GER.txt").read_text(encoding="utf-8-sig")
    german_history = (ROOT / "history/countries/GER - Germany.txt").read_text(encoding="utf-8-sig")
    german_on_actions = (ROOT / "common/on_actions/zz_ger_industrial_supremacy.txt").read_text()

    german_supremacy = idea_block(german_ideas, "GER_industrial_supremacy")
    for modifier in (
        "production_speed_buildings_factor = 0.60",
        "industrial_capacity_dockyard = 0.40",
        "conscription_factor = 0.25",
        "factory_energy_consumption = -0.40",
        "army_fuel_consumption_factor = -0.20",
        "navy_fuel_consumption_factor = -0.20",
        "air_fuel_consumption_factor = -0.20",
        "army_attack_factor = 0.75",
        "breakthrough_factor = 0.30",
        "industrial_capacity_factory = 0.40",
        "production_factory_max_efficiency_factor = 0.20",
        "max_planning_factor = 0.20",
        "planning_speed = 0.30",
        "supply_consumption_factor = 0.5",
        "out_of_supply_factor = 0.10",
        "attrition = 0.10",
        "army_strength_factor = -0.01",
    ):
        assert modifier in german_supremacy
    assert german_ideas.count("GER_industrial_supremacy = {") == 1
    assert german_ideas.index("GER_industrial_supremacy = {") < german_ideas.index("industrial_concern = {")
    assert "AIINDUSTRYBUFFgigachad" not in german_ideas
    assert "visible = { always = yes }" in german_supremacy
    assert "add_ideas = {\n\tsour_loser\n\tlimited_exports\n\tlimited_conscription\n\tpartial_economic_mobilisation\n\tGER_industrial_supremacy\n}" in german_history
    assert "on_weekly_GER" in german_on_actions
    assert "NOT = { has_idea = GER_industrial_supremacy }" in german_on_actions
    assert "add_ideas = GER_industrial_supremacy" in german_on_actions

    stalin_focuses = (
        "SOV_the_centre",
        "SOV_socialism_in_one_country",
        "SOV_the_stalin_constitution",
        "SOV_the_zinovyevite_terrorist_center",
        "SOV_secure_the_administration",
        "SOV_the_collectivization_process",
        "SOV_the_anti_soviet_trotskyist_center",
        "SOV_the_workers_dictatorship",
        "SOV_organization_centralization_discipline",
        "SOV_war_economy",
        "SOV_the_military_conspiracy",
    )
    refund = "SOV_return_one_reserved_civilian_factory = yes"
    assert all(refund in focus_block(focuses, focus_id) for focus_id in stalin_focuses)
    assert focuses.count(refund) == len(stalin_focuses)
    assert refund not in focus_block(focuses, "SOV_the_right_opposition")

    party_bump = "add_popularity = { ideology = communism popularity = 0.015 }"
    assert all(party_bump in focus_block(focuses, focus_id) for focus_id in stalin_focuses)
    assert focuses.count(party_bump) == len(stalin_focuses)
    assert "add_to_variable = { SOV_the_politburo_communism_drift = 0.03 }" in focus_block(focuses, "SOV_socialism_in_one_country")
    assert "set_popularities = {\n\tdemocratic = 18\n\tfascism = 12\n\tcommunism = 29\n\tneutrality = 41\n}" in history
    assert "set_variable = { SOV_the_politburo_communism_drift = 0.01 }" in history
    assert "\t\tcommunism = 75\n" in history.split("1939.1.1 = {", 1)[1]

    stakhanovites = idea_block(soviet_ideas, "SOV_stakhanovite_movement")
    for modifier in (
        "industrial_capacity_factory = 0.10",
        "industrial_capacity_dockyard = 0.05",
        "production_factory_efficiency_gain_factor = 0.05",
        "line_change_production_efficiency_factor = 0.10",
        "production_factory_start_efficiency_factor = 0.05",
        "production_factory_max_efficiency_factor = 0.05",
        "production_speed_buildings_factor = 0.05",
        "local_resources_factor = 0.05",
    ):
        assert modifier in stakhanovites

    assert "conscription_factor = 0.10" in idea_block(soviet_ideas, "SOV_war_heroes_ns")

    trotsky_plot = idea_block(soviet_ideas, "trotskyite_plot_nsb")
    for modifier in (
        "stability_factor = -0.30",
        "political_power_factor = -0.25",
        "war_support_factor = -0.10",
        "political_advisor_cost_factor = 0.25",
        "army_org_factor = -0.05",
    ):
        assert modifier in trotsky_plot

    trotsky_purged = idea_block(soviet_ideas, "trotskyite_plot_purged")
    for modifier in (
        "stability_factor = 0.15",
        "war_support_factor = 0.10",
        "political_power_factor = 0.15",
        "command_power_gain_mult = 0.15",
        "experience_gain_army = 0.75",
    ):
        assert modifier in trotsky_purged
    purge_swap = "swap_ideas = { remove_idea = trotskyite_plot_nsb add_idea = trotskyite_plot_purged }"
    assert purge_swap in focus_block(focuses, "SOV_the_bloc_of_rights_and_trotskyites")
    assert purge_swap in history

    assert "SOV_mass_mobilization_veterans" not in ideas
    assert "SOV_five_year_plan_superpower" not in ideas

    readiness_army = idea_block(ideas, "SOV_mass_mobilization_readiness")
    for modifier in (
        "army_attack_factor = -0.35",
        "army_defence_factor = -0.30",
        "army_org_factor = -0.30",
        "max_planning_factor = -0.20",
    ):
        assert modifier in readiness_army

    early_industry = idea_block(ideas, "SOV_five_year_plan_momentum")
    for modifier in (
        "production_factory_efficiency_gain_factor = -0.35",
        "production_factory_max_efficiency_factor = -0.10",
        "political_power_factor = -0.15",
        "research_speed_factor = -0.15",
        "production_lack_of_resource_penalty_factor = 0.25",
    ):
        assert modifier in early_industry
    # These stack with other playset mods down to zero construction/output
    for block in (early_industry, idea_block(ideas, "SOV_five_year_plan_recovery")):
        for modifier in ("production_speed_buildings_factor", "industrial_capacity_factory", "consumer_goods_factor", "stability_factor"):
            assert modifier not in block


    recovering_army = idea_block(ideas, "SOV_mass_mobilization_recovery")
    assert "army_morale_factor = 0.10" in recovering_army
    assert "land_reinforce_rate = 0.02" in recovering_army
    assert "supply_consumption_factor = 0.05" not in recovering_army

    emergency_army = idea_block(ideas, "SOV_mass_mobilization_emergency")
    for modifier in (
        "army_attack_factor = -0.05",
        "army_org_factor = -0.05",
        "army_morale_factor = 0.15",
        "experience_loss_factor = 0.05",
        "land_reinforce_rate = 0.03",
    ):
        assert modifier in emergency_army

    railway = focus_block(focuses, "SOV_improve_railway_network")
    assert "SOV_fyp_reward_production_speed_rail_way_factor = 2.00" in railway
    assert "SOV_fyp_reward_production_speed_supply_node_factor = 7.50" in railway

    adaptable_army = focus_block(focuses, "SOV_an_adaptable_army")
    assert "SOV_the_red_army_supply_consumption_factor = -0.10" in adaptable_army
    assert "NOT = { has_completed_focus = SOV_lessons_of_war }" in adaptable_army

    lessons = focus_block(focuses, "SOV_lessons_of_war")
    assert "SOV_the_red_army_supply_consumption_factor = 0" in lessons
    assert "SOV_mass_mobilization_emergency" in lessons

    desperate_measures = focus_block(focuses, "SOV_desperate_measures")
    assert "remove_ideas = { SOV_mass_mobilization_readiness SOV_mass_mobilization_recovery }" in desperate_measures
    assert "add_ideas = SOV_mass_mobilization_emergency" in desperate_measures

    military_reorganization = focus_block(focuses, "SOV_military_reorganization")
    assert "NOT = { has_idea = SOV_mass_mobilization_emergency }" in military_reorganization

    barrier_troops = focus_block(focuses, "SOV_barrier_troops")
    assert "SOV_the_red_army_org_loss_at_low_org_factor = -0.15" in barrier_troops
    assert "tooltip = SOV_org_loss_at_low_org_factor_tt" in barrier_troops

    road_of_life = idea_block(soviet_ideas, "SOV_the_road_of_life_ns")
    assert "no_supply_grace = 72" in road_of_life
    assert "out_of_supply_factor = -0.25" in road_of_life
    road_of_life_focus = focus_block(focuses, "SOV_the_road_of_life")
    assert "add_ideas = SOV_the_road_of_life_ns" in road_of_life_focus
    assert "add_timed_idea" not in road_of_life_focus

    assert red_army_modifiers.count(
        "supply_consumption_factor = SOV_the_red_army_supply_consumption_factor"
    ) == 2
    assert red_army_modifiers.count(
        "org_loss_at_low_org_factor = SOV_the_red_army_org_loss_at_low_org_factor"
    ) == 2
    assert "SOV_the_red_army_supply_consumption_factor = 0" in history
    assert "SOV_the_red_army_org_loss_at_low_org_factor = 0" in history

    patriarch = focus_block(focuses, "SOV_patriarch_of_all_russia")
    assert "add_political_power = 150" in patriarch
    assert "add_war_support = 0.1" in patriarch
    assert "remove_advisor_role = { slot = political_advisor }" in patriarch
    assert "add_advisor_role = {" in patriarch
    assert "SOV_patriarch_sergy_empowered" in patriarch
    assert "custom_effect_tooltip = SOV_patriarch_sergy_empowered_tt" in patriarch
    assert "show_ideas_tooltip = SOV_patriarch_sergy" not in patriarch

    patriarch_traits_path = ROOT / "common/country_leader/zz_sov_patriarch_traits.txt"
    patriarch_traits = patriarch_traits_path.read_text()
    for modifier in (
        "stability_factor = 0.15",
        "army_morale_factor = 0.15",
        "conscription_factor = 0.10",
        "compliance_growth_on_our_occupied_states = -0.25",
    ):
        assert modifier in patriarch_traits

    assert "recruit_character = SOV_giga_chad" in patriarch
    assert "custom_effect_tooltip = SOV_giga_chad_tt" in patriarch
    giga_chad_path = ROOT / "common/characters/zz_sov_giga_chad.txt"
    giga_chad = giga_chad_path.read_text()
    assert "slot = political_advisor" in giga_chad
    assert "available = { has_completed_focus = SOV_patriarch_of_all_russia }" in giga_chad
    assert "traits = { SOV_giga_chad_trait }" in giga_chad
    for modifier in (
        "research_speed_factor = 0.25",
        "army_strength_factor = 0.30",
        "war_support_factor = 0.20",
    ):
        assert modifier in patriarch_traits

    great_commander = focus_block(focuses, "SOV_great_commander")
    assert "add_army_experience = 100" in great_commander
    assert "traits={ politically_connected media_personality harsh_leader }" in great_commander
    assert "skill=5" in great_commander
    assert "attack_skill=4" in great_commander
    assert "defense_skill=4" in great_commander
    assert "planning_skill=5" in great_commander

    architect = focus_block(focuses, "SOV_architect_of_communism")
    assert "SOV_the_politburo_good_consumer_goods_factor = -0.05" in architect
    assert "SOV_the_politburo_production_speed_buildings_factor = 0.10" in architect

    father = focus_block(focuses, "SOV_father_of_nations")
    assert "SOV_the_politburo_political_power_factor = 0.10" in father
    assert "SOV_the_politburo_max_surrender_limit_offset = 0.05" in father
    assert "add_political_power = 100" in father

    debate = focus_block(focuses, "SOV_freedom_of_debate_unity_of_action")
    assert "SOV_the_politburo_political_power_factor = 0.10" in debate
    assert "SOV_the_politburo_political_advisor_cost_factor = -0.25" in debate

    construction = focus_block(focuses, "SOV_the_construction_of_communism")
    assert "SOV_the_politburo_opinion_gain_monthly_same_ideology_factor = 0.50" in construction
    assert "value = -500" in construction

    for language in ("korean", "english"):
        localization = (ROOT / f"localisation/{language}/zz_sov_national_buffs_l_{language}.yml").read_text(
            encoding="utf-8-sig"
        )
        for key in (
            "SOV_mass_mobilization_emergency",
            "SOV_mass_mobilization_emergency_desc",
            "SOV_org_loss_at_low_org_factor_tt",
            "SOV_patriarch_sergy_empowered",
            "SOV_patriarch_sergy_empowered_tt",
            "SOV_giga_chad",
            "SOV_giga_chad_trait",
            "SOV_giga_chad_tt",
            "SOV_steel_casting_industry_doubled_ns_tt",
            "SOV_architect_of_communism_ns_tt",
            "SOV_father_of_nations_ns_tt",
            "SOV_freedom_of_debate_unity_of_action_ns_tt",
            "SOV_the_construction_of_communism_ns_tt",
            "SOV_the_construction_of_communism_puppet_autonomy_tt",
            "GER_industrial_supremacy",
            "GER_industrial_supremacy_desc",
        ):
            assert f" {key}:0" in localization

    expected_industry_refunds = {
        "SOV_infrastructure_effort_nsb": "four",
        "SOV_heavy_industry": "four",
        "SOV_finish_the_five_year_plan": "three",
        "SOV_third_five_year_plan": "four",
    }
    for focus_id, amount in expected_industry_refunds.items():
        assert f"SOV_return_{amount}_reserved_civilian_factories = yes" in focus_block(focuses, focus_id)

    for focus_id in (
        "SOV_heavy_industry",
        "SOV_finish_the_five_year_plan",
        "SOV_steel_casting_industry",
        "SOV_eastern_development",
        "SOV_develop_the_urals",
    ):
        block = focus_block(focuses, focus_id)
        assert "type = industrial_complex\n\t\t\t\t\tlevel = 1" not in block
        assert "type = industrial_complex\n\t\t\t\t\t\tlevel = 1" not in block
        assert "add_extra_state_shared_building_slots = 1" not in block
    assert "SOV_fyp_reward_production_speed_industrial_complex_factor = 0.10" in focus_block(
        focuses, "SOV_heavy_industry"
    )
    finish_plan = focus_block(focuses, "SOV_finish_the_five_year_plan")
    assert "add_extra_state_shared_building_slots = 4" in finish_plan
    assert "add_offsite_building = { type = industrial_complex level = 2 }" in finish_plan
    assert "SOV_fyp_reward_consumer_goods_factor = -0.02" in finish_plan
    steel = focus_block(focuses, "SOV_steel_casting_industry")
    assert "set_variable = { SOV_fyp_industrial_capacity_factory = 0.10 }" in steel
    assert "set_variable = { SOV_fyp_industrial_capacity_dockyard = 0.10 }" in steel
    assert "amount = 10" in steel and "amount = 5\n" not in steel
    assert "SOV_fyp_reward_industrial_capacity_factory = 0.05" in steel
    assert "SOV_fyp_reward_industrial_capacity_dockyard = 0.05" in steel
    assert "custom_effect_tooltip = SOV_steel_casting_industry_doubled_ns_tt" in steel

    fourth_plan = focus_block(focuses, "SOV_fourth_five_year_plan")
    restoration = focus_block(focuses, "SOV_restoration_and_development")
    industrial_penalties = "remove_ideas = { SOV_five_year_plan_momentum SOV_five_year_plan_recovery }"
    assert industrial_penalties in restoration
    assert "date > 1939.12.31" in restoration
    assert "add_research_slot = 1" in restoration
    assert "add_research_slot = 1" in focus_block(focuses, "SOV_the_modern_war_in_the_skies")
    assert "set_research_slots = 3" in history
    assert industrial_penalties not in fourth_plan
    assert "add_dynamic_modifier = { modifier = SOV_FYW_fourth_plan_growth_dynamic_modifier }" in fourth_plan
    assert "SOV_reserved_civilian_factories = 0" in fourth_plan
    assert "remove_dynamic_modifier = { modifier = SOV_planned_economy_burden_dynamic_modifier }" in fourth_plan

    assert "SOV_reserved_civilian_factories = 15" in history
    assert "SOV_fyp_factory_requirement_tier_1 = 88 }" in history
    assert "SOV_reserved_civilian_factories = 4" in history
    assert "add_dynamic_modifier = { modifier = SOV_planned_economy_burden_dynamic_modifier }" in history
    assert "limit = { date < 1939.1.1 }" in history
    assert "add_ideas = SOV_prewar_diplomatic_restraint" in history

    assert "cancel = { date > 1938.12.31 }" in ideas
    assert "can_not_declare_war = yes" in ideas
    assert "can_only_justify_war_on_threat_country = yes" in ideas
    assert "civilian_factory_use = SOV_reserved_civilian_factories" in modifiers

    effects = (ROOT / "common/scripted_effects/zz_sov_planned_economy_effects.txt").read_text()
    assert "check_variable = { SOV_reserved_civilian_factories > 0 }" in effects
    assert effects.count("clamp_variable = { var = SOV_reserved_civilian_factories min = 0 }") == 2

    for path in (
        ROOT / "common/national_focus/soviet.txt",
        patriarch_traits_path,
        giga_chad_path,
        ROOT / "common/ideas/zz_sov_national_buffs.txt",
        ROOT / "common/ideas/GER.txt",
        ROOT / "common/on_actions/zz_ger_industrial_supremacy.txt",
        ROOT / "common/dynamic_modifiers/zz_sov_five_year_plan_rewards.txt",
        ROOT / "common/dynamic_modifiers/zz_sov_red_army_buffs.txt",
        ROOT / "common/scripted_effects/zz_sov_planned_economy_effects.txt",
        ROOT / "history/countries/SOV - Soviet union.txt",
        ROOT / "history/countries/GER - Germany.txt",
        ROOT / "common/dynamic_modifiers/zz_sov_war_effects.txt",
        ROOT / "common/ideas/zz_sov_war_ideas.txt",
        ROOT / "common/scripted_effects/zz_sov_war_effects.txt",
        ROOT / "common/scripted_effects/zz_sov_node_loss_effects.txt",
        ROOT / "common/dynamic_modifiers/zz_sov_node_loss.txt",
        ROOT / "common/scripted_effects/zz_sov_protracted_war_effects.txt",
        ROOT / "common/ideas/zz_sov_protracted_war_ideas.txt",
        ROOT / "events/zz_sov_protracted_war_events.txt",
        ROOT / "common/on_actions/zz_sov_protracted_war_on_actions.txt",
    ):
        text = path.read_text(encoding="utf-8-sig")
        uncommented = "\n".join(line.split("#", 1)[0] for line in text.splitlines())
        assert uncommented.count("{") == uncommented.count("}"), path

    # 1.20.1 merge
    assert 'supported_version="1.20.*"' in (ROOT / "descriptor.mod").read_text()
    assert "MOD (2026-12-09)" in (ROOT / "common/decisions/SOV.txt").read_text(encoding="utf-8")  # 아카데미 디시전만 의도적으로 수정
    assert "SOV_defense_industry_max_dig_in = 2" in focuses
    assert "SOV_third_five_year_plan_available" not in focuses

    # war effects ported from friendly_stalin
    war_calls = {
        "SOV_the_defense_of_moscow": "SOV_FYW_gpw_step_effect = yes",
        "SOV_lessons_of_war": "SOV_FYW_gpw_step_effect = yes",
        "SOV_organization_of_the_partisans": "SOV_FYW_partisans_effect = yes",
        "SOV_move_industry_to_the_urals": "SOV_FYW_scorched_earth_effect = yes",
        "SOV_develop_the_urals": "SOV_FYW_ural_wide_effect = yes",
        "SOV_they_will_know_fear": "add_ideas = SOV_FYW_heavy_tank_cost",
    }
    for focus_id, call in war_calls.items():
        assert call in focus_block(focuses, focus_id), focus_id
    for focus_id in ("SOV_FYW_wartime_plan", "SOV_FYW_munitions_drive", "SOV_FYW_tankograd", "SOV_FYW_labor_mobilization"):
        assert f"id = {focus_id}\n" in focuses, focus_id
    node_loss = (ROOT / "common/scripted_effects/zz_sov_node_loss_effects.txt").read_text()
    assert node_loss.count("SOV_FYW_reward_node_loss = yes") == 97
    assert node_loss.count("is_owned_by = ROOT") == 97
    assert len(set(re.findall(r"SOV_FYW_lost_node_(\d+) }", node_loss))) == 97
    for line in (
        "limit = { check_variable = { SOV_FYW_lost_nodes_count < 31 } }",
        "add_to_variable = { SOV_FYW_node_loss_org = 0.05 }",
        "add_to_variable = { SOV_FYW_node_loss_strength = 0.05 }",
        "add_to_variable = { SOV_FYW_node_loss_org_regain = 0.01 }",
        "add_to_variable = { SOV_FYW_node_loss_morale = 0.01 }",
        "add_to_variable = { SOV_FYW_node_loss_supply = 0.01 }",
        "add_offsite_building = { type = industrial_complex level = 1 }",
        "add_offsite_building = { type = arms_factory level = 1 }",
    ):
        assert line in node_loss, line
    assert not (ROOT / "common/scripted_effects/zz_sov_city_loss_effects.txt").exists()
    protracted = "".join((ROOT / f).read_text() for f in (
        "common/scripted_effects/zz_sov_protracted_war_effects.txt",
        "common/ideas/zz_sov_protracted_war_ideas.txt",
        "events/zz_sov_protracted_war_events.txt",
        "common/on_actions/zz_sov_protracted_war_on_actions.txt",
    ))
    code = "\n".join(line.split("#", 1)[0] for line in protracted.splitlines())
    assert "hb_" not in code and "hard_barbarossa" not in code
    for key in ("SOV_FYW_protracted_war = {", "SOV_FYW_occupied_resistance = {", "SOV_FYW_check_resistance_milestones = {", "id = sov_fyw_war.1", "has_idea = SOV_FYW_protracted_war", "forced_surrender_limit = 2.0"):
        assert key in protracted, key
    assert "SOV_FYW_check_node_losses = yes" in (ROOT / "common/on_actions/zz_sov_protracted_war_on_actions.txt").read_text()

    for lang in ("korean", "english"):
        loc = (ROOT / f"localisation/{lang}/zz_sov_war_effects_l_{lang}.yml").read_text(encoding="utf-8-sig")
        buffs_loc = (ROOT / f"localisation/{lang}/zz_sov_national_buffs_l_{lang}.yml").read_text(encoding="utf-8-sig")
        for key in re.findall(r"\b(SOV_FYW_\w+_tt|SOV_FYW_\w+_dynamic_modifier)\b", (ROOT / "common/scripted_effects/zz_sov_war_effects.txt").read_text() + focuses):
            assert f" {key}:" in loc + buffs_loc, (lang, key)
        assert " SOV_FYW_node_loss_mobilization_desc:" in loc, lang
        for key in ("SOV_FYW_protracted_war", "SOV_FYW_occupied_resistance", "sov_fyw_war.1.t", "sov_fyw_war.1.d", "sov_fyw_war.1.a"):
            assert f" {key}:" in loc, (lang, key)
        buffs = (ROOT / f"localisation/{lang}/zz_sov_national_buffs_l_{lang}.yml").read_text(encoding="utf-8-sig")
        assert buffs.count("[?SOV_reserved_civilian_factories|0]") == 5, lang


    # 2026-12-04: 보병장비 회복 대책 (사용자 지정값)
    pw_ideas = (ROOT / "common/ideas/zz_sov_protracted_war_ideas.txt").read_text()
    infantry = pw_ideas[pw_ideas.index("SOV_FYW_protracted_infantry_production = {"):]
    assert "build_cost_ic = -0.75" in infantry.split("SOV_FYW_occupied_resistance")[0]
    pw_effects = (ROOT / "common/scripted_effects/zz_sov_protracted_war_effects.txt").read_text()
    assert "NOT = { has_idea = nsftw_total_war_idea }" in pw_effects
    assert pw_effects.count("SOV_FYW_protracted_infantry_production") >= 4
    for line in (
        "add_equipment_to_stockpile = { type = infantry_equipment amount = 2000 producer = SOV }",
        "add_equipment_to_stockpile = { type = support_equipment amount = 100 producer = SOV }",
        "add_equipment_to_stockpile = { type = artillery_equipment amount = 50 producer = SOV }",
    ):
        assert line in node_loss, line
    rehab = idea_block(soviet_ideas, "SOV_rehabilitated_military_ns")
    rehab2 = idea_block(soviet_ideas, "SOV_rehabilitated_military_ns_2")
    assert "equipment_capture_factor = 0.40" in rehab and "equipment_capture_factor = 0.80" in rehab2
    assert "add_idea = SOV_rehabilitated_military_ns_2" in focus_block(focuses, "SOV_military_reorganization")
    decisions = (ROOT / "common/decisions/zz_sov_republic_industrialization.txt").read_text()
    build = (ROOT / "common/scripted_effects/zz_sov_republic_industrialization_effects.txt").read_text()
    category = (ROOT / "common/decisions/categories/zz_sov_republic_industrialization_categories.txt").read_text()
    assert "has_completed_focus = SOV_finish_the_five_year_plan" in category
    republics = ("UKR", "BLR", "GEO", "AZR", "ARM", "KAZ", "UZB", "TMS", "KYR", "TAJ")
    for line in (
        "cost = 60\n",
        "days_remove = 90\n",
        "civilian_factory_use = 3\n",
        "num_of_civilian_factories_available_for_projects > 2\n",
        "check_variable = { SOV_FYW_republic_industry_active < 3 }",
        "add_to_variable = { SOV_FYW_republic_industry_active = 1 }",
        "add_to_variable = { SOV_FYW_republic_industry_active = -1 }",
    ):
        assert decisions.count(line) == len(republics), line
    assert decisions.count("{") == decisions.count("}")
    for tag in republics:
        assert f"check_variable = {{ SOV_FYW_republic_industry_{tag} < 3 }}" in decisions, tag
        block = build[build.index(f"SOV_FYW_republic_build_{tag} = {{"):].split("\n}\n", 1)[0]
        assert block.count("type = industrial_complex level = 1") == 4, tag
        assert block.count("type = arms_factory level = 1") == 4, tag
        for lang in ("korean", "english"):
            loc = (ROOT / f"localisation/{lang}/zz_sov_republic_industrialization_l_{lang}.yml").read_text(encoding="utf-8-sig")
            for key in (f"SOV_FYW_republic_industry_{tag}", f"SOV_FYW_republic_industry_{tag}_tt"):
                assert f" {key}:" in loc, (lang, key)
    for lang in ("korean", "english"):
        loc = (ROOT / f"localisation/{lang}/zz_sov_war_effects_l_{lang}.yml").read_text(encoding="utf-8-sig")
        assert " SOV_FYW_protracted_infantry_production:" in loc, lang

    # 2026-12-04: friendly_stalin 스탈린 체제의 완성 이식
    assert "SOV_FYW_stalin_late_dynamic_modifier = {" in (ROOT / "common/dynamic_modifiers/zz_sov_stalin_late.txt").read_text()
    for focus_id, tt in (
        ("SOV_brilliant_genius", "brilliant_genius"),
        ("SOV_ban_excessive_hero_worship", "ban_worship"),
        ("SOV_great_commander", "great_commander"),
        ("SOV_architect_of_communism", "architect"),
        ("SOV_father_of_nations", "father"),
        ("SOV_freedom_of_debate_unity_of_action", "freedom"),
    ):
        block = focus_block(focuses, focus_id)
        assert f"custom_effect_tooltip = SOV_FYW_sl_{tt}_tt" in block, focus_id
        assert "SOV_FYW_stalin_late_refresh_effect = yes" in block, focus_id

    # 2026-12-04: 3차 5개년 계획 하위 분기 상호배타 제거 + 오프맵 민간공장 5
    for focus_id in (
        "SOV_reorganize_the_pc_of_heavy_industry",
        "SOV_industrial_modernization",
        "SOV_shift_to_armaments_production",
        "SOV_optimize_production_lines",
        "SOV_steel_casting_industry",
        "SOV_synthetic_rubber",
        "SOV_oil_production",
    ):
        block = focus_block(focuses, focus_id)
        assert "mutually_exclusive" not in block, focus_id
        assert block.count("add_offsite_building = { type = industrial_complex level = 5 }") == 1, focus_id
    for focus_id in ("SOV_reorganize_the_pc_of_heavy_industry", "SOV_shift_to_armaments_production"):
        assert "SOV_FYW_third_fyp_both_check_effect = yes" in focus_block(focuses, focus_id), focus_id
    assert "SOV_FYW_remove_third_fyp_extra_effect = yes" in focus_block(focuses, "SOV_fourth_five_year_plan")


    # 2026-12-11: 후반 성장 국가정신 6단계 (1단계 중점 즉시, 2~6단계 디시전 180일)
    lessons = focus_block(focuses, "SOV_lessons_of_war")
    assert "add_dynamic_modifier = { modifier = SOV_FYW_war_lessons_growth_dynamic_modifier }" in lessons
    assert "SOV_FYW_war_lessons_step_effect = yes" in lessons
    assert "SOV_FYW_fourth_plan_step_effect = yes" in fourth_plan
    assert "add_ideas = SOV_mass_mobilization_veterans" not in focuses
    growth_mods = (ROOT / "common/dynamic_modifiers/zz_sov_late_growth.txt").read_text()
    for banned in ("army_attack_factor", "army_defence_factor", "industrial_capacity_factory",
                   "industrial_capacity_dockyard", "breakthrough_factor", "army_org_factor",
                   "production_speed_buildings_factor", "global_building_slots_factor", "political_power_factor"):
        assert banned not in growth_mods, banned
    growth_effects = (ROOT / "common/scripted_effects/zz_sov_late_growth_effects.txt").read_text()
    finals = {
        "SOV_FYW_fp_efficiency_gain": 0.50, "SOV_FYW_fp_max_efficiency": 0.30, "SOV_FYW_fp_start_efficiency": 0.20,
        "SOV_FYW_fp_lack_of_resource": -0.30, "SOV_FYW_fp_local_resources": 0.30, "SOV_FYW_fp_repair": 0.30,
        "SOV_FYW_fp_civilian_speed": 0.60, "SOV_FYW_fp_research": 0.10, "SOV_FYW_fp_special_project": 0.05,
        "SOV_FYW_wl_planning_speed": -0.05, "SOV_FYW_wl_max_planning": 0.05, "SOV_FYW_wl_coordination": 0.05,
        "SOV_FYW_wl_max_dig_in": 0.25, "SOV_FYW_wl_dig_in_speed": 0.35, "SOV_FYW_wl_morale": 0.40,
        "SOV_FYW_wl_reinforce": 0.07, "SOV_FYW_wl_supply": -0.20, "SOV_FYW_wl_experience_loss": -0.40,
        "SOV_FYW_wl_training_time": -0.30, "SOV_FYW_wl_command_power": 0.30,
        "SOV_FYW_wl_conscription": 0.05, "SOV_FYW_wl_conscription_factor": 0.05,
    }
    for var, final in finals.items():
        step = float(re.search(rf"add_to_variable = {{ {var} = (-?[0-9.]+)", growth_effects).group(1))
        assert abs(step * 6 - final) <= 0.003 + 1e-9, var
        exact = float(re.search(rf"set_variable = {{ {var} = (-?[0-9.]+)", growth_effects).group(1))
        assert abs(exact - final) < 1e-9, var
        assert var in growth_mods, var
    growth_decisions = (ROOT / "common/decisions/zz_sov_late_growth.txt").read_text()
    assert growth_decisions.count("days_remove = 180") == 2
    assert "cost = 90" in growth_decisions
    assert "add_command_power = -15" in growth_decisions and "command_power > 14" in growth_decisions
    assert growth_decisions.count("< 6 }") == 4
    for lang in ("korean", "english"):
        loc = (ROOT / f"localisation/{lang}/zz_sov_national_buffs_l_{lang}.yml").read_text(encoding="utf-8-sig")
        for key in ("SOV_FYW_late_growth", "SOV_FYW_fourth_plan_step", "SOV_FYW_war_lessons_step",
                    "SOV_FYW_late_growth_delay_tt", "planning_speed_tt",
                    "SOV_FYW_fourth_plan_growth_dynamic_modifier", "SOV_FYW_war_lessons_growth_dynamic_modifier"):
            assert f" {key}:" in loc, (lang, key)


    # 2026-12-09: 국립 과학 아카데미 (1개당 +2%, 180일, 한 번에 하나)
    assert "SOV_national_academy_of_sciences_research_increase = 0.02" in history
    assert "SOV_national_academy_of_sciences_construction_time = 180" in history
    sov_decisions = (ROOT / "common/decisions/SOV.txt").read_text(encoding="utf-8")
    flag = "SOV_FYW_academy_under_construction_flag"
    assert sov_decisions.count(f"NOT = {{ has_country_flag = {flag} }}") == 18
    assert sov_decisions.count(f"set_country_flag = {flag}") == 18
    assert sov_decisions.count(f"clr_country_flag = {flag}") == 18


if __name__ == "__main__":
    main()
