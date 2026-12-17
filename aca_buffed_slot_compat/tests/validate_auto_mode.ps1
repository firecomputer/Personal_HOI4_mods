$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$decisionPath = Join-Path $root 'common\decisions\zsgs_industrial_planner_decisions.txt'
$eventPath = Join-Path $root 'events\zsgs_industrial_planner_events.txt'
$autoEffectPath = Join-Path $root 'common\scripted_effects\zsgs_industrial_planner_auto_effects.txt'
$horizonEffectPath = Join-Path $root 'common\scripted_effects\zsgs_industrial_planner_horizon_effects.txt'
$plannerEffectPath = Join-Path $root 'common\scripted_effects\zsgs_industrial_planner_effects.txt'
$triggerPath = Join-Path $root 'common\scripted_triggers\zsgs_industrial_planner_triggers.txt'
$onActionPath = Join-Path $root 'common\on_actions\zsgs_industrial_planner_auto_on_actions.txt'
$zhPath = Join-Path $root 'localisation\simp_chinese\zsgs_industrial_planner_l_simp_chinese.yml'
$enPath = Join-Path $root 'localisation\english\zsgs_industrial_planner_l_english.yml'
$descriptorPath = Join-Path $root 'descriptor.mod'
$launcherPath = Join-Path (Split-Path -Parent $root) 'OGAS_Automatic_Industrial_Planner.mod'
$markerGfxPath = Join-Path $root 'interface\zsgs_industrial_planner_markers.gfx'
$infraForbiddenPath = Join-Path $root 'gfx\interface\zsgs_ip\infra_forbidden.tga'
$infraAllowedPath = Join-Path $root 'gfx\interface\zsgs_ip\infra_allowed.tga'
$soundEffectsPath = Join-Path $root 'sound\soundeffects.asset'

function Assert-Contains {
	param([string]$Text, [string]$Pattern, [string]$Message)
	if ($Text -notmatch $Pattern) { throw $Message }
}

$required = @(
	$decisionPath, $eventPath, $autoEffectPath, $horizonEffectPath,
	$plannerEffectPath, $triggerPath, $onActionPath, $zhPath, $enPath, $descriptorPath,
	$launcherPath, $markerGfxPath, $infraForbiddenPath, $infraAllowedPath,
	$soundEffectsPath
)
foreach ($path in $required) {
	if (-not (Test-Path -LiteralPath $path)) { throw "Required file missing: $path" }
}

$decision = Get-Content -Raw -LiteralPath $decisionPath
$event = Get-Content -Raw -LiteralPath $eventPath
$auto = Get-Content -Raw -LiteralPath $autoEffectPath
$horizon = Get-Content -Raw -LiteralPath $horizonEffectPath
$planner = Get-Content -Raw -LiteralPath $plannerEffectPath
$trigger = Get-Content -Raw -LiteralPath $triggerPath
$onAction = Get-Content -Raw -LiteralPath $onActionPath
$zh = Get-Content -Raw -Encoding UTF8 -LiteralPath $zhPath
$en = Get-Content -Raw -Encoding UTF8 -LiteralPath $enPath
$descriptor = Get-Content -Raw -Encoding UTF8 -LiteralPath $descriptorPath
$launcher = Get-Content -Raw -Encoding UTF8 -LiteralPath $launcherPath
$markerGfx = Get-Content -Raw -LiteralPath $markerGfxPath
$soundEffects = Get-Content -Raw -LiteralPath $soundEffectsPath

$decisionKeys = @(
	'zsgs_ip_enable_auto_mode', 'zsgs_ip_auto_prefer_civ',
	'zsgs_ip_auto_prefer_mil', 'zsgs_ip_auto_status',
	'zsgs_ip_auto_show_guide',
	'zsgs_ip_auto_use_short_horizon', 'zsgs_ip_auto_use_long_horizon',
	'zsgs_ip_auto_recalculate_now', 'zsgs_ip_reset_construction_tracking',
	'zsgs_ip_show_state_infra_controls',
	'zsgs_ip_hide_state_infra_controls', 'zsgs_ip_state_disable_auto_infra',
	'zsgs_ip_state_enable_auto_infra', 'zsgs_ip_disable_auto_mode'
)
foreach ($key in $decisionKeys) {
	Assert-Contains $decision "(?m)^\s*$key\s*=\s*\{" "Automatic decision missing: $key"
	Assert-Contains $zh "(?m)^\s*${key}:" "Chinese localisation missing: $key"
	Assert-Contains $en "(?m)^\s*${key}:" "English localisation missing: $key"
}

