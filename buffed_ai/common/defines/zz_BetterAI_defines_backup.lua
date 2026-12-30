 -- =====================================================================================
 -- NAVY AI
 -- =====================================================================================
NDefines.NNavy.MAX_CAPITALS_PER_AUTO_TASK_FORCE = 24  -- vanilla 5 | maximum number of capital ships the auto-task force creation will put together when designing SurfaceActionGroup | [FAI]
NDefines.NNavy.MAX_SUBMARINES_PER_AUTO_TASK_FORCE = 96  -- vanilla 30 | maximum number of submarines the auto-task force creation will put together when designing wolfpack | [FAI]
NDefines.NNavy.BEST_CAPITALS_TO_SCREENS_RATIO = 0.5  -- vanilla 0.25 | capitals / screens ratio used for creating FEX groups in naval combat | [FAI]

NDefines.NAI.MIN_SUPPORT_SHIP_RATIO = 0.5  -- vanilla 0.7 | if support ship ratio is below this, steal other ships. | [FAI]
NDefines.NAI.MIN_MAIN_SHIP_RATIO_TO_REINFORCE = 0.5  -- vanilla 0.5 | the main ships will be tried to reinforce this level.
NDefines.NAI.MIN_SUPPORT_SHIP_RATIO_TO_REINFORCE = 0.5  -- vanilla 0.9 | the support ships will be tried to reinforce this level. | [FAI]
NDefines.NAI.MIN_MAIN_SHIP_TO_SPARE = 0.5  -- vanilla 0.7 | can only steal ships from a task force if their main ship ratio is above this. | [FAI]
NDefines.NAI.MIN_SUPPORT_SHIP_TO_SPARE = 0.5  -- vanilla 1.0 | can only steal ships from a task force if their support ship ratio is above this. | [FAI]
NDefines.NAI.MIN_MAIN_SHIP_RATIO_TO_MERGE = 0.5  -- vanilla 0.7 | try merge task force if main ship ratio is lower than this. | [FAI]
NDefines.NAI.MAX_MAIN_SHIP_RATIO_TO_MERGE = 1.0  -- vanilla 1.001 | if resulting main ship ratio would be at most this, allow merging into this task force. | [FAI]

NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_MINE_SWEEPING_PRIO_MAX_MINES = 250  -- vanilla 1000 | if there are this many mines near our owned states, mine sweeping reaches max prio
NDefines.NAI.MISSING_CONVOYS_BOOST_FACTOR = 75.0  -- vanilla 50.0 | The more convoys a country is missing, the more resources it diverts to cover this.

NDefines.NAI.NAVAL_MISSION_MINES_PLANTING_NEAR_OWNED = 80000  -- vanilla 40000
NDefines.NAI.NAVAL_MISSION_MINES_SWEEPING_NEAR_OWNED = 100000  -- vanilla 60000 | How likely the AI will do the sweeping missions. The value is scaled by the amount of mines to sweep.

NDefines.NAI.REGION_THREAT_LEVEL_TO_AVOID_REGION = 25 * 5  -- vanilla 25 * 10, -- How much threat must be generated in region ( by REGION_THREAT_PER_SUNK_CONVOY ) so the AI will decide to mark the region as avoid | [FAI]
NDefines.NAI.REGION_THREAT_LEVEL_TO_BLOCK_REGION = 25 * 200  -- vanilla 25 * 100, -- How much threat must be generated in region ( by REGION_THREAT_PER_SUNK_CONVOY ) so the AI will decide to mark the region as avoid | [FAI]
NDefines.NAI.CONVOY_ESCORT_MUL_FROM_NO_CONVOYS = 0  -- vanilla 0.02 | score multiplier when no convoys are around
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_CONVOY_DEFENSE_MAX_CONVOY_THREAT = 500  -- vanilla 1500 | AI will increase screen assignment for escort missions as threate increases | [FAI]

NDefines.NAI.MAX_SCREEN_FORCES_FOR_INVASION_SUPPORT = 0.2  -- vanilla 0 | max ratio of screens forces to be used in naval invasion missions | [FAI]
NDefines.NAI.MAX_CAPITAL_FORCES_FOR_INVASION_SUPPORT = 0.2  -- vanilla 0 | max ratio of capital forces to be used in naval invasion missions | [FAI]
NDefines.NAI.MAX_PATROL_TO_STRIKE_FORCE_RATIO = 8.0  -- vanilla 4.0 | maximum patrol/strike force ratio | [FAI]

NDefines.NAI.PATROL_FLEETS_PER_INVASION_REGION_ON_PATH = 4  -- vanilla 2 | How many STL patrol fleet templates should the AI try to use when generating dominance | [FAI]
NDefines.NAI.DANGEROUS_DISTANCE_TO_CAPITAL = 500.0  -- vanilla 1000.0 | Distance in pixels from the target province to capital location where the AI will add the naval invasion defense importance | [FAI]

NDefines.NAI.ESTIMATED_CONVOYS_PER_DIVISION = 18  -- vanilla 6 | Not always correct, but mainly used to make sure AI does not go crazy | [FAI]
NDefines.NAI.NAVAL_MISSION_INVASION_BASE = 30000  -- vanilla 1000 | Base score for region with naval invasion (modified dynamically by prioritizing orders) | [FAI]

