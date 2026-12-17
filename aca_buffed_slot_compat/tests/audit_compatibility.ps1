[CmdletBinding()]
param(
	[Parameter(Mandatory = $true)]
	[string[]]$ModRoot,
	[string]$VanillaRoot = 'C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV'
)

$ErrorActionPreference = 'Stop'

function Get-Text {
	param([string]$Path)
	return [System.IO.File]::ReadAllText($Path, [System.Text.Encoding]::UTF8)
}

function Get-ClausewitzBlock {
	param(
		[string]$Text,
		[string]$Name
	)

	$match = [regex]::Match(
		$Text,
		'(?m)^\s*' + [regex]::Escape($Name) + '\s*=\s*\{'
	)
	if (-not $match.Success) { return $null }

	$open = $Text.IndexOf('{', $match.Index)
	$depth = 0
	for ($i = $open; $i -lt $Text.Length; $i++) {
		switch ($Text[$i]) {
			'{' { $depth++ }
			'}' {
				$depth--
				if ($depth -eq 0) {
					return $Text.Substring($match.Index, $i - $match.Index + 1)
				}
			}
		}
	}
	return $null
}

function Get-Scalar {
	param(
		[string]$Block,
		[string]$Key
	)
	if (-not $Block) { return $null }
	$match = [regex]::Match(
		$Block,
		'(?m)^\s*' + [regex]::Escape($Key) + '\s*=\s*([0-9.]+)'
	)
	if ($match.Success) { return [double]$match.Groups[1].Value }
	return $null
}

function Find-Definition {
	param(
		[string]$Root,
		[string]$RelativeDirectory,
		[string]$Name,
		[string]$VanillaFallback
	)

	$directory = Join-Path $Root $RelativeDirectory
	$matches = @()
	if (Test-Path -LiteralPath $directory) {
		foreach ($file in Get-ChildItem -LiteralPath $directory -File -Filter '*.txt' | Sort-Object Name) {
			$block = Get-ClausewitzBlock -Text (Get-Text $file.FullName) -Name $Name
			if ($block) {
				$matches += [pscustomobject]@{ File = $file.FullName; Block = $block }
			}
		}
	}

	if ($matches.Count -eq 0 -and $VanillaFallback) {
		$block = Get-ClausewitzBlock -Text (Get-Text $VanillaFallback) -Name $Name
		if ($block) {
			$matches += [pscustomobject]@{ File = $VanillaFallback; Block = $block }
		}
	}
	return @($matches)
}

function Add-Issue {
	param(
		[System.Collections.Generic.List[string]]$List,
		[string]$Message
	)
	$List.Add($Message)
}

function Get-SlotGrantingTechnologies {
	param([string]$Directory)

	$results = @()
	if (-not (Test-Path -LiteralPath $Directory)) { return @() }

	foreach ($file in Get-ChildItem -LiteralPath $Directory -File -Filter '*.txt' | Sort-Object Name) {
		$stack = [System.Collections.Generic.List[string]]::new()
		foreach ($rawLine in [System.IO.File]::ReadAllLines($file.FullName, [System.Text.Encoding]::UTF8)) {
			$line = $rawLine -replace '#.*$', ''
			if ($line -match 'global_building_slots_factor\s*=\s*([-0-9.]+)') {
				$owner = @($stack | Where-Object { $_ })[-1]
				if ($owner) {
					$results += [pscustomobject]@{
						Name = $owner
						Value = [double]$Matches[1]
						File = $file.FullName
					}
				}
			}

			$namedOpen = [regex]::Match($line, '^\s*([A-Za-z0-9_.:-]+)\s*=\s*\{')
			$opens = ([regex]::Matches($line, '\{')).Count
			$closes = ([regex]::Matches($line, '\}')).Count
			for ($i = 0; $i -lt $opens; $i++) {
				$stack.Add($(if ($i -eq 0 -and $namedOpen.Success) { $namedOpen.Groups[1].Value } else { '' }))
			}
			for ($i = 0; $i -lt $closes -and $stack.Count -gt 0; $i++) {
				$stack.RemoveAt($stack.Count - 1)
			}
		}
	}

	return @($results)
}

if (-not (Test-Path -LiteralPath $VanillaRoot)) {
	throw "Vanilla root not found: $VanillaRoot"
}

