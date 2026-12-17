$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$decisionPath = Join-Path $root 'common\decisions\zsgs_industrial_planner_decisions.txt'
$triggerPath = Join-Path $root 'common\scripted_triggers\zsgs_industrial_planner_triggers.txt'
$categoryPath = Join-Path $root 'common\decisions\categories\zsgs_industrial_planner_categories.txt'
$eventPath = Join-Path $root 'events\zsgs_industrial_planner_events.txt'
$effectPath = Join-Path $root 'common\scripted_effects\zsgs_industrial_planner_effects.txt'
$modifierPath = Join-Path $root 'common\dynamic_modifiers\zsgs_industrial_planner_modifiers.txt'
$scriptedLocPath = Join-Path $root 'common\scripted_localisation\zsgs_industrial_planner_scripted_loc.txt'
$guiPath = Join-Path $root 'interface\zsgs_industrial_planner_gui.gui'
$scriptedGuiPath = Join-Path $root 'common\scripted_guis\zsgs_industrial_planner_gui.txt'
$markerGfxPath = Join-Path $root 'interface\zsgs_industrial_planner_markers.gfx'
$zhLocPath = Join-Path $root 'localisation\simp_chinese\zsgs_industrial_planner_l_simp_chinese.yml'
$enLocPath = Join-Path $root 'localisation\english\zsgs_industrial_planner_l_english.yml'
$descriptorPath = Join-Path $root 'descriptor.mod'
$launcherDescriptorPath = Join-Path (Split-Path -Parent $root) 'OGAS_Automatic_Industrial_Planner.mod'
$readmePath = Join-Path $root 'README.md'
$workshopDescriptionPath = Join-Path $root 'workshop_description_bilingual.txt'
$thumbnailPath = Join-Path $root 'thumbnail.png'

$decisionText = Get-Content -Raw -LiteralPath $decisionPath
$triggerText = Get-Content -Raw -LiteralPath $triggerPath
$categoryText = Get-Content -Raw -LiteralPath $categoryPath
$eventText = Get-Content -Raw -LiteralPath $eventPath
$effectText = Get-Content -Raw -LiteralPath $effectPath
$modifierText = Get-Content -Raw -LiteralPath $modifierPath
$scriptedLocText = Get-Content -Raw -LiteralPath $scriptedLocPath
$guiText = Get-Content -Raw -LiteralPath $guiPath
$scriptedGuiText = Get-Content -Raw -LiteralPath $scriptedGuiPath
$markerGfxText = Get-Content -Raw -LiteralPath $markerGfxPath
$zhLoc = Get-Content -Raw -Encoding UTF8 -LiteralPath $zhLocPath
$enLoc = Get-Content -Raw -Encoding UTF8 -LiteralPath $enLocPath
$descriptorText = Get-Content -Raw -Encoding UTF8 -LiteralPath $descriptorPath
$launcherDescriptorText = Get-Content -Raw -Encoding UTF8 -LiteralPath $launcherDescriptorPath
$readmeText = Get-Content -Raw -Encoding UTF8 -LiteralPath $readmePath
$workshopDescriptionText = Get-Content -Raw -Encoding UTF8 -LiteralPath $workshopDescriptionPath

function Assert-Contains($Text, $Pattern, $Message) {
	if ($Text -notmatch $Pattern) { throw $Message }
}

foreach ($metadata in @($descriptorText, $launcherDescriptorText)) {
	Assert-Contains $metadata 'version="1\.26-auto"' 'Release metadata must use version 1.26-auto.'
	Assert-Contains $metadata 'name="ACA：自动建筑助手 \| Automatic Construction Assistant"' 'Release metadata must use the ACA bilingual title.'
	Assert-Contains $metadata 'picture="thumbnail\.png"' 'Release metadata must reference thumbnail.png.'
	Assert-Contains $metadata 'supported_version="1\.19\.\*"' 'Release metadata must support HOI4 1.19.*.'
	foreach ($tag in @('Utilities', 'Gameplay', 'Graphics', 'Map', 'Military')) {
		Assert-Contains $metadata ('"' + $tag + '"') "Release metadata missing Workshop tag $tag."
	}
}
if (-not (Test-Path -LiteralPath $thumbnailPath)) { throw 'Workshop thumbnail.png is missing.' }
if ((Get-Item -LiteralPath $thumbnailPath).Length -gt 1MB) { throw 'Workshop thumbnail.png must remain at or below 1 MB.' }
$thumbnailBytes = [System.IO.File]::ReadAllBytes($thumbnailPath)
if ($thumbnailBytes.Length -lt 26 -or $thumbnailBytes[25] -notin @(2, 6)) {
	throw 'Workshop thumbnail.png must use standard RGB or RGBA color mode, not an indexed palette.'
}

$zhKeys = [regex]::Matches($zhLoc, '(?m)^\s+([A-Za-z0-9_.]+):') | ForEach-Object { $_.Groups[1].Value }
$enKeys = [regex]::Matches($enLoc, '(?m)^\s+([A-Za-z0-9_.]+):') | ForEach-Object { $_.Groups[1].Value }
$missingEnglishKeys = $zhKeys | Where-Object { $_ -notin $enKeys }
$missingChineseKeys = $enKeys | Where-Object { $_ -notin $zhKeys }
if ($missingEnglishKeys) { throw "English localisation missing keys: $($missingEnglishKeys -join ', ')" }
if ($missingChineseKeys) { throw "Chinese localisation missing keys: $($missingChineseKeys -join ', ')" }

$readmeEnglishStart = $readmeText.IndexOf('## English')
if ($readmeEnglishStart -le 0) { throw 'README must place a complete Chinese section before English.' }
if ($readmeText.Substring($readmeEnglishStart) -match '[\u4E00-\u9FFF]') { throw 'README must not mix Chinese text into the English section.' }