Assert-Contains $onAction 'on_daily\s*=\s*\{' 'Daily on_action is missing.'
Assert-Contains $onAction 'has_country_flag\s*=\s*zsgs_ip_auto_enabled' 'Daily automation must remain opt-in.'
Assert-Contains $onAction 'zsgs_industrial_planner\.11' 'Daily automation must call event .11.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.10[\s\S]*?days\s*=\s*30' 'Full automatic planning must renew the 30-day cycle.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.10[\s\S]*?zsgs_ip_prepare_auto_horizon\s*=\s*yes[\s\S]*?zsgs_ip_calculate_auto_horizon_plan\s*=\s*yes' 'Monthly refresh must calculate finite-horizon plans.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.10[\s\S]*?zsgs_ip_run_daily_spare_line_refill\s*=\s*yes' 'Monthly refresh must refill after recalculation.'
Assert-Contains $decision 'zsgs_ip_auto_recalculate_now[\s\S]*?zsgs_ip_reset_construction_tracking\s*=\s*\{[\s\S]*?visible\s*=\s*\{\s*has_country_flag\s*=\s*zsgs_ip_auto_enabled\s*\}[\s\S]*?zsgs_industrial_planner\.7' 'Deleted-construction recovery must be a visible automatic-mode decision with confirmation.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.7[\s\S]*?zsgs_ip_reset_construction_tracking\s*=\s*yes[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.10\s*\}' 'Recovery confirmation must clear stale tracking and immediately run the full automatic recalculation.'
Assert-Contains $zh '(?m)^\s*zsgs_ip_reset_construction_tracking:\s*"误删建筑后恢复队列"' 'Chinese recovery decision must use the player-facing deleted-construction label.'
Assert-Contains $en '(?m)^\s*zsgs_ip_reset_construction_tracking:\s*"Recover After Deleted Construction"' 'English recovery decision label is missing.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.10[\s\S]*?zsgs_ip_auto_available_civs\s*=\s*num_of_civilian_factories_available_for_projects' 'Full automatic recalculation must read construction-eligible civilian factories.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.11[\s\S]*?zsgs_ip_tick_auto_route_commitments\s*=\s*yes' 'Daily dispatcher must advance fixed route deadlines.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.11[\s\S]*?zsgs_ip_run_daily_spare_line_refill\s*=\s*yes' 'Daily dispatcher must fill spare construction capacity.'
Assert-Contains $decision 'zsgs_ip_enable_auto_mode\s*=\s*\{[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.12\s*\}' 'Initial enable decision must open the guide before enabling automation.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.12[\s\S]*?zsgs_industrial_planner\.12\.a[\s\S]*?zsgs_ip_auto_horizon_long[\s\S]*?zsgs_industrial_planner\.12\.b[\s\S]*?zsgs_ip_auto_horizon_short[\s\S]*?zsgs_industrial_planner\.12\.c[\s\S]*?zsgs_ip_auto_priority_mil' 'Guide event must offer long civilian, short civilian, and military startup modes.'
Assert-Contains $zh 'zsgs_industrial_planner\.12\.desc:.*民工长期规划.*§G1000天§!.*1000天内累计获得的可用民工天数.*民工短期规划.*§G180天§!.*未来半年的快速投产.*军工模式.*尽快增加军用工厂' 'Chinese startup guide must focus on the purpose and tradeoffs of all three modes, with visible horizon values.'
Assert-Contains $en 'zsgs_industrial_planner\.12\.desc:.*Long-Term Civilian Planning.*§G1000 Days§!.*cumulative usable civilian-factory days over 1000 days.*Short-Term Civilian Planning.*§G180 Days§!.*rapid output over the next six months.*Military Mode.*rapid expansion of arms-factory capacity' 'English startup guide must focus on the purpose and tradeoffs of all three modes, with visible horizon values.'
Assert-Contains $zh 'zsgs_industrial_planner\.12\.a:.*§G1000天§![\s\S]*?zsgs_industrial_planner\.12\.b:.*§G180天§!' 'Chinese event options must highlight both planning horizons in green.'
Assert-Contains $en 'zsgs_industrial_planner\.12\.a:.*§G1000 Days§![\s\S]*?zsgs_industrial_planner\.12\.b:.*§G180 Days§!' 'English event options must highlight both planning horizons in green.'
if ($zh -match 'zsgs_industrial_planner\.12\.c:\s*"[^"\r\n]*绝不建设基建') { throw 'Chinese military event option must not include the removed infrastructure parenthetical.' }
if ($en -match 'zsgs_industrial_planner\.12\.c:\s*"[^"\r\n]*Never Builds Infrastructure') { throw 'English military event option must not include the removed infrastructure parenthetical.' }
Assert-Contains $decision 'zsgs_ip_auto_show_guide\s*=\s*\{[\s\S]*?zsgs_industrial_planner\.12' 'Enabled automation must provide a decision that reopens the full guide and mode selector.'
Assert-Contains $decision 'zsgs_ip_auto_prefer_civ\s*=\s*\{[\s\S]*?set_country_flag\s*=\s*zsgs_ip_auto_horizon_long' 'Long-term civilian switch is incomplete.'
Assert-Contains $decision 'zsgs_ip_auto_use_short_horizon\s*=\s*\{[\s\S]*?set_country_flag\s*=\s*zsgs_ip_auto_priority_civ[\s\S]*?set_country_flag\s*=\s*zsgs_ip_auto_horizon_short' 'Short-term civilian switch is incomplete.'
Assert-Contains $decision 'zsgs_ip_auto_prefer_mil\s*=\s*\{[\s\S]*?set_country_flag\s*=\s*zsgs_ip_auto_priority_mil' 'Military switch is incomplete.'

