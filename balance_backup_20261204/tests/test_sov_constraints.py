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
        "recruitable_population_factor = 0.60",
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
        "supply_consumption_factor = 0.25",
        "out_of_supply_factor = 0.50",
        "attrition = 0.50",
        "army_strength_factor = -0.05",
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

    veteran_army = idea_block(ideas, "SOV_mass_mobilization_veterans")
    for modifier in (
        "army_attack_factor = 0.55",
        "army_defence_factor = 0.55",
        "army_org_factor = 0.35",
        "breakthrough_factor = 0.25",
        "conscription = 0.07",
        "conscription_factor = 0.15",
    ):
        assert modifier in veteran_army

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
        "production_speed_buildings_factor = -0.40",
        "industrial_capacity_factory = -0.35",
        "political_power_factor = -0.30",
        "research_speed_factor = -0.25",
        "stability_factor = -0.10",
    ):
        assert modifier in early_industry

    late_industry = idea_block(ideas, "SOV_five_year_plan_superpower")
    for modifier in (
        "production_speed_buildings_factor = 0.60",
        "industrial_capacity_factory = 0.60",
        "production_factory_max_efficiency_factor = 0.30",
        "research_speed_factor = 0.30",
        "global_building_slots_factor = 0.20",
    ):
        assert modifier in late_industry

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
    assert "NOT = { has_idea = SOV_mass_mobilization_veterans }" in adaptable_army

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
        "SOV_infrastructure_effort_nsb": -3,
        "SOV_finish_the_five_year_plan": -4,
        "SOV_third_five_year_plan": -5,
    }
    for focus_id, amount in expected_industry_refunds.items():
        assert f"SOV_reserved_civilian_factories = {amount}" in focus_block(focuses, focus_id)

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
    assert "add_ideas = SOV_five_year_plan_superpower" in fourth_plan
    assert "SOV_reserved_civilian_factories = 0" in fourth_plan
    assert "remove_dynamic_modifier = { modifier = SOV_planned_economy_burden_dynamic_modifier }" in fourth_plan

    assert "SOV_reserved_civilian_factories = 30" in history
    assert "SOV_reserved_civilian_factories = 5" in history
    assert "add_dynamic_modifier = { modifier = SOV_planned_economy_burden_dynamic_modifier }" in history
    assert "limit = { date < 1939.1.1 }" in history
    assert "add_ideas = SOV_prewar_diplomatic_restraint" in history

    assert "cancel = { date > 1938.12.31 }" in ideas
    assert "can_not_declare_war = yes" in ideas
    assert "can_only_justify_war_on_threat_country = yes" in ideas
    assert "civilian_factory_use = SOV_reserved_civilian_factories" in modifiers

    effects = (ROOT / "common/scripted_effects/zz_sov_planned_economy_effects.txt").read_text()
    assert "check_variable = { SOV_reserved_civilian_factories > 0 }" in effects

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
    ):
        text = path.read_text(encoding="utf-8-sig")
        uncommented = "\n".join(line.split("#", 1)[0] for line in text.splitlines())
        assert uncommented.count("{") == uncommented.count("}"), path


if __name__ == "__main__":
    main()