$workshopEnglishStart = $workshopDescriptionText.IndexOf('[h1]ACA: Automatic Construction Assistant[/h1]')
if ($workshopEnglishStart -le 0) { throw 'Workshop description must place a complete Chinese section before English.' }
if ($workshopDescriptionText.Length -ge 5000) { throw "Workshop description must stay below 5000 characters; found $($workshopDescriptionText.Length)." }
$workshopUtf8Bytes = [System.Text.Encoding]::UTF8.GetByteCount($workshopDescriptionText)
if ($workshopUtf8Bytes -ge 8000) { throw "Workshop description must stay below Steam's 8000-byte limit; found $workshopUtf8Bytes bytes." }
if ($workshopDescriptionText.Substring($workshopEnglishStart) -match '[\u4E00-\u9FFF]') { throw 'Workshop description must not mix Chinese text into the English section.' }
if ($workshopDescriptionText.Substring(0, $workshopEnglishStart) -notmatch '[\u4E00-\u9FFF]') { throw 'Workshop description Chinese section is missing.' }
Assert-Contains $workshopDescriptionText 'audits vacancies daily' 'Workshop description must document the daily spare-line audit.'
Assert-Contains $workshopDescriptionText 'every 30 days' 'Workshop description must document the 30-day full recalculation.'
Assert-Contains $workshopDescriptionText 'total ACA queue is capped at one building per construction line plus one reserve building' 'Workshop description must document the national queue ceiling and reserve.'
Assert-Contains $workshopDescriptionText 'Every switch among Long Civilian, Short Civilian, and Military clears the previous mode' 'Workshop description must document three-way automatic handoff recovery.'
Assert-Contains $workshopDescriptionText 'Military mode scores all current modifiers but never builds infrastructure' 'Workshop description must document direct-only military automation.'
Assert-Contains $workshopDescriptionText 'Short term: 180 days' 'Workshop description must document the short-term horizon.'
Assert-Contains $workshopDescriptionText 'Long term: 1000 days' 'Workshop description must document the long-term horizon.'
Assert-Contains $workshopDescriptionText 'cumulative usable civilian-factory days inside the horizon' 'Workshop description must document the new optimization objective.'

foreach ($decision in @('zsgs_ip_open_planner', 'zsgs_ip_replan', 'zsgs_ip_replan_due', 'zsgs_ip_replan_overdue', 'zsgs_ip_change_mode')) {
	Assert-Contains $decisionText "$decision\s*=" "Decision $decision is missing."
	Assert-Contains $zhLoc "(?m)^\s*${decision}:" "Chinese localisation missing $decision."
	Assert-Contains $enLoc "(?m)^\s*${decision}:" "English localisation missing $decision."
}

foreach ($decision in @('zsgs_ip_hide_map_markers', 'zsgs_ip_show_map_markers', 'zsgs_ip_disable_construction_confirm', 'zsgs_ip_enable_construction_confirm', 'zsgs_ip_reset_construction_tracking')) {
	Assert-Contains $decisionText "$decision\s*=" "Map marker toggle decision $decision is missing."
	Assert-Contains $zhLoc "(?m)^\s*${decision}:" "Chinese localisation missing $decision."
	Assert-Contains $enLoc "(?m)^\s*${decision}:" "English localisation missing $decision."
}
foreach ($decision in @('zsgs_ip_collapse_plan_details', 'zsgs_ip_expand_plan_details')) {
	Assert-Contains $decisionText "$decision\s*=" "Plan-details fold decision $decision is missing."
	Assert-Contains $zhLoc "(?m)^\s*${decision}:" "Chinese localisation missing $decision."
	Assert-Contains $enLoc "(?m)^\s*${decision}:" "English localisation missing $decision."
}
Assert-Contains $decisionText 'zsgs_ip_collapse_plan_details[\s\S]*?set_country_flag\s*=\s*zsgs_ip_plan_details_collapsed' 'The collapse decision must hide plan details.'
Assert-Contains $decisionText 'zsgs_ip_expand_plan_details[\s\S]*?clr_country_flag\s*=\s*zsgs_ip_plan_details_collapsed' 'The expand decision must restore plan details.'
Assert-Contains $decisionText 'zsgs_ip_hide_map_markers[\s\S]*?set_country_flag\s*=\s*zsgs_ip_map_markers_hidden' 'The hide-marker decision must disable map markers.'
Assert-Contains $decisionText 'zsgs_ip_show_map_markers[\s\S]*?visible\s*=\s*\{\s*always\s*=\s*no\s*\}[\s\S]*?set_country_flag\s*=\s*zsgs_ip_map_markers_hidden' 'The legacy show-marker decision must remain inert and keep markers hidden.'
Assert-Contains $decisionText 'zsgs_ip_hide_map_markers\s*=\s*\{\s*icon\s*=\s*GFX_zsgs_ip_toggle_hide' 'The hide-marker decision needs a dedicated icon.'
Assert-Contains $decisionText 'zsgs_ip_show_map_markers\s*=\s*\{\s*icon\s*=\s*GFX_zsgs_ip_toggle_show' 'The show-marker decision needs a dedicated icon.'
Assert-Contains $decisionText 'zsgs_ip_disable_construction_confirm[\s\S]*?set_country_flag\s*=\s*zsgs_ip_construction_confirm_disabled' 'Routine construction confirmation must be optional.'
Assert-Contains $decisionText 'zsgs_ip_enable_construction_confirm[\s\S]*?clr_country_flag\s*=\s*zsgs_ip_construction_confirm_disabled' 'Routine construction confirmation must be restorable.'
Assert-Contains $decisionText 'zsgs_ip_disable_construction_confirm\s*=\s*\{\s*icon\s*=\s*GFX_zsgs_ip_confirm_disable' 'The disable-confirmation decision needs its own compact icon.'
Assert-Contains $decisionText 'zsgs_ip_enable_construction_confirm\s*=\s*\{\s*icon\s*=\s*GFX_zsgs_ip_confirm_enable' 'The enable-confirmation decision needs its own compact icon.'
Assert-Contains $decisionText 'zsgs_ip_reset_construction_tracking[\s\S]*?zsgs_industrial_planner\.7' 'Queue tracking reset must require a confirmation event.'
Assert-Contains $decisionText 'zsgs_ip_auto_recalculate_now[\s\S]*?zsgs_ip_reset_construction_tracking\s*=\s*\{[\s\S]*?visible\s*=\s*\{\s*has_country_flag\s*=\s*zsgs_ip_auto_enabled\s*\}' 'Queue recovery must be visible in the main automatic category while automation is enabled.'
foreach ($icon in @('confirm_disable', 'confirm_enable', 'tracking_reset')) {
	Assert-Contains $markerGfxText "GFX_zsgs_ip_$icon" "Decision sprite $icon is missing."
	if (-not (Test-Path -LiteralPath (Join-Path $root "gfx\interface\zsgs_ip\$icon.tga"))) { throw "Decision texture $icon is missing." }
}