Assert-Contains $horizon 'zsgs_ip_auto_horizon_days\s*=\s*1000' 'Long-term horizon must be 1000 days.'
Assert-Contains $horizon 'zsgs_ip_auto_horizon_days\s*=\s*180' 'Short-term horizon must be 180 days.'
Assert-Contains $horizon 'zsgs_ip_h_target\s+value\s*=\s*6\s+compare\s*=\s*less_than' 'Horizon search must enumerate infrastructure targets through level 5.'
Assert-Contains $horizon 'zsgs_ip_h_factory_iterations\s+value\s*=\s*72\s+compare\s*=\s*less_than' 'Horizon search must safely enumerate all current slots.'
Assert-Contains $horizon 'zsgs_ip_h_factory_days\s*=\s*10800' 'Horizon search must use the current civilian-factory cost.'
Assert-Contains $horizon 'zsgs_ip_h_next_infra_days\s*=\s*6000' 'Horizon search must use the current infrastructure cost.'
Assert-Contains $horizon 'zsgs_ip_h_factory_contribution\s*=\s*ROOT\.zsgs_ip_auto_horizon_days[\s\S]*?zsgs_ip_h_factory_contribution\s*=\s*zsgs_ip_h_route_elapsed' 'Route value must be cumulative usable factory-days inside the horizon.'
Assert-Contains $horizon 'zsgs_ip_h_route_value\s+value\s*=\s*zsgs_ip_auto_plan_direct_value\s+compare\s*=\s*greater_than' 'Infrastructure must beat the direct-build baseline.'
Assert-Contains $horizon 'zsgs_ip_h_payback_factories\s*=\s*zsgs_ip_h_factory_iterations' 'Routes must record the first factory count that repays their delay.'
Assert-Contains $planner 'zsgs_ip_apply_auto_slot_projection\s*=\s*\{[\s\S]*?zsgs_ip_auto_horizon_long[\s\S]*?concentrated_industry4[\s\S]*?zsgs_ip_projection_bonus\s*=\s*0\.40[\s\S]*?zsgs_ip_project_slots_40[\s\S]*?concentrated_industry5[\s\S]*?zsgs_ip_projection_bonus\s*=\s*0\.20' 'Long-term automation must project two further industry-tech slot tiers, capped at tier 5.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.10[\s\S]*?zsgs_ip_apply_auto_slot_projection\s*=\s*yes' 'Monthly automation must apply the dedicated two-tech projection.'
Assert-Contains $horizon 'zsgs_ip_h_planning_slots\s*=\s*zsgs_ip_current_slots[\s\S]*?zsgs_ip_auto_horizon_long[\s\S]*?zsgs_ip_h_planning_slots\s*=\s*zsgs_ip_projected_slots' 'Long-term routes must use projected slots while short-term routes retain current slots.'
Assert-Contains $horizon 'zsgs_ip_h_slots_remaining\s*=\s*zsgs_ip_h_planning_slots' 'The 1000-day simulation must enumerate the selected current/projected slot budget.'