NDefines.NAI.MIN_FUEL_RATIO_TO_NOT_IGNORE_STRIKE_FORCE_COST = 0.2  -- vanilla 0.0 | ai will still assign strike forces unless fuel ratio drops below this one
NDefines.NAI.MIN_FUEL_RATIO_TO_NOT_IGNORE_INVASION_SUPPORT_COST = 0  -- vanilla 0.0 | ai will still naval invasion support forces unless fuel ratio drops below this one






 -- =====================================================================================
 -- VNR NAVY AI — FLEET COMPOSITION
 -- =====================================================================================
 -- [VNR] All values in this section sourced from the VNR Navy AI overhaul mod
 -- Note: some of these may not apply when ai_navy strategy is active

NDefines.NAI.NAVY_PREFERED_MAX_SIZE = 45  -- vanilla 25 | AI will generally attempt to merge fleets into this size, but as a soft limit. | [VNR]
NDefines.NAI.CARRIER_TASKFORCE_MAX_CARRIER_COUNT = 6  -- vanilla 4 | optimum carrier count for carrier taskforces | [VNR]
NDefines.NAI.CAPITAL_TASKFORCE_MAX_CAPITAL_COUNT = 10  -- vanilla 12 | optimum capital count for capital taskforces | [VNR]
NDefines.NAI.SCREEN_TASKFORCE_MAX_SHIP_COUNT = 30  -- vanilla 12 | optimum screen count for screen taskforces | [VNR]
NDefines.NAI.SUB_TASKFORCE_MAX_SHIP_COUNT = 20  -- vanilla 16 , -- optimum sub count for sub taskforces | [VNR]
NDefines.NAI.SCREENS_TO_CAPITAL_RATIO = 3  -- vanilla 4.0 | screens to capital/carrier count in carrier & capital taskforces | [VNR]
NDefines.NAI.CAPITALS_TO_CARRIER_RATIO = 1.5  -- vanilla 1.5 | capital to carrier count in carrier taskfoces | [VNR]
NDefines.NAI.MIN_CAPITALS_FOR_CARRIER_TASKFORCE = 6  -- vanilla 6 | carrier fleets will at least have this amount of capitals | [VNR]
NDefines.NAI.REPAIR_TASKFORCE_SIZE = 5  -- vanilla 4 | repair taskforce sizes are limited to this many ships | [VNR]
NDefines.NAI.MAIN_SHIP_RATIO_TO_SPLIT = 1.6  -- vanilla 1.8 | if main ship ratio in a task force is larger than this, split it. (If a carrier TF wants 4 carriers (see defines above), but it has more than [this * 4] carriers, then we try to split the TF.) | [VNR]
NDefines.NAI.MIN_MAIN_SHIP_RATIO = 0.5  -- vanilla 0.3 | if main ship ratio is below this, steal other ships. | [VNR]
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_CONVOY_DEFENSE_MIN = 0.10  -- vanilla 0.20 | maximum ratio of all screen-ships forces to be used in convoy defense (increases up to max as AI loses convoys). | [VNR]
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_CONVOY_DEFENSE_MAX = 0.25  -- vanilla 0.70 | maximum ratio of all screen-ships forces to be used in convoy defense (increases up to max as AI loses convoys). | [VNR]
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_MINE_LAYING = 0.0  -- vanilla 0.10 | maximum ratio of screens forces to be used in mine laying | [VNR]
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_MINE_SWEEPING_PRIO = 0.20  -- vanilla 0.8 | if you have mines near your owned states, you will start priotize mine missions and will assign this ratio of screens | [VNR]
NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_MINE_SWEEPING_PRIO_MIN_MINES = 250  -- vanilla 10 | if there are at least this many mines near our owned states, we will prioritize mine sweeping | [VNR]
NDefines.NAI.SUGGESTED_NUM_MAX_CARRIERS = 4  -- vanilla 4 | We don't know exactly how many planes we should use when evaluating AI build so we need a suggested number to start things off. ALso used for task force suggestions list. | [VNR]
NDefines.NNavy.MAX_SHIP_COUNT_FOR_DOMINANCE_PATROL_ROLE_ASSIGNMENT = 8  -- vanilla 15 | define the maximum number of ships that should be in a task force for it to be considered a dominance building patrol (provided they have any capitals as well) | [VNR]
NDefines.NNavy.MIN_SHIP_COUNT_FOR_TASK_FORCE_ROLE_ASSIGNMENT = 1  -- vanilla 2 | define the minimum number of ship that should be in a task force for it to be considered a patrol or an escort task force (used to the insignia assignment, see TASK_FORCE_ROLE_TO_INSIGNIA) | [VNR]

 -- =====================================================================================
 -- VNR NAVY AI — PRODUCTION & DESIGNS
 -- =====================================================================================