Assert-Contains $decisionText 'zsgs_ip_open_planner[\s\S]*?zsgs_industrial_planner\.2' 'Opening the planner must show the mode selection event.'
Assert-Contains $decisionText 'zsgs_ip_change_mode[\s\S]*?zsgs_industrial_planner\.2' 'Changing mode must show the mode selection event.'
Assert-Contains $decisionText 'zsgs_ip_replan[\s\S]*?zsgs_industrial_planner\.1' 'Replanning must refresh the selected mode.'
Assert-Contains $decisionText 'zsgs_ip_open_planner[\s\S]*?complete_effect\s*=\s*\{\s*country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.2' 'Opening the manual planner must bypass the obsolete clickable-marker notice.'
Assert-Contains $decisionText 'zsgs_ip_replan[\s\S]*?complete_effect\s*=\s*\{\s*country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.1' 'Manual replanning must bypass the obsolete clickable-marker notice.'
foreach ($key in @('zsgs_industrial_planner.8.t', 'zsgs_industrial_planner.8.desc', 'zsgs_industrial_planner.8.a')) {
	Assert-Contains $zhLoc ([regex]::Escape($key) + ':') "Chinese localisation missing $key."
	Assert-Contains $enLoc ([regex]::Escape($key) + ':') "English localisation missing $key."
}
Assert-Contains $eventText 'country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.2' 'Mode selection event is missing.'
Assert-Contains $eventText 'set_country_flag\s*=\s*zsgs_ip_mode_civ' 'Civilian mode option is missing.'
Assert-Contains $eventText 'set_country_flag\s*=\s*zsgs_ip_mode_mil' 'Military mode option is missing.'
Assert-Contains $eventText 'zsgs_industrial_planner\.1[\s\S]*?immediate\s*=\s*\{\s*hidden_effect\s*=\s*\{' 'Planner calculations must be hidden from the report effect tooltip.'
Assert-Contains $eventText 'hidden_effect\s*=\s*\{\s*set_country_flag\s*=\s*zsgs_ip_map_markers_hidden\s*set_country_flag\s*=\s*zsgs_ip_plan_active' 'Every manual plan must keep the legacy map overlay hidden.'
Assert-Contains $effectText 'zsgs_ip_clear_state_plan_flags\s*=' 'The old state-plan marker cleanup effect is missing.'
Assert-Contains $eventText 'every_owned_state\s*=\s*\{\s*zsgs_ip_clear_state_plan_flags\s*=\s*yes\s*\}[\s\S]*?every_owned_state\s*=\s*\{\s*limit\s*=\s*\{\s*is_owned_and_controlled_by' 'Old state-plan markers must be cleared before recalculation.'

$groups = @('to5', 'to4', 'to3', 'to2', 'to1', 'direct')
foreach ($group in $groups) {
	$key = "zsgs_ip_group_$group"
	Assert-Contains $decisionText "$key\s*=" "Grouped decision $key is missing."
	Assert-Contains $decisionText "$key[\s\S]*?highlight_states_trigger\s*=" "Grouped decision $key must highlight all matching states."
	Assert-Contains $zhLoc "(?m)^\s*${key}:" "Chinese localisation missing $key."
	Assert-Contains $zhLoc "(?m)^\s*${key}_desc:" "Chinese description missing $key."
	Assert-Contains $enLoc "(?m)^\s*${key}:" "English localisation missing $key."
	Assert-Contains $enLoc "(?m)^\s*${key}_desc:" "English description missing $key."
	Assert-Contains $decisionText "$key[\s\S]*?NOT\s*=\s*\{\s*has_country_flag\s*=\s*zsgs_ip_plan_details_collapsed\s*\}" "Grouped decision $key must respect the plan-details fold state."

	$array = "zsgs_ip_group_${group}_states"
	Assert-Contains $eventText "clear_array\s*=\s*$array" "Planning must clear $array."
	Assert-Contains $eventText "add_to_array\s*=\s*\{\s*$array\s*=\s*PREV\s*\}" "Planning must fill $array in sorted order."
	Assert-Contains $eventText "resize_array\s*=\s*\{\s*$array\s*=\s*10\s*\}" "Planning must keep at most ten states in $array."
	Assert-Contains $zhLoc "\[\?$array\^0\.GetName\]" "Chinese report must list state names from $array."

	$markerDecision = "zsgs_ip_map_marker_$group"
	Assert-Contains $decisionText "$markerDecision\s*=\s*\{[\s\S]*?state_target\s*=\s*yes[\s\S]*?on_map_mode\s*=\s*map_only" "Map-only state marker decision is missing for $group."
	Assert-Contains $decisionText "$markerDecision[\s\S]*?target_array\s*=\s*ROOT\.core_states[\s\S]*?target_trigger\s*=" "Map marker $group must target the player's current core states."
	Assert-Contains $decisionText "$markerDecision[\s\S]*?zsgs_ip_map_markers_hidden" "Map marker $group must respect the show/hide toggle."
	Assert-Contains $decisionText "$markerDecision[\s\S]*?available\s*=\s*\{\s*always\s*=\s*yes\s*\}[\s\S]*?complete_effect[\s\S]*?hidden_effect[\s\S]*?zsgs_industrial_planner\.9" "Map marker $group must hide internal effects and dispatch the live construction dialog event."
	Assert-Contains $markerGfxText "GFX_zsgs_ip_map_marker_$group" "Marker sprite is missing for $group."
	$markerTexture = Join-Path $root "gfx\interface\zsgs_ip\marker_$group.tga"
	if (-not (Test-Path -LiteralPath $markerTexture)) { throw "Marker texture is missing for $group." }
}

foreach ($level in 1..5) {
	$warningDecision = "zsgs_ip_map_marker_to${level}_warning"
	Assert-Contains $decisionText "$warningDecision\s*=\s*\{[\s\S]*?state_target\s*=\s*yes[\s\S]*?has_state_flag\s*=\s*zsgs_ip_selected_needs_future_slots" "Warning marker to$level must identify insufficient current slots."
	Assert-Contains $decisionText "$warningDecision[\s\S]*?complete_effect[\s\S]*?hidden_effect[\s\S]*?zsgs_industrial_planner\.9" "Warning marker to$level must hide internals and dispatch the forced risk dialog event."
	Assert-Contains $markerGfxText "GFX_zsgs_ip_map_marker_to${level}_warning" "Warning marker sprite to$level is missing."
	$warningTexture = Join-Path $root "gfx\interface\zsgs_ip\marker_to${level}_warning.tga"
	if (-not (Test-Path -LiteralPath $warningTexture)) { throw "Warning marker texture to$level is missing." }
}