Assert-Contains $auto 'zsgs_ip_auto_queue_building_limit\s*=\s*zsgs_ip_auto_line_count[\s\S]*?zsgs_ip_auto_queue_building_limit\s*=\s*zsgs_ip_auto_reserve_buildings' 'Queue cap must remain construction lines plus one reserve item.'
Assert-Contains $auto 'zsgs_ip_run_daily_spare_line_refill\s*=\s*\{[\s\S]*?zsgs_ip_auto_available_civs\s*=\s*num_of_civilian_factories_available_for_projects' 'Daily refill must use construction-eligible civilian factories.'
Assert-Contains $auto 'zsgs_ip_auto_queue_capacity_remaining\s*=\s*zsgs_ip_auto_tracked_buildings' 'Queue cap must subtract every ACA-tracked building so mode switches fill only real vacancies.'
Assert-Contains $auto 'zsgs_ip_auto_tracked_civ_buildings[\s\S]*?zsgs_ip_auto_tracked_mil_buildings[\s\S]*?zsgs_ip_auto_tracked_infra_buildings[\s\S]*?zsgs_ip_auto_current_mode_tracked_buildings' 'Daily audit must retain separate civilian, military, and infrastructure counts for safe mode switching.'
Assert-Contains $trigger 'zsgs_ip_auto_current_mode_state_open\s*=\s*\{[\s\S]*?zsgs_ip_mode_civ[\s\S]*?zsgs_ip_tracked_civ_outstanding[\s\S]*?zsgs_ip_tracked_infra_outstanding[\s\S]*?zsgs_ip_mode_mil[\s\S]*?zsgs_ip_tracked_mil_outstanding' 'State availability must ignore only the previous mode while blocking duplicate current-mode packages.'
Assert-Contains $auto 'zsgs_ip_select_best_auto_candidate\s*=\s*\{[\s\S]*?zsgs_ip_auto_current_mode_state_open\s*=\s*yes' 'Candidate selection must use mode-aware state availability.'
Assert-Contains $auto 'zsgs_ip_execute_automatic_package\s*=\s*\{[\s\S]*?zsgs_ip_auto_current_mode_state_open\s*=\s*yes' 'Final execution must recheck mode-aware state availability.'
Assert-Contains $auto 'zsgs_ip_auto_max_infra_lines\s*=\s*0[\s\S]*?zsgs_ip_auto_infra_cap_counter\s*=\s*zsgs_ip_auto_line_count[\s\S]*?zsgs_ip_auto_factory_line_reserve\s*=\s*zsgs_ip_auto_line_count' 'Infrastructure concurrency must be limited to roughly one third while reserving a factory line.'
Assert-Contains $auto 'zsgs_ip_auto_active_infra_lines\s+value\s*=\s*zsgs_ip_auto_max_infra_lines\s+compare\s*=\s*less_than' 'Infrastructure candidates must honor the national infrastructure-line limit.'
if ($auto -match 'zsgs_ip_auto_filling_reserve') { throw 'The removed reserve-only factory override must not return.' }
if ($auto -match 'zsgs_ip_auto_route_factories_remaining\s+value\s*=\s*zsgs_ip_current_slots\s+compare\s*=\s*greater_than') { throw 'Projected route debt must not be clipped to currently unlocked slots.' }
if ($planner -match 'concentrated_industry_[abcd]|dispersed_industry_[abcd]') { throw 'Undefined optional industry technologies must not be referenced in the base-game planner.' }
Assert-Contains $auto 'has_state_flag\s*=\s*zsgs_ip_auto_route_active[\s\S]*?zsgs_ip_auto_candidate_priority\s*=\s*2' 'Committed routes must finish before new discretionary routes.'
Assert-Contains $horizon 'zsgs_ip_auto_plan_direct_first_factory_days\s*=\s*zsgs_ip_h_direct_factory_days' 'Monthly planning must preserve the direct next-factory duration for unbiased national selection.'
Assert-Contains $auto 'zsgs_ip_auto_candidate_commitment_target\s*=\s*zsgs_ip_auto_plan_target' 'New infrastructure candidates must retain the full monthly target.'
Assert-Contains $auto 'zsgs_ip_auto_candidate_value\s*=\s*ROOT\.zsgs_ip_auto_horizon_days[\s\S]*?subtract_from_variable\s*=\s*\{\s*zsgs_ip_auto_candidate_value\s*=\s*zsgs_ip_auto_plan_direct_first_factory_days\s*\}' 'Unstarted civilian candidates must be ranked by the next factory contribution instead of raw total state output.'
Assert-Contains $auto 'zsgs_ip_auto_gain_per_slot\s*=\s*zsgs_ip_auto_plan_gain[\s\S]*?divide_temp_variable\s*=\s*\{\s*zsgs_ip_auto_gain_per_slot\s*=\s*zsgs_ip_auto_plan_slots\s*\}[\s\S]*?add_to_variable\s*=\s*\{\s*zsgs_ip_auto_candidate_value\s*=\s*zsgs_ip_auto_gain_per_slot\s*\}' 'Profitable infrastructure gain must be normalized by the same slot budget used by the horizon simulation.'
if ($auto -match 'set_variable\s*=\s*\{\s*zsgs_ip_auto_candidate_value\s*=\s*zsgs_ip_auto_plan_(?:value|direct_value)\s*\}') { throw 'National candidate ranking must not compare raw whole-state horizon totals.' }
$regressionA = 1000 - (10800 / (75 * (1 + 4 * 0.2)))
$regressionB = 1000 - (10800 / (75 * (1 + 3 * 0.2)))
if ($regressionA -le $regressionB) { throw '80% infrastructure with three slots must outrank 60% infrastructure with four slots for the next direct civilian factory.' }
Assert-Contains $auto 'zsgs_ip_auto_candidate_target\s*=\s*zsgs_ip_effective_infra[\s\S]*?zsgs_ip_auto_candidate_target\s*=\s*1' 'A physical infrastructure package must add only the next level.'
Assert-Contains $auto 'add_building_construction\s*=\s*\{\s*type\s*=\s*infrastructure\s+level\s*=\s*1' 'Automatic infrastructure must queue one level at a time.'
Assert-Contains $auto 'set_state_flag\s*=\s*zsgs_ip_auto_route_active[\s\S]*?zsgs_ip_auto_route_target\s*=\s*zsgs_ip_auto_candidate_commitment_target[\s\S]*?zsgs_ip_auto_route_days_remaining\s*=\s*ROOT\.zsgs_ip_auto_horizon_days' 'Starting infrastructure must create a fixed route commitment.'
Assert-Contains $auto 'add_building_construction\s*=\s*\{\s*type\s*=\s*industrial_complex\s+level\s*=\s*1' 'Civilian packages must add one factory at a time.'
Assert-Contains $auto 'has_country_flag\s*=\s*zsgs_ip_mode_mil[\s\S]*?zsgs_ip_auto_per_factory_work\s*=\s*7200' 'Military mode must use military-factory cost.'
Assert-Contains $auto 'zsgs_ip_mil_total_speed' 'Military selection must include national and state military construction modifiers.'
Assert-Contains $auto 'zsgs_ip_infra_total_speed' 'Civilian route selection must include infrastructure construction modifiers.'
Assert-Contains $auto 'zsgs_ip_civ_total_speed' 'Civilian route selection must include civilian construction modifiers.'
Assert-Contains $auto 'NOT\s*=\s*\{\s*has_state_flag\s*=\s*zsgs_ip_no_auto_infra\s*\}' 'Infrastructure construction must honor state prohibition.'
Assert-Contains $auto 'zsgs_ip_auto_candidate_priority\s+value\s*=\s*ROOT\.zsgs_ip_auto_best_priority\s+compare\s*=\s*greater_than[\s\S]*?zsgs_ip_auto_candidate_value\s+value\s*=\s*ROOT\.zsgs_ip_auto_best_value\s+compare\s*=\s*greater_than' 'National selection must compare commitment priority and horizon value.'
Assert-Contains $auto 'for_each_scope_loop\s*=\s*\{\s*array\s*=\s*zsgs_ip_auto_best_state_array' 'Only the nationally selected state may be queued.'
Assert-Contains $planner 'zsgs_ip_completed_route_civs[\s\S]*?zsgs_ip_auto_route_factories_remaining' 'Completed civilian factories must repay committed route debt.'
Assert-Contains $planner 'zsgs_ip_reset_construction_tracking\s*=\s*\{[\s\S]*?zsgs_ip_clear_auto_route_commitment\s*=\s*yes' 'Tracking reset must clear route commitments.'
Assert-Contains $planner 'zsgs_ip_release_military_tracking\s*=\s*\{[\s\S]*?zsgs_ip_tracked_mil_outstanding\s*=\s*0[\s\S]*?zsgs_ip_tracked_mil_level_observed\s*=\s*building_level@arms_factory' 'Leaving military mode must release stale military tracking after player cancellation.'
Assert-Contains $planner 'zsgs_ip_release_civilian_tracking\s*=\s*\{[\s\S]*?zsgs_ip_tracked_civ_outstanding\s*=\s*0[\s\S]*?zsgs_ip_tracked_infra_outstanding\s*=\s*0[\s\S]*?zsgs_ip_clear_auto_route_commitment\s*=\s*yes' 'Leaving civilian mode must release civilian, infrastructure, and route tracking.'
Assert-Contains $planner 'zsgs_ip_handoff_to_long_civilian\s*=\s*\{[\s\S]*?zsgs_ip_auto_priority_mil[\s\S]*?zsgs_ip_release_military_tracking[\s\S]*?zsgs_ip_auto_horizon_short[\s\S]*?zsgs_ip_release_civilian_tracking' 'Long civilian handoff must recover both Military-to-Long and Short-to-Long transitions.'
Assert-Contains $planner 'zsgs_ip_handoff_to_short_civilian\s*=\s*\{[\s\S]*?zsgs_ip_auto_priority_mil[\s\S]*?zsgs_ip_release_military_tracking[\s\S]*?zsgs_ip_auto_horizon_long[\s\S]*?zsgs_ip_release_civilian_tracking' 'Short civilian handoff must recover both Military-to-Short and Long-to-Short transitions.'
Assert-Contains $planner 'zsgs_ip_handoff_to_military\s*=\s*\{[\s\S]*?zsgs_ip_auto_priority_civ[\s\S]*?zsgs_ip_release_civilian_tracking' 'Military handoff must release civilian and infrastructure tracking.'
Assert-Contains $decision 'zsgs_ip_auto_prefer_civ\s*=\s*\{[\s\S]*?zsgs_ip_handoff_to_long_civilian\s*=\s*yes[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.10' 'Switching to long civilian mode must always run its handoff before recalculation.'
Assert-Contains $decision 'zsgs_ip_auto_use_short_horizon\s*=\s*\{[\s\S]*?zsgs_ip_handoff_to_short_civilian\s*=\s*yes[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.10' 'Switching to short civilian mode must always run its handoff before recalculation.'
Assert-Contains $decision 'zsgs_ip_auto_prefer_mil\s*=\s*\{[\s\S]*?zsgs_ip_handoff_to_military\s*=\s*yes[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.10' 'Switching to military mode must always run its handoff before recalculation.'
Assert-Contains $event 'id\s*=\s*zsgs_industrial_planner\.12[\s\S]*?zsgs_industrial_planner\.12\.a[\s\S]*?zsgs_ip_handoff_to_long_civilian[\s\S]*?zsgs_industrial_planner\.12\.b[\s\S]*?zsgs_ip_handoff_to_short_civilian[\s\S]*?zsgs_industrial_planner\.12\.c[\s\S]*?zsgs_ip_handoff_to_military' 'Guide-event mode switches must use all three cancellation-safe handoffs.'
if (($decision + $event + $planner + $auto) -match 'zsgs_ip_auto_mode_tracking_handoff_used') { throw 'Mode-switch recovery must never be limited to a one-time handoff.' }
Assert-Contains $auto 'zsgs_ip_auto_tracking_handoff_migrated[\s\S]*?zsgs_ip_auto_other_mode_tracked_buildings[\s\S]*?zsgs_ip_release_military_tracking[\s\S]*?zsgs_ip_release_civilian_tracking[\s\S]*?zsgs_ip_audit_auto_lines\s*=\s*yes' 'Upgraded saves must still recover stale opposite-mode counters before calculating capacity.'
Assert-Contains $decision 'zsgs_ip_state_disable_auto_infra\s*=\s*\{[\s\S]*?zsgs_ip_clear_auto_route_commitment\s*=\s*yes' 'Forbidding infrastructure must discard that state route tail.'

