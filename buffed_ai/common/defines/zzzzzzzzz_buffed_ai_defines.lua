-- buffed_ai: keep the faster_fps_and_buffed_armor values over the bundled Better AI / Frontline AI defines.
-- The file name must sort after zzzzzzzz_FAI_frontlineai_defines.lua.
-- Keep in sync with faster_fps_and_buffed_armor/common/defines/zz_ffba_defines.lua (checked by test_balance.py).
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_TEMPLATE = 30 -- FAI 5
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_DOCTRINE = 90 -- FAI 7
NDefines.NAI.DAYS_BETWEEN_CHECK_BEST_EQUIPMENT = 30 -- FAI 5
NDefines.NAI.RESEARCH_DAYS_BETWEEN_WEIGHT_UPDATE = 20 -- FAI 1
NDefines.NAI.UPGRADE_DIVISION_RELUCTANCE = 14 -- FAI 3
NDefines.NAI.AI_OBJECTIVE_DEFAULT_TARGET_RECALC_DAYS = 7 -- FAI 20
NDefines.NAI.STRIKE_FORCE_TARGET_RECALC_DAYS = 7 -- FAI 20
NDefines.NAI.HOURS_BETWEEN_ENCIRCLEMENT_DISCOVERY = 336 -- FAI 24
NDefines.NAI.AIFC_UPDATE_FREQUENCY_DAYS = 12 -- FAI 3
NDefines.NAI.AIFC_UNIT_NUDGE_FREQUENCY_DAYS = 30 -- FAI 15
NDefines.NAI.REASSIGN_TO_ANOTHER_FRONT_FACTOR = 0.35 -- FAI 0.4
NDefines.NAI.REASSIGN_TO_ANOTHER_FRONT_IF_IN_COMBAT_FACTOR = 0.1 -- FAI 0.1
NDefines.NAI.RESERVE_TO_COMMITTED_BALANCE = 0.2 -- FAI 0.5
