#!/usr/bin/env bash
set -euo pipefail

mod_root=$(cd "$(dirname "$0")/.." && pwd)
decisions="$mod_root/common/decisions/buffed_puppets_decisions.txt"
ideas="$mod_root/common/ideas/buffed_puppets_ideas.txt"
effects="$mod_root/common/scripted_effects/buffed_puppets_scripted_effects.txt"
dynamic_modifiers="$mod_root/common/dynamic_modifiers/buffed_puppets_dynamic_modifiers.txt"
triggers="$mod_root/common/scripted_triggers/buffed_puppets_scripted_triggers.txt"

while IFS= read -r -d '' file; do
	awk '
		{
			line = $0
			sub(/#.*/, "", line)
			depth += gsub(/{/, "{", line) - gsub(/}/, "}", line)
			if (depth < 0) exit 1
		}
		END { if (depth != 0) exit 1 }
	' "$file"
done < <(find "$mod_root/common" "$mod_root/events" -type f -name '*.txt' -print0)

test "$(rg -c '^\s*buffed_puppets_(develop_capital_resources|develop_overlord_resources|invest_civilian_factory|invest_military_factory|invest_dockyard|share_army_experience|share_navy_experience|share_air_experience) = ' "$decisions")" -eq 8
test "$(rg -c '^\s*cost = 25$' "$decisions")" -eq 1
test "$(rg -c '^\s*cost = 50$' "$decisions")" -eq 7
test "$(rg -c '^\s*days_remove = 365$' "$decisions")" -eq 4
test "$(rg -c '^\s*days_remove = 180$' "$decisions")" -eq 3
test "$(rg -c '^\s*days_re_enable = 300$' "$decisions")" -eq 1
test "$(rg -c 'buffed_puppets_start_subject_investment = yes' "$decisions")" -eq 7
test "$(rg -c 'buffed_puppets_finish_subject_investment = yes' "$decisions")" -eq 14
! rg -q 'buffed_puppets_expand_(resource_rebalancing|manpower_administration|factory_administration)' "$decisions"
rg -q 'add_offsite_building = \{ type = industrial_complex level = 1 \}' "$decisions"
rg -q 'add_offsite_building = \{ type = arms_factory level = 1 \}' "$decisions"
rg -q 'add_offsite_building = \{ type = dockyard level = 1 \}' "$decisions"
rg -q 'OVERLORD = \{ army_experience = 100 \}' "$decisions"
rg -q 'OVERLORD = \{ navy_experience = 100 \}' "$decisions"
rg -q 'OVERLORD = \{ air_experience = 100 \}' "$decisions"
rg -q 'value = 3' "$triggers"
rg -q 'compare = less_than' "$triggers"
rg -q 'var = buffed_puppets_overlord_active_investments' "$triggers"
test "$(rg -c 'buffed_puppets_recount_overlord_investments = yes' "$effects")" -eq 2
rg -q 'buffed_puppets_recount_overlord_investments = yes' "$mod_root/common/on_actions/buffed_puppets_on_actions.txt"
rg -q 'buffed_puppets_has_tier_buff = yes' "$triggers"
rg -q 'production_lack_of_resource_penalty_factor = 1.00' "$ideas"
rg -q 'navy_submarine_attack_factor = -0.25' "$ideas"
rg -q 'convoy_raiding_efficiency_factor = -0.50' "$ideas"
! rg -q 'local_resources_factor = -(0.70|0.90)' "$ideas"

! rg -q 'cic_to_overlord_factor = 0.25|mic_to_overlord_factor = 0.10' "$ideas"
rg -q '^buffed_puppets_factory_sharing_safeguard = ' "$dynamic_modifiers"
rg -q 'cic_to_overlord_factor = buffed_puppets_cic_to_overlord_factor' "$dynamic_modifiers"
rg -q 'mic_to_overlord_factor = buffed_puppets_mic_to_overlord_factor' "$dynamic_modifiers"
test "$(rg -c 'buffed_puppets_apply_factory_sharing_safeguard = yes' "$effects")" -eq 2
test "$(rg -c 'has_autonomy_state = autonomy_collaboration_government' "$effects")" -eq 2
# set_autonomy runs only from the initial buff, never from daily normalisation.
test "$(rg -c 'set_autonomy = \{' "$effects")" -eq 1
test "$(rg -c 'buffed_puppets_integrate_subject_autonomy = yes' "$effects")" -eq 1
awk '/^buffed_puppets_normalize_buff = \{/,/^}/' "$effects" | rg -q 'set_autonomy|integrate_subject_autonomy' && exit 1
awk '/^buffed_puppets_apply_factory_sharing_safeguard = \{/,/^}/' "$effects" | rg -q 'set_autonomy' && exit 1
test "$(rg -c '^\s*autonomy_state = autonomy_integrated_puppet' "$effects")" -eq 1
test "$(rg -c 'value = -0.50' "$effects")" -eq 3
rg -q 'freedom_level = 0' "$effects"
rg -q 'end_wars = no' "$effects"
rg -q 'end_civil_wars = no' "$effects"

for language in english korean; do
	loc="$mod_root/localisation/$language/buffed_puppets_l_${language}.yml"
	for key in develop_capital_resources develop_overlord_resources invest_civilian_factory invest_military_factory invest_dockyard share_army_experience share_navy_experience share_air_experience; do
		rg -q "^ buffed_puppets_${key}:" "$loc"
	done
	rg -q '^ buffed_puppets_factory_sharing_safeguard:' "$loc"
done