Assert-Contains $markerGfx 'GFX_zsgs_ip_infra_forbidden[\s\S]*?infra_forbidden\.tga' 'Forbidden-infrastructure sprite is missing.'
Assert-Contains $markerGfx 'GFX_zsgs_ip_infra_allowed[\s\S]*?infra_allowed\.tga' 'Allowed-infrastructure sprite is missing.'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $infraForbiddenPath).Hash -eq (Get-FileHash -Algorithm SHA256 -LiteralPath $infraAllowedPath).Hash) {
	throw 'Allowed and forbidden infrastructure icons must remain visually distinct.'
}
Assert-Contains $soundEffects 'soundeffect\s*=\s*\{\s*name\s*=\s*"construction"[\s\S]*?volume\s*=\s*0(?:\D|$)' 'Construction queue sound must remain muted.'
Assert-Contains $soundEffects 'name\s*=\s*"building_sabotaged"' 'Sound override must preserve the vanilla registry.'

function Get-HorizonPlan {
	param(
		[int]$Horizon,
		[int]$Slots,
		[int]$CurrentInfrastructure,
		[double]$LineOutput = 75.0,
		[double]$CivilianSpeed = 1.0,
		[double]$InfrastructureSpeed = 1.0
	)
	$directFactoryDays = 10800.0 / $CivilianSpeed / (1.0 + 0.2 * $CurrentInfrastructure) / $LineOutput
	$directValue = 0.0
	for ($n = 1; $n -le $Slots; $n++) {
		$completion = $n * $directFactoryDays
		if ($completion -lt $Horizon) { $directValue += $Horizon - $completion }
	}
	$best = [pscustomobject]@{ Target = $CurrentInfrastructure; Value = $directValue; Payback = 0 }
	$infraPrefix = 0.0
	for ($target = $CurrentInfrastructure + 1; $target -le 5; $target++) {
		$infraPrefix += 6000.0 / $InfrastructureSpeed / (1.0 + 0.2 * ($target - 1)) / $LineOutput
		$factoryDays = 10800.0 / $CivilianSpeed / (1.0 + 0.2 * $target) / $LineOutput
		$routeValue = 0.0
		$partialDirectValue = 0.0
		$payback = 0
		$completed = 0
		for ($n = 1; $n -le $Slots; $n++) {
			$routeCompletion = $infraPrefix + $n * $factoryDays
			$directCompletion = $n * $directFactoryDays
			if ($routeCompletion -lt $Horizon) { $routeValue += $Horizon - $routeCompletion; $completed++ }
			if ($directCompletion -lt $Horizon) { $partialDirectValue += $Horizon - $directCompletion }
			if ($payback -eq 0 -and $routeValue -gt $partialDirectValue) { $payback = $n }
		}
		if ($payback -gt 0 -and $completed -ge $payback -and $routeValue -gt $directValue -and $routeValue -gt $best.Value) {
			$best = [pscustomobject]@{ Target = $target; Value = $routeValue; Payback = $payback }
		}
	}
	return $best
}

