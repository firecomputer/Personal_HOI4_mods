-- faster_fps_and_buffed_armor
-- Part 1-3: FPS BOOSTER style (memory, graphics, AI recalc frequency). Values checked against vanilla 1.20.2 00_defines.lua.
-- Part 4: armor buff.

-- 1. MEMORY / LOG BLOAT --
NDefines.NCountry.EVENT_PROCESS_OFFSET = 40 -- Default 20. Spread event checks over 40 days.
NDefines.NGame.COMBAT_LOG_MAX_MONTHS = 3 -- Default 12.
NDefines.NGame.LAG_DAYS_FOR_LOWER_SPEED = 25 -- Default 10. Wait longer before auto-dropping from speed 5.
NDefines.NNavy.CONVOY_LOSS_HISTORY_TIMEOUT_MONTHS = 3 -- Default 24.
NDefines.NNavy.NAVAL_COMBAT_RESULT_TIMEOUT_YEARS = 0.25 -- Default 2.
NDefines.NNavy.NAVAL_ACCIDENTS_DAYS_TO_LIVE = 30 -- Default 120.
NDefines.NResistance.GARRISON_LOG_MAX_MONTHS = 3 -- Default 12.
NDefines.NMilitary.GENERATE_AI_DIV_COMMAND_HISTORY_ENTRIES = false -- Default true.

-- 2. GRAPHICS --
NDefines.NAirGfx.BOMBERS_DIVISION_FACTOR = 200 -- Default 30. 1 visual plane per 200.
NDefines.NAirGfx.FIGHTERS_DIVISION_FACTOR = 200 -- Default 30.
NDefines.NAirGfx.MISSILES_DIVISION_FACTOR = 200 -- Default 60.
NDefines.NAirGfx.TRANSPORT_DIVISION_FACTOR = 200 -- Default 30.
NDefines.NGraphics.DRAW_SHADOWS_CUTOFF = 0 -- Default 400. Shadows off.
NDefines.NGraphics.TREE_FADE_NEAR = 0 -- Default 250. Trees off.
NDefines.NGraphics.TREE_FADE_FAR = 0 -- Default 350.
NDefines.NGraphics.UNITS_DISTANCE_CUTOFF = 90 -- Default 120.
NDefines.NGraphics.SHIPS_DISTANCE_CUTOFF = 100 -- Default 240.
NDefines.NGraphics.WEATHER_DISTANCE_CUTOFF = 400 -- Default 1500.
NDefines.NGraphics.WEATHER_DISTANCE_FADE_LENGTH = 100 -- Default 400.
NDefines.NGraphics.DRAW_REFRACTIONS_CUTOFF = 0 -- Default 250. Water refraction off.
NDefines.NGraphics.MAX_TRAIN_WAGON_COUNT = 3 -- Default 6.
NDefines.NGraphics.MAPICON_GROUP_PASSES = 10 -- Default 20.
NDefines.NGraphics.TRADE_ROUTE_MAX_LINES = 3 -- Default 6.
NDefines.NGraphics.MAP_BUILDINGS_SHRINK_DISTANCE = 0 -- Default 180. Civilian 3D buildings off.
NDefines.NGraphics.CITY_SPRAWL_SHRINK_DISTANCE = 0 -- Default 220.
NDefines.NGraphics.DRAW_FOW_CUTOFF = 0 -- Default 400. Visual fog of war off.
NDefines.NGraphics.PROVINCE_NAME_DRAW_DISTANCE = 250 -- Default 500.
NDefines.NGraphics.GRADIENT_BORDERS_REFRESH_FREQ = 0.30 -- Default 0.12.
NDefines.NGraphics.NAVAL_MINES_DISTANCE_CUTOFF = 400 -- Default 800.

-- 3. AI RECALC FREQUENCY (economy/design side, not front reaction) --
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_TEMPLATE = 30 -- Default 7.
NDefines.NAI.REMOVE_OBSOLETE_TEMPLATE_DAYS = 90 -- Default 180.
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_DOCTRINE = 90 -- Default 30.
NDefines.NAI.RESEARCH_DAYS_BETWEEN_WEIGHT_UPDATE = 20 -- Default 7.
NDefines.NAI.REFIT_SHIP_RELUCTANCE = 90 -- Default 28.
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_EQUIPMENT = 30 -- Default 7.
NDefines.NAI.UPGRADE_DIVISION_RELUCTANCE = 14 -- Default 7.
NDefines.NRaids.MAX_STATE_TARGETS_TO_EVALUATE_PER_HOUR = 20 -- Default 50.
NDefines.NAI.AI_OBJECTIVE_DEFAULT_TARGET_RECALC_DAYS = 7 -- Default 5.
NDefines.NAI.STRIKE_FORCE_TARGET_RECALC_DAYS = 7 -- Default 5.
NDefines.NDiplomacy.DIPLOMACY_HOURS_BETWEEN_REQUESTS = 96 -- Default 24.

-- 4. ARMOR BUFF --
-- Full damage needs division piercing >= 1.75x enemy division armor (vanilla 1.0x).
-- Goal: infantry with piercing 50-61 must not fully pierce a light tank division with armor 35.
-- Ratio (our piercing / their armor) -> damage fraction, by index. Both arrays must have equal length.
-- Vanilla thresholds { 1.00, 0.75, 0.50, 0.00 }, damage { 1.00, 0.80, 0.65, 0.50 }.
NDefines.NMilitary.PIERCING_THRESHOLDS = {
	1.75,
	1.25,
	0.90,
	0.60,
	0.00,
}
NDefines.NMilitary.PIERCING_THRESHOLD_DAMAGE_VALUES = {
	1.00,
	0.75,
	0.60,
	0.50,
	0.40,
}
-- Extra damage dice when our armor outclasses enemy piercing.
NDefines.NMilitary.LAND_COMBAT_STR_ARMOR_ON_SOFT_DICE_SIZE = 3 -- Default 2.
NDefines.NMilitary.LAND_COMBAT_ORG_ARMOR_ON_SOFT_DICE_SIZE = 8 -- Default 6.
-- Division armor leans more on its best armor value, less on the average (mixed tank divisions keep armor).
NDefines.NMilitary.ARMOR_VS_AVERAGE = 0.55 -- Default 0.4.

-- 5. AI MILITARY REACTION SLOWDOWN (AI only; makes armor breakthroughs/encirclements matter more) --
-- Slower, not dumber: FRONT_EVAL_UNIT_ACCURACY left at vanilla 1.0.
NDefines.NAI.HOURS_BETWEEN_ENCIRCLEMENT_DISCOVERY = 336 -- Default 72. Encirclement risk re-check every 14 days.
NDefines.NAI.AIFC_UPDATE_FREQUENCY_DAYS = 12 -- Default 5. Force concentration (offensive build-up) logic.
NDefines.NAI.AIFC_UNIT_NUDGE_FREQUENCY_DAYS = 30 -- Default 15. Swapping better divisions into offensives.
NDefines.NAI.AI_UPDATE_ROLES_FREQUENCY_HOURS = 96 -- Default 48. Country-level role update.
NDefines.NAI.REASSIGN_TO_ANOTHER_FRONT_FACTOR = 0.35 -- Default 0.5. Less willing to shift units between fronts.
NDefines.NAI.REASSIGN_TO_ANOTHER_FRONT_IF_IN_COMBAT_FACTOR = 0.1 -- Default 0.2.
NDefines.NAI.RESERVE_TO_COMMITTED_BALANCE = 0.2 -- Default 0.3. Fewer reserves behind committed combats.