foreach ($status in @('queued', 'blocked')) {
	$markerDecision = "zsgs_ip_map_marker_$status"
	Assert-Contains $decisionText "$markerDecision\s*=\s*\{[\s\S]*?state_target\s*=\s*yes[\s\S]*?available\s*=\s*\{\s*always\s*=\s*no\s*\}" "Status marker $status must be visible but not clickable."
	Assert-Contains $markerGfxText "GFX_zsgs_ip_map_marker_$status" "Status marker sprite $status is missing."
	$markerTexture = Join-Path $root "gfx\interface\zsgs_ip\marker_$status.tga"
	if (-not (Test-Path -LiteralPath $markerTexture)) { throw "Status marker texture $status is missing." }
}
Assert-Contains $decisionText 'zsgs_ip_map_marker_queued[\s\S]*?has_state_flag\s*=\s*zsgs_ip_package_queued' 'Queued marker must identify packages added this planning round.'
Assert-Contains $decisionText 'zsgs_ip_map_marker_blocked[\s\S]*?zsgs_ip_projected_slots\s+value\s*=\s*1\s+compare\s*=\s*less_than' 'Blocked marker must include states with no current or projected slots.'

foreach ($toggle in @('show', 'hide')) {
	Assert-Contains $markerGfxText "GFX_zsgs_ip_toggle_$toggle" "Toggle sprite is missing for $toggle."
	$toggleTexture = Join-Path $root "gfx\interface\zsgs_ip\toggle_$toggle.tga"
	if (-not (Test-Path -LiteralPath $toggleTexture)) { throw "Toggle texture is missing for $toggle." }
}

$stateTargetCount = ([regex]::Matches($decisionText, 'state_target\s*=\s*yes')).Count
if ($stateTargetCount -ne 15) { throw "Expected exactly 15 map-only state decisions, including two infrastructure controls; found $stateTargetCount." }
$mapOnlyCount = ([regex]::Matches($decisionText, 'on_map_mode\s*=\s*map_only')).Count
if ($mapOnlyCount -ne 15) { throw "Expected exactly 15 map-only decisions, including two infrastructure controls; found $mapOnlyCount." }