$shortPlan = Get-HorizonPlan -Horizon 180 -Slots 12 -CurrentInfrastructure 1
if ($shortPlan.Target -ne 1) { throw 'Six-month fixture must reject infrastructure that delays usable civilian output.' }
$plainLongPlan = Get-HorizonPlan -Horizon 1000 -Slots 12 -CurrentInfrastructure 1
if ($plainLongPlan.Target -ne 4 -or $plainLongPlan.Payback -le 0) { throw 'The 1000-day plain fixture must accept its profitable route to infrastructure level 4.' }
$buffedLongPlan = Get-HorizonPlan -Horizon 1000 -Slots 12 -CurrentInfrastructure 1 -InfrastructureSpeed 1.5
if ($buffedLongPlan.Target -ne 5 -or $buffedLongPlan.Payback -le 0) { throw 'The 1000-day infrastructure-buff fixture must accept the profitable full route to level 5.' }
$cappedPlan = Get-HorizonPlan -Horizon 1000 -Slots 2 -CurrentInfrastructure 1 -InfrastructureSpeed 2.0
if ($cappedPlan.Target -ne 1) { throw 'Low current slot capacity must prevent an otherwise attractive infrastructure route.' }
$sovietCurrentSlotsPlan = Get-HorizonPlan -Horizon 1000 -Slots 6 -CurrentInfrastructure 2 -CivilianSpeed 0.85 -InfrastructureSpeed 1.10
$sovietTwoTechPlan = Get-HorizonPlan -Horizon 1000 -Slots 8 -CurrentInfrastructure 2 -CivilianSpeed 0.85 -InfrastructureSpeed 1.10
if ($sovietCurrentSlotsPlan.Target -ne 3) { throw 'Soviet current-slot fixture must retain only its marginal one-level route.' }
if ($sovietTwoTechPlan.Target -ne 5 -or $sovietTwoTechPlan.Payback -ne 7) { throw 'Soviet two-tech fixture must recognize the profitable route through infrastructure level 5.' }