$vanillaBuildings = Join-Path $VanillaRoot 'common\buildings\00_buildings.txt'
$vanillaIndustry = Join-Path $VanillaRoot 'common\technologies\industry.txt'
$expectedBuildings = [ordered]@{
	infrastructure = 6000
	arms_factory = 7200
	industrial_complex = 10800
}
$expectedTechs = @(
	'concentrated_industry',
	'concentrated_industry2',
	'concentrated_industry3',
	'concentrated_industry4',
	'concentrated_industry5',
	'dispersed_industry',
	'dispersed_industry2',
	'dispersed_industry3',
	'dispersed_industry4',
	'dispersed_industry5'
)
$road56ProjectionTechs = @(
	'concentrated_industry_a',
	'concentrated_industry_b',
	'concentrated_industry_c',
	'concentrated_industry_d',
	'dispersed_industry_a',
	'dispersed_industry_b',
	'dispersed_industry_c',
	'dispersed_industry_d'
)
$plannerEventPath = Join-Path (Split-Path -Parent $PSScriptRoot) 'events\zsgs_industrial_planner_events.txt'
$plannerEventText = if (Test-Path -LiteralPath $plannerEventPath) { Get-Text $plannerEventPath } else { '' }
$hasRoad56ProjectionAdapter =
	$plannerEventText -match 'rule\s*=\s*allow_r56_techs' -and
	$plannerEventText -match 'concentrated_industry_d' -and
	$plannerEventText -match 'dispersed_industry_d'
$criticalReplacePaths = @(
	'common/decisions',
	'common/decisions/categories',
	'common/dynamic_modifiers',
	'common/scripted_effects',
	'common/scripted_guis',
	'common/scripted_localisation',
	'common/scripted_triggers',
	'events'
)