$colourCode = [char]0x00A7
foreach ($level in 1..5) {
	Assert-Contains $zhLoc "zsgs_ip_group_to${level}_line:.*${colourCode}B${level}${colourCode}!" "Infrastructure target level $level must be blue in the Chinese report."
	$markerTitle = ($zhLoc -split "`r?`n" | Where-Object { $_ -match "^\s*zsgs_ip_map_marker_to${level}:" }) -join ''
	if ($markerTitle -match [regex]::Escape($colourCode)) { throw "Map marker title to$level must use normal tooltip text colour." }
}
$directMarkerTitle = ($zhLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_ip_map_marker_direct:' }) -join ''
if ($directMarkerTitle -match [regex]::Escape($colourCode)) { throw 'Direct-build marker title must use normal tooltip text colour.' }

if ($zhLoc -match '(?m)^\s*zsgs_ip_group_.*_more:.*\[GetZsgsGroup') {
	throw 'State-name localisation must not recurse; recursive localisation can crash HOI4 with stack overflow.'
}

$highlightCount = ([regex]::Matches($decisionText, 'highlight_states_trigger\s*=')).Count
if ($highlightCount -ne 6) { throw "Expected 6 grouped highlight decisions, found $highlightCount." }

Assert-Contains $categoryText 'zsgs_ip_plan_category\s*=' 'Grouped plan category is missing.'
Assert-Contains $categoryText 'zsgs_ip_plan_category\s*=\s*\{[\s\S]*?visible\s*=\s*\{\s*always\s*=\s*no\s*\}' 'The legacy grouped/map-overlay category must be permanently hidden.'
Assert-Contains $effectText 'free_building_slots\s*=\s*\{\s*building\s*=\s*industrial_complex\s+size\s*>\s*71\s+include_locked\s*=\s*no\s*\}[\s\S]*?zsgs_ip_counted_slots\s*=\s*72' 'Free-slot detection must support up to 72 slots.'
$slotDetectionCount = ([regex]::Matches($effectText, 'free_building_slots\s*=\s*\{\s*building\s*=\s*industrial_complex\s+size\s*>\s*\d+\s+include_locked\s*=\s*no\s*\}')).Count
if ($slotDetectionCount -lt 72) { throw "Expected at least 72 free-slot detection levels, found $slotDetectionCount." }
Assert-Contains $effectText 'zsgs_ip_capture_current_slots\s*=\s*\{[\s\S]*?zsgs_ip_current_slots\s*=\s*zsgs_ip_counted_slots' 'Current free slots must be captured separately from projected slots.'
Assert-Contains $effectText 'zsgs_ip_prepare_state_snapshot\s*=\s*\{[\s\S]*?zsgs_ip_projected_slots\s*=\s*zsgs_ip_counted_slots' 'Projected free slots must use the shared slot counter.'
Assert-Contains $eventText 'zsgs_ip_capture_current_slots\s*=\s*yes[\s\S]*?zsgs_ip_apply_slot_projection\s*=\s*yes' 'Current free slots must be captured before temporary industry-tech projection.'
Assert-Contains $eventText 'set_variable\s*=\s*\{\s*zsgs_ip_sort_slot\s*=\s*72\s*\}' 'State sorting must start at the highest projected slot count.'
Assert-Contains $eventText 'while_loop_effect\s*=\s*\{[\s\S]*?subtract_from_variable\s*=\s*\{\s*zsgs_ip_sort_slot\s*=\s*1\s*\}' 'State arrays must be built in descending slot order.'

Assert-Contains $modifierText 'zsgs_ip_project_slots_20[\s\S]*?global_building_slots_factor\s*=\s*0\.20' 'One-tech slot projection is missing.'
Assert-Contains $modifierText 'zsgs_ip_project_slots_40[\s\S]*?global_building_slots_factor\s*=\s*0\.40' 'Opening slot projection is missing.'
Assert-Contains $effectText 'date\s*<\s*1937\.1\.1' 'Opening projection must apply before 1937.'
if ($effectText -match 'concentrated_industry_[abcd]|dispersed_industry_[abcd]') { throw 'Undefined optional technology references must not produce base-game load errors.' }
Assert-Contains $effectText 'NOT\s*=\s*\{\s*OR\s*=\s*\{\s*has_tech\s*=\s*concentrated_industry5\s+has_tech\s*=\s*dispersed_industry5' 'Vanilla maximum industry tier fallback is missing.'
Assert-Contains $effectText 'remove_dynamic_modifier\s*=\s*\{\s*modifier\s*=\s*zsgs_ip_project_slots_20\s*\}' 'Projection modifier 20 must be removed.'
Assert-Contains $effectText 'remove_dynamic_modifier\s*=\s*\{\s*modifier\s*=\s*zsgs_ip_project_slots_40\s*\}' 'Projection modifier 40 must be removed.'
Assert-Contains $effectText 'zsgs_ip_set_projection_year\s*=\s*\{' 'Industry technology projection year calculation is missing.'
foreach ($year in @(1937, 1939, 1941, 1943)) {
	Assert-Contains $effectText "zsgs_ip_projection_year\s*=\s*$year" "Industry technology projection year $year is missing."
}
Assert-Contains $effectText 'zsgs_ip_apply_slot_projection\s*=\s*\{\s*zsgs_ip_set_projection_year\s*=\s*yes' 'Slot projection must snapshot the displayed technology year.'
Assert-Contains $effectText 'zsgs_ip_capture_slot_breakdown\s*=\s*\{' 'Displayed slot formula calculation is missing.'
foreach ($variable in @('zsgs_ip_used_factory_slots', 'zsgs_ip_current_total_slots', 'zsgs_ip_projected_slot_gain', 'zsgs_ip_projected_total_slots')) {
	Assert-Contains $effectText $variable "Displayed slot formula variable $variable is missing."
}
Assert-Contains $effectText 'zsgs_ip_prepare_state_snapshot[\s\S]*?zsgs_ip_projected_slots\s*=\s*zsgs_ip_counted_slots[\s\S]*?zsgs_ip_capture_slot_breakdown\s*=\s*yes' 'State snapshots must retain the numeric slot formula.'

Assert-Contains $effectText 'while_loop_effect\s*=\s*\{' 'Planner must compare reachable infrastructure levels.'
Assert-Contains $effectText 'zsgs_ip_factory_cost\s*=\s*10800' 'Civilian factory cost must be 10800.'
Assert-Contains $effectText 'zsgs_ip_factory_cost\s*=\s*7200' 'Military factory cost must be 7200.'
Assert-Contains $effectText 'zsgs_ip_infra_step_time\s*=\s*6000' 'Infrastructure cost must be 6000.'
Assert-Contains $eventText 'zsgs_ip_assigned_civs\s*=\s*num_of_civilian_factories_available_for_projects' 'Payback timing must use currently available civilian factories.'
Assert-Contains $eventText 'zsgs_ip_assigned_civs\s*=\s*15' 'One construction line must be capped at 15 civilian factories.'
Assert-Contains $eventText 'zsgs_ip_energy_ratio\s*=\s*energy_ratio' 'Payback timing must snapshot current energy fulfilment.'
Assert-Contains $eventText 'zsgs_ip_per_civ_daily_output\s*=\s*zsgs_ip_energy_ratio[\s\S]*?zsgs_ip_per_civ_daily_output\s*=\s*4' 'Daily output must interpolate between base 4 and powered 5 construction output.'
Assert-Contains $effectText 'zsgs_ip_best_infra_time\s*=\s*zsgs_ip_accum_infra_time' 'The winning infrastructure investment must be retained for payback calculation.'
Assert-Contains $effectText 'zsgs_ip_break_even_factories[\s\S]*?zsgs_ip_direct_elapsed[\s\S]*?zsgs_ip_infra_elapsed' 'Payback must compare cumulative direct and infrastructure-first completion times.'
Assert-Contains $effectText 'zsgs_ip_selected_payback_days[\s\S]*?round_temp_variable\s*=\s*zsgs_ip_days_to_round' 'Payback construction time must be rounded to whole days.'
Assert-Contains $effectText 'zsgs_ip_selected_full_plan_days' 'Each state must retain its full-plan construction time.'
Assert-Contains $effectText 'zsgs_ip_selected_needs_future_slots' 'Payback must flag states that require future technology slots.'
Assert-Contains $effectText 'zsgs_ip_update_payback_ranges\s*=\s*yes' 'State payback values must feed report ranges.'
Assert-Contains $eventText 'zsgs_ip_select_display_plan\s*=\s*yes' 'The selected civilian or military plan must expose payback details.'

Assert-Contains $effectText 'zsgs_ip_reconcile_tracked_construction\s*=\s*\{[\s\S]*?building_level@industrial_complex[\s\S]*?building_level@arms_factory[\s\S]*?building_level@infrastructure' 'Planner-owned queue tracking must reconcile against completed factory and infrastructure levels.'
Assert-Contains $effectText 'zsgs_ip_count_free_factory_slots\s*=\s*\{\s*zsgs_ip_reconcile_tracked_construction\s*=\s*yes[\s\S]*?subtract_from_variable\s*=\s*\{\s*zsgs_ip_counted_slots\s*=\s*zsgs_ip_tracked_factory_outstanding' 'Free slots must deduct unfinished factories added by map markers.'
Assert-Contains $effectText 'zsgs_ip_count_effective_infrastructure\s*=\s*\{\s*zsgs_ip_reconcile_tracked_construction\s*=\s*yes[\s\S]*?zsgs_ip_effective_infra\s*=\s*building_level@infrastructure[\s\S]*?zsgs_ip_effective_infra\s*=\s*zsgs_ip_tracked_infra_outstanding' 'Effective infrastructure must include unfinished levels added by map markers.'
Assert-Contains $effectText 'zsgs_ip_recalculate_clicked_state\s*=\s*\{[\s\S]*?zsgs_ip_capture_country_snapshot\s*=\s*yes[\s\S]*?zsgs_ip_apply_slot_projection\s*=\s*yes[\s\S]*?zsgs_ip_suppress_range_update' 'Map clicks must recalculate only the selected state without changing report ranges.'
Assert-Contains $effectText 'zsgs_ip_backup_display_plan_flags\s*=\s*\{[\s\S]*?zsgs_ip_restore_display_plan_flags\s*=\s*\{' 'Live local recalculation must preserve the last national-report map grouping.'
Assert-Contains $effectText 'zsgs_ip_recalculate_clicked_state[\s\S]*?zsgs_ip_backup_display_plan_flags\s*=\s*yes[\s\S]*?zsgs_ip_restore_display_plan_flags\s*=\s*yes' 'Clicked-state recalculation must restore report marker flags before returning.'
Assert-Contains $effectText 'zsgs_ip_open_construction_dialog\s*=\s*\{[\s\S]*?zsgs_ip_click_state_invalid[\s\S]*?zsgs_industrial_planner\.6[\s\S]*?zsgs_ip_click_plan_changed[\s\S]*?zsgs_industrial_planner\.5[\s\S]*?zsgs_ip_click_needs_future_slots[\s\S]*?zsgs_industrial_planner\.4' 'Invalid, changed, and insufficient-slot risks must be checked before routine confirmation settings.'
Assert-Contains $effectText 'zsgs_ip_execute_construction_package\s*=\s*\{[\s\S]*?add_building_construction\s*=\s*\{\s*type\s*=\s*infrastructure\s+level\s*=\s*1\s+instant_build\s*=\s*no\s*\}[\s\S]*?type\s*=\s*industrial_complex[\s\S]*?type\s*=\s*arms_factory' 'Construction packages must queue infrastructure first, then the selected factory type.'
Assert-Contains $effectText 'zsgs_ip_factories_to_queue\s*=\s*zsgs_ip_current_slots' 'Direct-build packages must fill all currently available slots.'
Assert-Contains $effectText 'zsgs_ip_factories_to_queue\s*=\s*zsgs_ip_selected_break_even_factories[\s\S]*?zsgs_ip_factories_to_queue\s*=\s*zsgs_ip_current_slots' 'Infrastructure packages must stop at payback or current slot capacity.'
Assert-Contains $effectText 'set_state_flag\s*=\s*zsgs_ip_package_queued' 'Successfully executed packages must receive a queued marker.'
Assert-Contains $effectText 'add_to_variable\s*=\s*\{\s*zsgs_ip_tracked_infra_outstanding\s*=\s*1\s*\}' 'Queued infrastructure must enter the persistent tracker.'
Assert-Contains $effectText 'add_to_variable\s*=\s*\{\s*zsgs_ip_tracked_factory_outstanding\s*=\s*1\s*\}' 'Queued factories must enter the shared persistent tracker across civilian and military modes.'
Assert-Contains $effectText 'type\s*=\s*industrial_complex[\s\S]*?zsgs_ip_tracked_civ_outstanding\s*=\s*1' 'Civilian factory completions must reconcile against their own tracked queue.'
Assert-Contains $effectText 'type\s*=\s*arms_factory[\s\S]*?zsgs_ip_tracked_mil_outstanding\s*=\s*1' 'Military factory completions must reconcile against their own tracked queue.'
Assert-Contains $effectText 'zsgs_ip_reset_construction_tracking\s*=\s*\{[\s\S]*?zsgs_ip_tracked_factory_outstanding\s*=\s*0[\s\S]*?zsgs_ip_tracked_infra_outstanding\s*=\s*0' 'Manual cancellation recovery must clear tracked unfinished construction.'
Assert-Contains $enLoc 'zsgs_ip_reset_construction_tracking_desc:.*manually deleting.*fully recalculates.*Buildings still in the game queue are not removed' 'Queue recovery must explain manual deletion, immediate recalculation, and non-destructive behavior.'
Assert-Contains $enLoc 'zsgs_ip_reset_construction_tracking_desc:.*\\n\\n.*\\n\\n' 'Queue tracking reset description must separate purpose, action, and warning.'
Assert-Contains $eventText 'id\s*=\s*zsgs_industrial_planner\.7[\s\S]*?zsgs_ip_reset_construction_tracking\s*=\s*yes[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.10\s*\}' 'Deleted-construction recovery must preserve the active mode and immediately run automatic full recalculation.'

foreach ($eventId in 3..7) {
	Assert-Contains $eventText "id\s*=\s*zsgs_industrial_planner\.$eventId" "Construction safety event $eventId is missing."
	Assert-Contains $zhLoc "(?m)^\s*zsgs_industrial_planner\.$eventId\.t:" "Chinese construction event $eventId title is missing."
	Assert-Contains $enLoc "(?m)^\s*zsgs_industrial_planner\.$eventId\.t:" "English construction event $eventId title is missing."
}
Assert-Contains $eventText 'zsgs_industrial_planner\.4[\s\S]*?zsgs_ip_execute_construction_package\s*=\s*yes' 'Insufficient-slot warning must still allow an explicit forced package.'
Assert-Contains $eventText 'zsgs_industrial_planner\.5[\s\S]*?country_event\s*=\s*\{\s*id\s*=\s*zsgs_industrial_planner\.1\s*\}' 'Changed-plan warning must offer nationwide replanning.'
$changedPlanStart = $eventText.IndexOf('id = zsgs_industrial_planner.5')
$invalidStateStart = $eventText.IndexOf('id = zsgs_industrial_planner.6')
if ($changedPlanStart -lt 0 -or $invalidStateStart -le $changedPlanStart) { throw 'Unable to isolate the changed-plan event for validation.' }
$changedPlanEvent = $eventText.Substring($changedPlanStart, $invalidStateStart - $changedPlanStart)
Assert-Contains $changedPlanEvent 'zsgs_ip_click_projected_slots\s+value\s*=\s*0\s+compare\s*=\s*greater_than' 'Changed-plan construction must remain available when a projected plan exists.'
if ($changedPlanEvent -match 'zsgs_ip_click_current_slots\s+value\s*=\s*0\s+compare\s*=\s*greater_than') {
	throw 'Changed-plan construction must not disappear merely because current slots are full; the insufficient-slot warning handles that case.'
}
Assert-Contains $zhLoc '(?m)^\s*zsgs_industrial_planner\.5\.a:\s*"[^"\r\n]+"' 'Chinese changed-plan construction option must be localised.'
Assert-Contains $enLoc 'zsgs_industrial_planner\.5\.a:\s*"Build This State from the Current Plan"' 'English changed-plan construction option must clearly describe building this state.'
Assert-Contains $eventText 'zsgs_ip_plan_fresh\s+value\s*=\s*1\s+days\s*=\s*365' 'A one-year replanning reminder is missing.'
Assert-Contains $eventText 'zsgs_ip_plan_recent\s+value\s*=\s*1\s+days\s*=\s*548' 'An eighteen-month replanning warning is missing.'

foreach ($modifier in @(
	'modifier@state_production_speed_buildings_factor',
	'modifier@state_production_speed_infrastructure_factor',
	'modifier@state_production_speed_industrial_complex_factor',
	'modifier@state_production_speed_arms_factory_factor'
)) {
	Assert-Contains $effectText ([regex]::Escape($modifier)) "State calculation missing $modifier."
}

Assert-Contains $scriptedLocText 'name\s*=\s*GetZsgsPlanFactoryName' 'Selected factory type localisation is missing.'
foreach ($group in $groups) {
	Assert-Contains $scriptedLocText "name\s*=\s*GetZsgsGroup${group}Names" "State-name list function missing for $group."
	Assert-Contains $scriptedLocText "name\s*=\s*GetZsgsGroup${group}Etc" "Overflow suffix function missing for $group."
}
Assert-Contains $scriptedLocText 'name\s*=\s*GetZsgsPaybackSection' 'Payback report section localisation is missing.'
foreach ($level in 1..5) {
	Assert-Contains $scriptedLocText "name\s*=\s*GetZsgsPaybackto${level}Line" "Payback report range function missing for infrastructure $level."
	Assert-Contains $zhLoc "(?m)^\s*zsgs_ip_payback_to${level}_line:" "Chinese payback range missing for infrastructure $level."
	Assert-Contains $enLoc "(?m)^\s*zsgs_ip_payback_to${level}_line:" "English payback range missing for infrastructure $level."
	Assert-Contains $scriptedLocText "zsgs_ip_payback_to${level}_factory_min\s+value\s*=\s*zsgs_ip_payback_to${level}_factory_max\s+compare\s*=\s*equals" "Payback report must collapse equal factory bounds for infrastructure $level."
	Assert-Contains $scriptedLocText "zsgs_ip_payback_to${level}_days_min\s+value\s*=\s*zsgs_ip_payback_to${level}_days_max\s+compare\s*=\s*equals" "Payback report must collapse equal day bounds for infrastructure $level."
	Assert-Contains $zhLoc "(?m)^\s*zsgs_ip_payback_to${level}_line_single:" "Chinese single-value payback text missing for infrastructure $level."
	Assert-Contains $enLoc "(?m)^\s*zsgs_ip_payback_to${level}_line_single:" "English single-value payback text missing for infrastructure $level."
	foreach ($suffix in @('line_single_factory', 'line_single_days', 'line_no_time_single')) {
		Assert-Contains $zhLoc "(?m)^\s*zsgs_ip_payback_to${level}_${suffix}:" "Chinese payback variant $suffix missing for infrastructure $level."
		Assert-Contains $enLoc "(?m)^\s*zsgs_ip_payback_to${level}_${suffix}:" "English payback variant $suffix missing for infrastructure $level."
	}
}
$zhPaybackLines = ($zhLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_ip_(payback|marker_)' }) -join "`n"
$enPaybackLines = ($enLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_ip_(payback|marker_)' }) -join "`n"
if ($zhPaybackLines -match ([regex]::Escape($colourCode) + 'G')) { throw 'Chinese payback text must use the default dark text colour, not bright green.' }
if ($enPaybackLines -match ([regex]::Escape($colourCode) + 'G')) { throw 'English payback text must use the default dark text colour, not bright green.' }
$zhCompactLayoutLines = ($zhLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_ip_(group_(to[1-5]|direct)_line|payback_|map_marker_.*_desc|marker_)' }) -join "`n"
$enCompactLayoutLines = ($enLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_ip_(group_(to[1-5]|direct)_line|payback_|map_marker_.*_desc|marker_)' }) -join "`n"
if ($zhCompactLayoutLines -match '\[GetZsgsPlanFactoryName\]') { throw 'Chinese report and marker body text must avoid nested factory-name fragments that wrap unpredictably.' }
if ($enCompactLayoutLines -match '\[GetZsgsPlanFactoryName\]') { throw 'English report and marker body text must avoid nested factory-name fragments that wrap unpredictably.' }
Assert-Contains $zhLoc 'zsgs_ip_marker_margin_normal:.*\\n' 'Chinese marker margin details must use an explicit compact line.'
Assert-Contains $enLoc 'zsgs_ip_marker_margin_normal:.*\\n' 'English marker margin details must use an explicit compact line.'
Assert-Contains $zhLoc 'zsgs_ip_marker_payback_exact:.*zsgs_ip_used_factory_slots\|0\]\\n\\n[^"\r\n]*zsgs_ip_selected_break_even_factories' 'Chinese marker must leave a blank line between the slot formula and payback result.'
Assert-Contains $enLoc 'zsgs_ip_marker_payback_exact:.*Free[^"\r\n]*\\n\\nPayback' 'English marker must leave a blank line between the slot formula and payback result.'
Assert-Contains $zhLoc 'zsgs_ip_marker_margin_normal:.*zsgs_ip_selected_remaining_slots[^"\r\n]*\\n[^"\r\n]+\\n\\n' 'Chinese marker must leave a blank line after the net-saving explanation.'
Assert-Contains $enLoc 'zsgs_ip_marker_margin_normal:.*Further factories[^"\r\n]*\\n\\n' 'English marker must leave a blank line after the net-saving explanation.'
foreach ($function in @('GetZsgsMarkerPaybackLine', 'GetZsgsMarkerFullPlanLine', 'GetZsgsMarkerMarginLine', 'GetZsgsMarkerFutureSlotsLine', 'GetZsgsMarkerBasisLine')) {
	Assert-Contains $scriptedLocText "name\s*=\s*$function" "Map marker detail function $function is missing."
	Assert-Contains $zhLoc "\[$function\]" "Chinese map markers must include $function."
	Assert-Contains $enLoc "\[$function\]" "English map markers must include $function."
}
foreach ($variable in @('zsgs_ip_projection_year', 'zsgs_ip_projected_slots', 'zsgs_ip_projected_total_slots', 'zsgs_ip_current_total_slots', 'zsgs_ip_projected_slot_gain', 'zsgs_ip_used_factory_slots')) {
	Assert-Contains $enLoc $variable "English map-marker slot formula must display $variable."
}
Assert-Contains $enLoc 'zsgs_ip_map_marker_to5_warning_desc:.*future industry-technology slots.*currently unlocked slots' 'The upper red warning must explain current-slot insufficiency caused by technology projection.'
Assert-Contains $enLoc 'zsgs_ip_marker_margin_low:.*projected.*slots.*needed.*break even' 'The lower red warning must explain low margin after future-slot projection.'
Assert-Contains $enLoc 'zsgs_ip_marker_future_slots:.*cannot predict.*research.*finish' 'Future-slot details must explain uncertainty in technology completion time.'
Assert-Contains $enLoc 'zsgs_ip_marker_basis:.*full construction line.*15 civilian factories.*energy supply.*100%.*fewer than 15.*available when planning' 'Map-marker estimate conditions must explain the full line, low-factory fallback, and planning-time inputs.'
if ($enLoc -match 'zsgs_ip_marker_(basis|no_civs):[^\r\n]*15 civilian factories / 100% energy') {
	throw 'Map-marker estimate conditions must use explanatory sentences instead of slash-separated parameters.'
}
foreach ($function in @('GetZsgsClickPackageLine', 'GetZsgsClickOldPlanLine', 'GetZsgsClickCurrentPlanLine', 'GetZsgsBlockedMarkerReason')) {
	Assert-Contains $scriptedLocText "name\s*=\s*$function" "Construction interaction localisation function $function is missing."
	Assert-Contains $zhLoc "\[$function\]" "Chinese localisation must use $function."
	Assert-Contains $enLoc "\[$function\]" "English localisation must use $function."
}

foreach ($layoutCheck in @(
	@{ Name = 'Chinese'; Text = $zhLoc; MaxWidth = 38; WideCharacters = $true },
	@{ Name = 'English'; Text = $enLoc; MaxWidth = 64; WideCharacters = $false }
)) {
	foreach ($line in ($layoutCheck.Text -split "`r?`n")) {
		if ($line -notmatch '^\s*((?:zsgs_ip_(?:map_marker_.*_desc|marker_.*|reset_construction_tracking_desc|payback_section)|zsgs_industrial_planner\.7\.desc)):\s*"(.*)"\s*$') { continue }
		$key = $matches[1]
		$segmentNumber = 0
		foreach ($rawSegment in ($matches[2] -split '\\n')) {
			$segmentNumber++
			$segment = $rawSegment -replace ([regex]::Escape($colourCode) + '.'), ''
			$segment = $segment -replace '\[\?[^\]]+\]', '8888'
			$segment = $segment -replace '\[Get[^\]]+\]', ''
			$width = 0
			foreach ($character in $segment.ToCharArray()) {
				if ($layoutCheck.WideCharacters -and [int]$character -gt 127) { $width += 2 } else { $width += 1 }
			}
			if ($width -gt $layoutCheck.MaxWidth) {
				throw "$($layoutCheck.Name) map tooltip $key segment $segmentNumber exceeds the safe line width ($width > $($layoutCheck.MaxWidth)): $rawSegment"
			}
		}
	}
}

$reportLine = ($zhLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_industrial_planner\.1\.desc:' }) -join ''
if ($reportLine -match '临时|移除') {
	throw 'The player report must contain results only, not implementation details.'
}
Assert-Contains $reportLine 'GetZsgsPaybackSection' 'The player report must include the payback section.'
Assert-Contains $reportLine 'zsgs_ip_report_advice' 'The player report must include the staged-building and replanning advice.'
$enReportLine = ($enLoc -split "`r?`n" | Where-Object { $_ -match '^\s*zsgs_industrial_planner\.1\.desc:' }) -join ''
if ($enReportLine -match 'Calculation|Slot Projection|Construction Costs|Calculation Scope') {
	throw 'The result event must not repeat the removed calculation explanation.'
}
Assert-Contains $enLoc 'zsgs_ip_payback_section:.*When does infrastructure pay back\?.*When does it start saving construction output\?' 'The payback heading must clearly state the question being answered.'
Assert-Contains $enLoc 'zsgs_ip_payback_section:.*full construction line.*15 civilian factories.*energy supply.*100%.*fewer than 15.*available when planning' 'The report must explain the full line and planning-time inputs.'
Assert-Contains $zhLoc 'zsgs_ip_marker_full_plan_infra:.*zsgs_ip_selected_full_plan_days.*\\n[^"]+' 'Chinese infrastructure marker must define the full plan on two explicit lines.'
Assert-Contains $zhLoc 'zsgs_ip_marker_full_plan_direct:.*zsgs_ip_selected_full_plan_days' 'Chinese direct marker must define the full plan explicitly.'
Assert-Contains $enLoc 'zsgs_ip_marker_full_plan_infra:.*Fill all projected slots.*\\nThe time above includes infrastructure\.' 'English infrastructure marker must define the full plan explicitly.'
Assert-Contains $enLoc 'zsgs_ip_marker_full_plan_direct:.*Fill all projected slots' 'English direct marker must define the full plan explicitly.'

Assert-Contains $scriptedGuiText 'parent_window_token\s*=\s*construction_tab' 'Construction speed GUI must attach to the construction tab.'
Assert-Contains $guiText 'modifier@production_speed_infrastructure_factor' 'Construction GUI must display infrastructure speed.'
Assert-Contains $guiText 'modifier@production_speed_industrial_complex_factor' 'Construction GUI must display civilian speed.'
Assert-Contains $guiText 'modifier@production_speed_arms_factory_factor' 'Construction GUI must display military speed.'

if ($scriptedGuiText -match 'context_type\s*=\s*state_mapicon') {
	throw 'Scripted state map icons retain stale targets and must not be used for planning markers.'
}
if ($guiText -match 'zsgs_ip_.*_map_marker_container') {
	throw 'Obsolete scripted map marker containers must be removed.'
}

Write-Host 'Industrial planner validation passed.'