function Get-MaxInfrastructureLines([int]$Lines) {
	if ($Lines -le 1) { return 0 }
	return [Math]::Min($Lines - 1, [Math]::Floor(($Lines + 1) / 3.0))
}
foreach ($fixture in @(
	@{ Lines = 0; Expected = 0 }, @{ Lines = 1; Expected = 0 },
	@{ Lines = 2; Expected = 1 }, @{ Lines = 4; Expected = 1 },
	@{ Lines = 5; Expected = 2 }, @{ Lines = 10; Expected = 3 }
)) {
	if ((Get-MaxInfrastructureLines $fixture.Lines) -ne $fixture.Expected) { throw 'Infrastructure-line-cap regression.' }
}

function Get-QueueBuildingLimit([int]$Lines) {
	if ($Lines -le 0) { return 0 }
	return $Lines + 1
}
foreach ($fixture in @(
	@{ Lines = 0; Expected = 0 }, @{ Lines = 1; Expected = 2 },
	@{ Lines = 2; Expected = 3 }, @{ Lines = 10; Expected = 11 }
)) {
	if ((Get-QueueBuildingLimit $fixture.Lines) -ne $fixture.Expected) { throw 'Queue-cap regression.' }
}

# Regression: starting in military mode fills three entries for a two-line
# country. Switching to civilian must not stack a second full queue. When one
# old project finishes, exactly one replacement vacancy must become available.
$switchLimit = Get-QueueBuildingLimit 2
$militaryQueued = 3
$civilianQueued = 0
$totalQueued = $militaryQueued + $civilianQueued
$civilianCapacityAfterSwitch = [Math]::Max(0, $switchLimit - $totalQueued)
if ($civilianCapacityAfterSwitch -ne 0) { throw 'A full old-mode queue must not create artificial replacement capacity.' }
$militaryQueued--
$totalQueued = $militaryQueued + $civilianQueued
$civilianCapacityAfterVacancy = [Math]::Max(0, $switchLimit - $totalQueued)
if ($civilianCapacityAfterVacancy -ne 1) { throw 'One completed old-mode project must expose exactly one replacement vacancy.' }
$civilianQueued += $civilianCapacityAfterVacancy
if (($militaryQueued + $civilianQueued) -ne $switchLimit) { throw 'Mode-transition refill must stop at the national queue cap.' }