foreach ($root in $ModRoot) {
	Write-Host ''
	Write-Host ('=' * 72)
	Write-Host "Compatibility audit: $root"
	Write-Host ('=' * 72)

	if (-not (Test-Path -LiteralPath $root)) {
		Write-Host 'STATUS: NOT DOWNLOADED'
		continue
	}

	$errors = [System.Collections.Generic.List[string]]::new()
	$projectionErrors = [System.Collections.Generic.List[string]]::new()
	$warnings = [System.Collections.Generic.List[string]]::new()
	$descriptor = Join-Path $root 'descriptor.mod'
	$descriptorText = if (Test-Path -LiteralPath $descriptor) { Get-Text $descriptor } else { '' }
	$nameMatch = [regex]::Match($descriptorText, '(?m)^name="([^"]+)"')
	$versionMatch = [regex]::Match($descriptorText, '(?m)^supported_version="([^"]+)"')
	Write-Host ("Name: " + $(if ($nameMatch.Success) { $nameMatch.Groups[1].Value } else { '(unknown)' }))
	Write-Host ("Supported version: " + $(if ($versionMatch.Success) { $versionMatch.Groups[1].Value } else { '(unknown)' }))

	Write-Host ''
	Write-Host 'Core buildings:'
	foreach ($entry in $expectedBuildings.GetEnumerator()) {
		$definitions = Find-Definition -Root $root -RelativeDirectory 'common\buildings' -Name $entry.Key -VanillaFallback $vanillaBuildings
		if ($definitions.Count -eq 0) {
			Add-Issue $errors "Missing building definition: $($entry.Key)"
			continue
		}
		if ($definitions.Count -gt 1) {
			Add-Issue $warnings "Multiple definitions found for $($entry.Key); load-order resolution needs manual review."
		}
		$effective = $definitions[-1]
		$cost = Get-Scalar -Block $effective.Block -Key 'base_cost'
		Write-Host ("  {0,-20} cost={1,-8} source={2}" -f $entry.Key, $cost, $effective.File)
		if ($cost -ne [double]$entry.Value) {
			Add-Issue $errors "$($entry.Key) cost is $cost, expected $($entry.Value)."
		}
		if ($entry.Key -eq 'infrastructure') {
			$stateMax = Get-Scalar -Block $effective.Block -Key 'state_max'
			Write-Host ("  {0,-20} state_max={1}" -f '', $stateMax)
			if ($stateMax -ne 5) {
				Add-Issue $errors "Infrastructure state_max is $stateMax, expected 5."
			}
			if ($effective.Block -notmatch 'infrastructure_construction_effect\s*=\s*yes') {
				Add-Issue $errors 'Infrastructure construction effect is missing.'
			}
		}
	}

	Write-Host ''
	Write-Host 'Industry slot technologies:'
	$industryPath = Join-Path $root 'common\technologies\industry.txt'
	if (-not (Test-Path -LiteralPath $industryPath)) { $industryPath = $vanillaIndustry }
	$industryText = Get-Text $industryPath
	foreach ($tech in $expectedTechs) {
		$block = Get-ClausewitzBlock -Text $industryText -Name $tech
		if (-not $block) {
			Add-Issue $errors "Missing industry technology: $tech"
			continue
		}
		$slot = Get-Scalar -Block $block -Key 'global_building_slots_factor'
		Write-Host ("  {0,-28} slots={1}" -f $tech, $slot)
		if ([math]::Abs($slot - 0.2) -gt 0.000001) {
			Add-Issue $errors "$tech grants $slot building slots factor, expected 0.2."
		}
	}
	$road56ContinuationCount = 0
	foreach ($lastTier in @('concentrated_industry5', 'dispersed_industry5')) {
		$block = Get-ClausewitzBlock -Text $industryText -Name $lastTier
		$continuation = [regex]::Match($block, 'leads_to_tech\s*=\s*([A-Za-z0-9_.:-]+)')
		if ($continuation.Success) {
			$continuationName = $continuation.Groups[1].Value
			$expectedRoad56Continuation = $lastTier -replace '5$', '_a'
			if ($hasRoad56ProjectionAdapter -and $continuationName -eq $expectedRoad56Continuation) {
				$road56ContinuationCount++
			} else {
				Add-Issue $projectionErrors "$lastTier continues to $continuationName; no matching future-slot projection adapter was found."
			}
		}
	}
	$road56ProjectionActive = $road56ContinuationCount -eq 2
	if ($road56ProjectionActive) {
		Write-Host '  Road to 56 future-slot projection adapter detected.'
	}
	$slotTechs = Get-SlotGrantingTechnologies -Directory (Join-Path $root 'common\technologies')
	$extraSlotTechs = @($slotTechs | Where-Object {
		$_.Name -notin $expectedTechs -and
		(-not $road56ProjectionActive -or $_.Name -notin $road56ProjectionTechs)
	})
	if ($extraSlotTechs) {
		$summary = $extraSlotTechs | ForEach-Object { "$($_.Name)=$($_.Value)" }
		Add-Issue $warnings ("Additional building-slot technologies need projection review: " + ($summary -join ', '))
	}
	$extraTechs = [regex]::Matches(
		$industryText,
		'(?m)^\s*((?:concentrated|dispersed)_industry(?:[6-9]|[1-9][0-9]+))\s*=\s*\{'
	) | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique
	if ($extraTechs) {
		Add-Issue $errors ("Extra industry slot tiers found: " + ($extraTechs -join ', '))
	}

	$defineFiles = Get-ChildItem -LiteralPath (Join-Path $root 'common\defines') -File -Filter '*.lua' -ErrorAction SilentlyContinue
	foreach ($file in $defineFiles) {
		$text = Get-Text $file.FullName
		if ($text -match 'BASE_FACTORY_SPEED\s*=|POWERED_FACTORY_SPEED\s*=|INFRA_MAX_CONSTRUCTION_COST_EFFECT\s*=') {
			Add-Issue $warnings "Construction output or infrastructure defines are overridden in $($file.FullName); inspect values manually."
		}
	}

	$replacePaths = [regex]::Matches($descriptorText, '(?m)^replace_path="([^"]+)"') |
		ForEach-Object { $_.Groups[1].Value }
	$critical = @($replacePaths | Where-Object { $_ -in $criticalReplacePaths })
	if ($critical) {
		Add-Issue $warnings ("Planner must load after this mod because it replaces: " + ($critical -join ', '))
	}

	$uiMatches = @()
	foreach ($directory in @('interface', 'common\scripted_guis')) {
		$full = Join-Path $root $directory
		if (-not (Test-Path -LiteralPath $full)) { continue }
		foreach ($file in Get-ChildItem -LiteralPath $full -File -Recurse -Include '*.gui', '*.txt') {
			$text = Get-Text $file.FullName
			if (
				$text -match 'parent_window_token\s*=\s*construction_tab' -or
				(
					$text -match 'production_speed_industrial_complex_factor' -and
					$text -match 'production_speed_arms_factory_factor'
				)
			) {
				$uiMatches += $file.FullName
			}
		}
	}
	if ($uiMatches) {
		Add-Issue $warnings ("Construction UI overlap candidates: " + (($uiMatches | Sort-Object -Unique) -join ', '))
	}

	Write-Host ''
	if ($errors.Count -eq 0) {
		Write-Host 'CURRENT FORMULA STATUS: PASS'
	} else {
		Write-Host 'CURRENT FORMULA STATUS: FAIL'
		$errors | ForEach-Object { Write-Host "  ERROR: $_" }
	}
	if ($projectionErrors.Count -eq 0) {
		Write-Host 'FUTURE PROJECTION STATUS: PASS'
	} else {
		Write-Host 'FUTURE PROJECTION STATUS: FAIL'
		$projectionErrors | ForEach-Object { Write-Host "  ERROR: $_" }
	}
	if ($warnings.Count -eq 0) {
		Write-Host 'LOAD/UI STATUS: PASS'
	} else {
		Write-Host 'LOAD/UI STATUS: REVIEW'
		$warnings | ForEach-Object { Write-Host "  WARNING: $_" }
	}
}