NDefines.NAI.SHIPS_PRODUCTION_BASE_COST = 25000  -- vanilla 10000 | Used by the AI to normalize IC values when picking what ship to build. | [VNR]
NDefines.NAI.NAVAL_DOCKYARDS_SHIP_FACTOR = 2.5  -- vanilla 1.5 | The extent to which number of dockyards play into amount of sips a nation wants | [VNR]
NDefines.NAI.PRODUCTION_MAX_PROGRESS_TO_SWITCH_NAVAL = 0  -- vanilla 0.1 | AI will not replace ships being built by newer types if progress is above this | [VNR]
NDefines.NAI.PRODUCTION_WAIT_TO_FINISH_IF_EXPENSIVE = 0.02  -- vanilla 0.1 | If produced item is expensive (producing less than one/week), wait to finish item if progress is above this | [VNR]
NDefines.NAI.WANTED_CARRIER_PLANES_PER_CARRIER_CAPACITY_FACTOR = 2  -- vanilla 1.5 | Scales how many carrier planes the AI want per carrier deck space. | [VNR]
NDefines.NAI.WANTED_CARRIER_PLANES_PER_CARRIER_CAPACITY_IN_PRODUCTION_FACTOR = 1.2  -- vanilla 1 | Scales how many carrier planes the AI want per deck space of carriers in production. | [VNR]
NDefines.NAI.CARRIER_CAPACITY_IN_PRODUCTION_MAX_DAYS_LEFT_TO_INCLUDE_FACTOR = 180  -- vanilla 365 | Carriers in production that will take more days to complete than this value will be ignored when calculating the above. | [VNR]
NDefines.NAI.AI_WANTED_CARRIER_BASED_PLANES_FACTOR = 1.5  -- vanilla 1.0 | Factor applied to desire for carrier based planes (total carrier space * define) | [VNR]
NDefines.NAI.DESIRE_USE_XP_TO_UNLOCK_NAVAL_DOCTRINE = 1  -- vanilla 0.5 | How quickly is desire to unlock naval doctrines accumulated? | [VNR]
NDefines.NAI.DESIRE_USE_XP_TO_UPGRADE_NAVAL_EQUIPMENT = 1  -- vanilla 1.0 | How quickly is desire to update/create naval equipment variants accumulated? | [VNR]
NDefines.NAI.DEFAULT_MODULE_VARIANT_CREATION_XP_CUTOFF_NAVY = 30  -- vanilla 50 | Same as above but for the ship designer. | [VNR]
NDefines.NAI.VARIANT_CREATION_XP_RESERVE_NAVY = 30  -- vanilla 50 | Same as above but for navy XP. | [VNR]
NDefines.NAI.DEFAULT_MODULE_VARIANT_CREATION_XP_CUTOFF_AIR = 15  -- vanilla 25 | Same as above but for the plane designer. | [VNR]
NDefines.NAI.VARIANT_CREATION_XP_RESERVE_AIR = 30  -- vanilla 50 | Same as above but for air XP. | [VNR]
NDefines.NAI.CONVOY_NEED_SAFETY_BUFFER = 1.60  -- vanilla 1.30 | AI will try and keep 15% more convoys than what it needs. | [VNR]

 -- =====================================================================================
 -- VNR NAVY AI — MISSIONS & PRIORITIES
 -- =====================================================================================
NDefines.NAI.PEACE_TIME_NAVY_FUEL_FACTOR = 0.75  -- vanilla 0.25 | Percentage of fuel available to navy that is allowed to use for missiosn during peace time | [VNR]
NDefines.NAI.AI_MIN_DOMINANCE_MARGIN = 250  -- vanilla 200 | When trying to get control of a region, AI will try to exceed the required dominance by at least this amount | [VNR]