if ($event -match 'instant_build\s*=\s*yes' -or $auto -match 'instant_build\s*=\s*yes') {
	throw 'Automatic mode must never create instant buildings.'
}
foreach ($file in Get-ChildItem -LiteralPath $root -Recurse -File -Include *.txt,*.gui,*.gfx,*.mod) {
	$text = Get-Content -Raw -LiteralPath $file.FullName
	if (([regex]::Matches($text, '\{')).Count -ne ([regex]::Matches($text, '\}')).Count) {
		throw "Unbalanced braces in $($file.FullName)"
	}
	if ($file.Extension -in @('.txt', '.gui', '.gfx') -and $text -match '(?<![A-Za-z0-9_])[-+]?[0-9]+\.[0-9]{6,}(?![0-9])') {
		throw "Runtime numeric literal exceeds five decimals: $($file.FullName) -> $($matches[0])"
	}
}

foreach ($metadata in @($descriptor, $launcher)) {
	Assert-Contains $metadata 'name="ACA：自动建筑助手 \| Automatic Construction Assistant"' 'Metadata title is incorrect.'
	Assert-Contains $metadata 'supported_version="1\.19\.\*"' 'Supported HOI4 version is incorrect.'
}
Assert-Contains $descriptor 'remote_file_id="3789876653"' 'Workshop item ID must be preserved.'
Assert-Contains $launcher 'remote_file_id="3789876653"' 'Launcher Workshop item ID must be preserved.'

Write-Host 'Automatic mode validation passed.'