NDefines.NAI.MIN_NAVAL_MISSION_PRIO_TO_ASSIGN = {  -- vanilla { | priorities for regions to get assigned to a mission
	0,   -- HOLD
	200, -- PATROL
	200, -- STRIKE FORCE
	200, -- CONVOY RAIDING
	100, -- CONVOY ESCORT
	100, -- MINES PLANTING
	100, -- MINES SWEEPING
	0,   -- TRAIN
	0,   -- RESERVE_FLEET
	100, -- NAVAL INVASION SUPPORT
}

NDefines.NAI.HIGH_PRIO_NAVAL_MISSION_SCORES = {  -- vanilla { | priorities for regions to get assigned to a mission
	0,      -- HOLD
	100000, -- PATROL
	50000,  -- STRIKE FORCE
	1500,   -- CONVOY RAIDING
	1000,   -- CONVOY ESCORT
	-1,     -- MINES PLANTING
	300,    -- MINES SWEEPING
	0,      -- TRAIN
	0,      -- RESERVE_FLEET
	1000,   -- NAVAL INVASION SUPPORT
}

NDefines.NAI.MAX_MISSION_PER_TASKFORCE = {  -- vanilla { | max mission region/taskforce ratio
	0,   -- HOLD
	1.5, -- PATROL
	3,   -- STRIKE FORCE
	1.5, -- CONVOY RAIDING
	4,   -- CONVOY ESCORT
	2,   -- MINES PLANTING
	2,   -- MINES SWEEPING
	0,   -- TRAIN
	0,   -- RESERVE_FLEET
	3,   -- NAVAL INVASION SUPPORT
}

NDefines.NAI.CONVOY_ESCORT_SCORE_FROM_CONVOYS = 25  -- vanilla 15 | score for each convoy you have in area | [VNR]
NDefines.NAI.MAX_ALLOWED_NAVAL_DANGER = 100  -- vanilla 80 | AI will ignore naval paths that has danger value of above this threshold while assigning units | [VNR]
NDefines.NAI.REGION_THREAT_PER_SUNK_CONVOY = 20  -- vanilla 25 | Threat value per convoy sunk in a region. Decays over time. | [VNR]
NDefines.NAI.REGION_CONVOY_DANGER_DAILY_DECAY = 2  -- vanilla 1 | When convoys are sunk it generates threat in the region which the AI uses to prio nalval missions | [VNR]
NDefines.NAI.DANGEROUS_ENEMY_ARMY_SIZE = 150  -- vanilla 100 | If the size of the enemy's army of the attacking country is more than this value, the AI will add naval invasion defense importance | [VNR]

NDefines.NAI.NAVAL_STRIKE_FORCE_OBJECTIVE_IMPORTANCE = {  -- vanilla { -- ordering of this list is important! | [VNR]
	0.1875,  -- invasion support
	0.2,     -- invasion defense
	0, 0,    -- others (MineSweeping, MineLaying)
	0.0625,  -- generic coast defense
	0, 0,    -- others (ConvoyRaiding, ConvoyProtection)
	0.275,   -- naval dominance strategy (vanilla 0.125)
	0, 0, 0  -- others (Training, NavalBlockade, StrikeForce)
}

NDefines.NAI.CONVOY_RAIDING_TARGET_RECALC_DAYS = 30  -- vanilla 15 | Each X days, the AI will reevaluate which regions to convoy raid (because enemy convoy usage or trade routes might change) | [VNR]
NDefines.NAI.STRIKE_FORCE_TARGET_RECALC_DAYS = 20  -- vanilla 5 | Each X days, the AI will reevaluate which regions to put strike forces in (because patrol coverage will change) | [VNR]
NDefines.NAI.AI_OBJECTIVE_DEFAULT_TARGET_RECALC_DAYS = 20  -- vanilla 7 | Each X days, the AI will reevaluate which regions to target for naval missions (this is the default value, but can be overriden by specific objectives, see CONVOY_RAIDING_TARGET_RECALC_DAYS) | [VNR]
NDefines.NAI.MAX_FULLY_TRAINED_SHIP_RATIO_FOR_TRAINING = 0.95  -- vanilla 0.7 | ai will not train a taskforce if fully trained ships are above this ratio | [VNR]
NDefines.NNavy.AI_MAX_TASKFORCES_PER_TRAINING_OBJECTIVE = 20  -- vanilla 5 | Max number of taskforces we desire for AI to put in each fleet that is training. | [VNR]
NDefines.NAI.MAX_FUEL_CONSUMPTION_RATIO_FOR_AIR_TRAINING = 0.35  -- vanilla 0.20 | ai will use at most this ratio of affordable fuel for air training | [VNR]
NDefines.NAI.MAX_FUEL_CONSUMPTION_RATIO_FOR_NAVY_TRAINING = 0.50  -- vanilla 0.20 | ai will use at most this ratio of affordable fuel for naval training | [VNR]

 -- =====================================================================================
 -- VNR NAVY AI — MISC
 -- =====================================================================================
NDefines.NAI.NAVAL_BASE_RATIO_ALLOCATED_FOR_REPAIRS = 0.1  -- vanilla 0.25 | ai will allocate at most this ratio of dockyards for repairs in peace time | [VNR]
NDefines.NAI.NAVAL_BASE_RATIO_ALLOCATED_FOR_REPAIRS_IN_WAR_TIME = 0.5  -- vanilla 0.6 | ai will allocate at most this ratio of dockyards for repairs in war time | [VNR]
NDefines.NAI.SHIP_STR_RATIO_PUT_ON_REPAIRS = 0.8  -- vanilla 0.8 | if ships are damaged below this ratio, they are put for repairs | [VNR]
NDefines.NAI.NAVAL_ACCESS_SCORE_PENALTY_PER_EXISTING_ACCESS_AT_WAR = 1000  -- vanilla 150 | [VNR]
NDefines.NAI.NAVAL_ACCESS_SCORE_PENALTY_PER_EXISTING_ACCESS = 500  -- vanilla 250 | [VNR]
NDefines.NAI.AIR_BASE_ACCESS_SCORE_PENALTY_PER_EXISTING_ACCESS_AT_WAR = 1000  -- vanilla 150 | [VNR]
NDefines.NAI.AIR_BASE_ACCESS_SCORE_PENALTY_PER_EXISTING_ACCESS = 800  -- vanilla 250 | [VNR]













-------------------------------------------------------------------------------------------------------------------------------------------------
-- FRONTLINE AI
-------------------------------------------------------------------------------------------------------------------------------------------------


NDefines.NAI.DESPERATE_AI_MIN_UNIT_ASSIGN_TO_ESCAPE = 5  -- vanilla 0 | AI will assign at least this amount of units to break from desperate situations
NDefines.NAI.DESPERATE_AI_WEAK_UNIT_STR_LIMIT = 0.7  -- vanilla 0.35 | ai will increase number of units assigned to break from desperate situations when units are start falling lower than this str limit
NDefines.NAI.DESPERATE_AI_MIN_ORG_BEFORE_ATTACK = 0.35  -- vanilla 0.3 | ai will wait for this much org to attack an enemy prov in desperate situations
NDefines.NAI.DESPERATE_AI_MIN_ORG_BEFORE_MOVE = 0.15  -- vanilla 0.06 | ai will wait for this much org to move in desperate situations
NDefines.NAI.DESPERATE_ATTACK_WITHOUT_ORG_WHEN_NO_ORG_GAIN = 120  -- vanilla 120 | if ai can't regain enough org to attack in this many hours, it will go truly desperate and attack anyway (still has to wait for move org)

NDefines.NAI.FRONT_EVAL_UNIT_ACCURACY = 3.0  -- vanilla 1.0 | scale how stupid ai will act on fronts. 0 is potato | [FAI] [SUPERCHARGER]









--------------------------------------------------------------------------------------------------------------
-- RESEARCH
--------------------------------------------------------------------------------------------------------------

NDefines.NAI.RESEARCH_DAYS_BETWEEN_WEIGHT_UPDATE = 1

NDefines.NAI.RESEARCH_AHEAD_BONUS_FACTOR = 50.0

NDefines.NAI.MAX_AHEAD_RESEARCH_PENALTY = 7
NDefines.NAI.RESEARCH_BONUS_FACTOR = 50 				                       		-- To which extent AI should care about bonuses to research
NDefines.NAI.XP_RATIO_REQUIRED_TO_RESEARCH_WITH_XP = 3.0		-- AI will at least need this amount of xp compared to cost of a tech to reserch it with XP			
NDefines.NAI.RESEARCH_WITH_XP_AI_WEIGHT_MULT = 1.5 				-- AI will bump score of a research with this mult if it can use XP

NDefines.NAI.RESEARCH_NAVAL_DOCTRINE_NEED_GAIN_FACTOR = 0.075 -- Multiplies value based on relative naval industry size / country size.

NDefines.NAI.RESEARCH_NEW_WEIGHT_FACTOR = 0.5 			-- Impact of previously unexplored tech weights. Higher means more random exploration.
NDefines.NAI.RESEARCH_AHEAD_OF_TIME_FACTOR = 1.5 		-- To which extent AI should care about ahead of time penalties to research
NDefines.NAI.RESEARCH_BASE_DAYS = 60					-- AI adds a base number of days when weighting completion time for techs to ensure it doesn't only research quick techs

NDefines.NAI.RESEARCH_YEARS_BEHIND_FACTOR = 0.3 -- (was 0.2) --To which extent AI should care about not falling behind (i.e. increase weight for old tech)

NDefines.NAI.RESEARCH_LAND_DOCTRINE_NEED_GAIN_FACTOR = 0.12 -- Multiplies value based on relative military industry size / country size.


--------------------------------------------------------------------------------------------------------------
-- LAND AI
--------------------------------------------------------------------------------------------------------------


NDefines.NAI.ASSIGN_TANKS_TO_WAR_FRONT = 60.0  -- vanilla 6.0 | Scoring factor for assigning divisions with 'role = armor' or 'front_role_override = offence' to active war fronts | [FAI] [SUPERCHARGER]
NDefines.NAI.ASSIGN_TANKS_TO_NON_WAR_FRONT = 0.1 -- Vanilla 0.4

NDefines.NAI.UPDATE_SUPPLY_MOTORIZATION_FREQUENCY_HOURS = 20 				-- Vanilla is 52  Check if activating motorization would improve supply situation this often.

NDefines.NAI.CANCEL_COMBAT_DISADVANTAGE_RATIO = 1.0	-- Vanilla 1.5                     -- If the enemy's advantage ratio over us during (normal) combat is more than <value>, allow canceling the attack
NDefines.NAI.CANCEL_COMBAT_MIN_DURATION_HOURS = 24	-- Vanilla 48 						-- Only allow canceling (normal) combat if at least <value> hours have passed
NDefines.NAI.CANCEL_INVASION_COMBAT_DISADVANTAGE_RATIO = 2.8	-- Vanilla 3.5 			-- If the enemy's advantage ratio over us during invasion combat is more than <value>, allow canceling the attack
NDefines.NAI.CANCEL_INVASION_COMBAT_MIN_DURATION_HOURS = 72	-- Vanilla 120			-- Only allow canceling invasion combat if at least <value> hours have passed

NDefines.NAI.MAX_MICRO_ATTACKS_PER_ORDER = 40				                    -- AI goes through its orders and checks if there are situations to take advantage of
NDefines.NAI.MICRO_POCKET_SIZE = 4					-- Pockets with a size equal to or lower than this will be mocroed by the AI, for efficiency.

NDefines.NAI.FRONT_CUTOFF_MIN_EDGE_PROXIMITY = 1

NDefines.NMilitary.PLAN_MIN_AUTOMATED_EMPTY_POCKET_SIZE = 20	-- Vanilla 2 -- The battle plan system will only automatically attack provinces in pockets that has no resistance and are no bigger than these many provinces

NDefines.NAI.MIN_AI_UNITS_PER_TILE_FOR_STANDARD_COHESION = 2.0
NDefines.NAI.MIN_FRONT_SIZE_TO_CONSIDER_STANDARD_COHESION = 2000 -- So the AI moves units properly

NDefines.NAI.MIN_PLAN_VALUE_TO_MICRO_INACTIVE = 0.15

NDefines.NAI.UNIT_ASSIGNMENT_TERRAIN_IMPORTANCE = 14.0

NDefines.NSupply.AI_FRONT_DIVISIONS_PER_SUPPLY_POINT = 0.85


-------------------------
-- naval invasions
-------------------------
NDefines.NAI.MAX_INVASION_SIZE = 64  -- vanilla 24 | max invasion group size | [FAI/BIC]


NDefines.NAI.MIN_INVASION_AREA_SIZE_FOR_FLOATING_HARBORS = 1   -- AI will consider using floating harbors for naval invasion if invasion area is larger than this many provinces

NDefines.NAI.INVASION_TARGET_DISTANCE_DENOMINATOR = 500	-- Vanilla 1000            -- When selecting invasion target, divide this with (pixel) distance to get distance score factor. (Doesn't really affect the relative scoring, but it affects the linearity of the score function.)
NDefines.NAI.INVASION_TARGET_NO_PORT_FACTOR = 0.1	-- Vanilla 0.3                   -- When selecting invasion target, multiply score with this if the target has no port
NDefines.NAI.INVASION_TARGET_TRUNCATION_SELECT_THRESHOLD = 0.8	-- Vanilla 0.6      -- When selecting invasion target, use this threshold for truncation selection. (1.0 means select highest scored target, 0.0 means select randomly from all possible target, 0.5 means select randomly from all targets with more than 50 % of highest score)
NDefines.NAI.INVASION_TARGET_PRIO_NOT_ENEMY_FACTOR = 0.15	-- Vanilla 0.17           -- When calculating priority for an invasion, factor the score with this if the target is not an actual enemy.

NDefines.NAI.FAILED_INVASION_AREA_PRIO_FACTOR = 0.25 ---for every failed invasion on an area, factor that area's invasion prio with this value	
NDefines.NAI.FAILED_INVASION_PORT_PRIO_FACTOR = 0.33 ---for every failed invasion on a target port (province), factor the chance that we try to invade that same port again (relative to other ports)

NDefines.NAI.MIN_INVASION_PLAN_VALUE_TO_EXECUTE = 0.3				-- ai will only activate invasions if it is above this
NDefines.NAI.MIN_INVASION_ORG_FACTOR_TO_EXECUTE = 0.8				-- ai will only activate invasions if average org factor is above this

NDefines.NAI.MAX_INVASION_FRONT_SCORE = 2400										-- max score for naval invasion front scores
NDefines.NAI.MIN_FRONT_SCORE_FOR_AFTER_INVASION_AREAS = 1800						-- min score for army fronts that are created on recently invaded regions
NDefines.NAI.INVASION_COASTAL_PROVS_PER_ORDER = 28									-- AI will consider one extra invasion per number of provinces stated here (num orders = total coast / this)
NDefines.NAI.NAVAL_INVADED_AREA_PRIO_DURATION = 270									-- after successful invasion, AI will prio the enemy area for this number of days
NDefines.NAI.NAVAL_INVADED_AREA_PRIO_MULT = 2.0										-- fronts that belongs to recent invasions gets more prio
NDefines.NAI.MIN_NUM_CONQUERED_PROVINCES_TO_DEPRIO_NAVAL_INVADED_FRONTS = 50		-- if you conquer this amount of provinces after a naval invasion, it will lose its prio status and will act as a regular front
NDefines.NAI.MAX_UNITS_FACTOR_INVASION_ORDER = 1.4									-- Factor for max number of units to assign to naval invasion orders
NDefines.NAI.DESIRED_UNITS_FACTOR_INVASION_ORDER = 1.4								-- Factor for desired number of units to assign to naval invasion orders
NDefines.NAI.MIN_UNITS_FACTOR_INVASION_ORDER = 1.2	

-------------------------
-- convoy escorts
-------------------------


NDefines.NAI.CONVOY_ESCORT_MUL_FROM_NO_CONVOYS = 0 -- score multiplier when no convoys are around

NDefines.NAI.MAX_SCREEN_TASKFORCES_FOR_CONVOY_DEFENSE_MAX_CONVOY_THREAT = 500 -- 1500 -- AI will increase screen assignment for escort missions as threate increases

-------------------------
-- convoy raiding
-------------------------

NDefines.NAI.CONVOY_RAID_SCORE_FROM_CONVOY_INTELLIGENCE = 5  --2.5			 -- each convoy intelligenge will incease raid score by this	

--------------------------------------------------------------------------------------------------------------
-- AIR AI
--------------------------------------------------------------------------------------------------------------


NDefines.NAI.DAYS_BETWEEN_AIR_PRIORITIES_UPDATE = 3                              -- [4]    -- Amount of days between air ai updates priorities for air wings ( from 1 to N )
NDefines.NAI.AIR_SCORE_DISTANCE_IMPACT = 0.5					-- Effect of distance applied to the score calculations
NDefines.NAir.AI_ALLOWED_PLANES_KEPT_IN_RESERVE = 0.0								--AI allowed planes is reduced by this percentage. Overflow will be distributed to the next valid order. Worst case, this will result in this % of planes no being assigned any order.
NDefines.NAI.LAND_DEFENSE_INTERCEPTORS_PER_BOMBERS = 1.4
NDefines.NAI.LAND_COMBAT_OUR_COMBATS_AIR_IMPORTANCE = 160
NDefines.NAI.WANTED_MAX_FUEL_BUFFER_IN_DAYS_FOR_AIR_MAX_CONSUMPTION  = 15
NDefines.NAI.BUILDING_TARGETS_BUILDING_PRIORITIES = {
		'nuclear_reactor',
		'nuclear_reactor_heavy_water',
		'synthetic_refinery',
		'dockyard',
		'industrial_complex',
	}


-------------------------
-- Land combat
-------------------------

NDefines.NAI.LAND_COMBAT_FIGHTERS_PER_PLANE = 2
NDefines.NAI.LAND_COMBAT_ANTI_LOGISTICS_PER_ENEMY_ARMY = 0.10
NDefines.NAI.FRONT_EVAL_UNIT_AIR_SUP_IMPACT = 2.0



-------------------------
-- Construction
-------------------------

NDefines.NAI.CONSTRUCTION_PRIO_FACTOR_OWNED_CORE = 5.0
NDefines.NAI.CONSTRUCTION_PRIO_FACTOR_OWNED_NONCORE = 3.0

NDefines.NAI.NUM_FACTORIES_IN_STATE_TO_WANT_ENERGY_REDUCTION = 10			-- How many mils should we want in a state before we think about building energy reduction cap building
NDefines.NAI.TOTAL_STATE_EXTRACTED_RESOURCES_FOR_BUILDING_RESOURCE_CAP_BUILDING = 100.0	--How many resources required for building a resource inproving infra cap building

	
-------------------------
-- Naval air
-------------------------


NDefines.NAI.NAVAL_IMPORTANCE_SCALE = 2 --0.65						-- Naval total importance scale (every naval score get's multiplied by it)

NDefines.NAI.NAVAL_PATROL_PLANES_PER_SHIP_PATROLLING = 20 --10.0		-- Amount of naval patrol planes per ship on a patrol mission
NDefines.NAI.NAVAL_PATROL_PLANES_PER_SHIP_RAIDING = 40 --10.0		-- Amount of naval patrol planes per ship on a convoy raid mission
NDefines.NAI.NAVAL_PATROL_PLANES_PER_SHIP_ESCORTING = 20 --10.0		-- Amount of naval patrol planes per ship on a convoy escort mission

-----------------
NDefines.NAI.MAX_PATROL_TO_STRIKE_FORCE_RATIO = 8.0  -- vanilla 4.0 | maximum patrol/strike force ratio | [FAI]

---------------------------------------------------------------------------------------------
-- AI SUPPLY/LOGISTICS DEFINES 
--------------------------------------------------------------------------------------------------------------




NDefines.NAI.MAX_DIST_PORT_RUSH = 40.0	--default 20.0			-- If a unit is in enemy territory with no supply it will consider nearby ports within this distance.

NDefines.NAI.AVERAGE_SUPPLY_USE_PESSIMISM = 1.5 --vanilla 1.5  -- Increased multiplier to reflect realistic supply usage.

NDefines.NAITheatre.FRONT_EVAL_UNIT_SUPPLY_AND_ORG_LACK_IMPACT = 1.2	-- Vanilla 1.0; scale how painful the AI thinks a combined lack of supply and organization is for units	

-- NDefines.NAI.MAX_SUPPLY_DIVISOR = 1.25  -- Vanilla 1.75						-- To make sure the AI does not overdeploy divisions. Higher number means more supply per unit. van 2.0


NDefines.NAI.CONSTRUCTION_PRIO_SUPPLY_BUILDING = 3.50
NDefines.NAI.CONSTRUCTION_PRIO_RAILWAY = 20.0
NDefines.NAI.CONSTRUCTION_PRIO_FACTOR_OWNED_CORE = 5.0
NDefines.NAI.CONSTRUCTION_PRIO_FACTOR_OWNED_NONCORE = 2.5
NDefines.NAI.CONSTRUCTION_PRIO_INFRASTRUCTURE = 0.30

NDefines.NAI.RAIDS_CREATE_FREQUENCY_DAYS = 20
NDefines.NAI.RAIDS_COMMAND_POWER_CAP_TO_CREATE = 150.0 
NDefines.NAI.COMMAND_POWER_BEFORE_SPEND_ON_TRAITS = 50.0
NDefines.NAI.ARMY_LEADER_ASSIGN_NR_TRAITS = 0
-----------------
---- LAND AI ----
-----------------

--NDefines.NAI.PLAN_ATTACK_MIN_ORG_FACTOR_LOW = 0.80				            -- Minimum org % for a unit to actively attack an enemy unit when executing a plan
--NDefines.NAI.PLAN_ATTACK_MIN_STRENGTH_FACTOR_LOW = 0.80 --0.4			        -- Minimum strength for a unit to actively attack an enemy unit when executing a plan

--NDefines.NAI.PLAN_ATTACK_MIN_ORG_FACTOR_MED = 0.70							-- (LOW,MED,HIGH) corresponds to the plan execution agressiveness level.
--NDefines.NAI.PLAN_ATTACK_MIN_STRENGTH_FACTOR_MED = 0.70


NDefines.NAI.RESERVE_TO_COMMITTED_BALANCE = 0.2




NDefines.NAI.DIVISION_SUPPLY_RATIO_TO_MOTORIZE = 1.0
NDefines.NAI.ENTRENCHMENT_WEIGHT = 4.0

NDefines.NAI.MIN_FIELD_STRENGTH_TO_BUILD_UNITS = 0.80


NDefines.NAI.AGGRESSIVENESS_CHECK_BASE = 2.0
NDefines.NAI.AGGRESSIVENESS_CHECK_EASY_TARGET = -0.5
NDefines.NAI.AGGRESSIVENESS_CHECK_CAREFUL = 1.0	

NDefines.NAI.ASSIGN_TANKS_TO_MOUNTAINS = -15
NDefines.NAI.ASSIGN_TANKS_TO_JUNGLE = -20


NDefines.NAI.FRONT_EVAL_UNIT_AIR_SUP_IMPACT = 2.0
NDefines.NAI.AI_FRONT_MOVEMENT_FACTOR_FOR_READY = 0.10


--------------------------------------
------ Changing Careful AI -----------
--------------------------------------
-- So I don't know a single person who actually uses the careful attack plan. Therefore i'm gonna heavily change it for the AI use.

-- NDefines.NMilitary.PLAN_EXECUTE_CAREFUL_LIMIT = 15                -- When looking for an attack target, this score limit is required in the battle plan to consider province for attack
-- NDefines.NMilitary.PLAN_EXECUTE_CAREFUL_MAX_FORT = 8				-- If execution mode is set to careful, units will not attack provinces with fort levels greater than or equal to this
-- Defines.NAI.PLAN_EXECUTE_SUPPLY_CHECK = { 0.6, 0.4, 0.7, 1.0, 0.6 }
-- NDefines.NAI.PLAN_ATTACK_MIN_ORG_FACTOR_LOW = 0.75		-- Minimum org % for a unit to actively attack an enemy unit when executing a plan
-- NDefines.NAI.PLAN_ATTACK_MIN_STRENGTH_FACTOR_LOW = 0.75	-- Minimum strength for a unit to actively attack an enemy unit when executing a plan

-- NDefines.NAI.PLAN_ATTACK_MIN_STRENGTH_FACTOR_MED = 0.65 --So you don't hurt yourself. Too bad.

-- NDefines.NAI.PLAN_VALUE_TO_EXECUTE = -0.35				-- AI will typically avoid carrying out a plan it below this value (0.0 is considered balanced).

-- NDefines.NAI.FRONT_BULGE_RATIO_LOWER_CUTOFF = 0.85  -- vanilla 0.95 | If local bulginess drops below this, a point of interest is found | [FAI]
-- NDefines.NAI.FRONT_BULGE_RATIO_UPPER_CUTOFF = 1.4  -- vanilla 1.5 | If total bulginess is lower than this, the front is ignored. | [FAI]
-- NDefines.AI_PING_FORCE_CONCENTRATION_CAREFUL_FACTOR = 0.8	-- base is 0.5 --- AI strategy factor for FC in careful order execution mode






----- AIFC---------



NDefines.AIFC_UNIT_NUDGE_FREQUENCY_DAYS = 8.0

NDefines.NAI.AIFC_PATH_MAX_COST = 5
NDefines.NAI.AIFC_TARGET_SUPPLY_HUB_BASE_SCORE = 25.0
NDefines.NAI.AIFC_TARGET_NAVAL_BASE_BASE_SCORE = 15.0
NDefines.NAI.AIFC_TARGET_NAVAL_BASE_SCORE_PER_LEVEL = 2.0
NDefines.NAI.AIFC_PATH_COST_TRN_MOUNTAINS = 1.5
NDefines.NAI.AIFC_PATH_COST_TRN_MARSH = 1.5
NDefines.NAI.AIFC_PATH_COST_TRN_PLAINS = 1.2
NDefines.NAI.AIFC_PATH_COST_TRN_FOREST = 1.5
NDefines.NAI.AIFC_PATH_COST_TRN_URBAN = 1.00
NDefines.NAI.AIFC_PATH_COST_ADJ_RIVER = 1.5
NDefines.NAI.AIFC_PATH_COST_ADJ_RIVER_LARGE = 2
NDefines.NAI.AIFC_PATH_COST_RAILWAY_CONNECTION = 0.90
NDefines.NAI.AIFC_PATH_COST_HAS_SUPPLY_HUB = 0.70

NDefines.NAI.AIFC_TARGET_SHORT_PATH_PENALTY_FACTOR = 0.0


NDefines.NAI.AIFC_REFRESH_NEED_PER_DAY = 1.5
NDefines.NAI.AIFC_FRESHNESS_BASE_VALUE = 45.0                 --45         -- AIFC fronts have a "freshness value" which decreases if no progress is made. When it reaches zero, it will give up on the current target and try another.
NDefines.NAI.AIFC_REFRESH_NEED_SUPPLY_FACTOR_PER_DAY = 1.0		--.8		-- Decrease freshness value with this multiplied by average supply ratio every day.
NDefines.NAI.AIFC_FRESHNESS_ADD_ON_PROGRESS = 10.0 			--.25	-- Increase freshness value with this when we advance a province along the target path
NDefines.NAI.AIFC_ACTIVATE_AVG_ORG_RATIO_THRESHOLD = 0.5           --.3    -- Only activate the offensive order if average organisation is above this.
NDefines.NAI.AIFC_OFFENSIVE_DEACTIVATION_DAYS_THRESHOLD = 5            --5 -- Deactivate the offensive order only if the conditions have been unfulfilled for this many days.

NDefines.NAI.AIFC_CA_DIVISIONS_PER_PROVINCE = 1.0
NDefines.NAI.AIFC_UNIT_RATIO_BASE = 0.10 --.15 -- After fulfilling minimum front unit needs, this ratio of the "extra"/desired units can be allocated to AI force concentration duty