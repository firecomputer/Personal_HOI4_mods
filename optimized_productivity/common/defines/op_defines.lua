-- Optimized Productivity - global production nerf (v1.4.0)
-- Players get op_player_industrial_support to restore v1.3 levels; AI stays nerfed.

-- Military / naval output ~ -50% vs vanilla
NDefines.NProduction.BASE_FACTORY_SPEED_MIL = 1.75			-- vanilla 3.5, v1.3 2.5
NDefines.NProduction.BASE_FACTORY_SPEED_NAV = 1.0			-- vanilla 2.0, v1.3 1.4
NDefines.NProduction.POWERED_FACTORY_SPEED_MIL = 2.25		-- vanilla 4.5, v1.3 3.2
NDefines.NProduction.POWERED_FACTORY_SPEED_NAV = 1.25		-- vanilla 2.5, v1.3 1.8

-- Production efficiency: lower cap, slower growth
NDefines.NProduction.BASE_FACTORY_MAX_EFFICIENCY_FACTOR = 30	-- vanilla 50, v1.3 35
NDefines.NProduction.BASE_FACTORY_EFFICIENCY_GAIN = 0.2		-- vanilla 1, v1.3 0.5

-- Consumer goods floor
NDefines.NProduction.MINIMUM_NUMBER_OF_FACTORIES_TAKEN_BY_CONSUMER_GOODS_PERCENT = 0.25	-- vanilla 0.1

-- Resource bonus per infrastructure level
NDefines.NBuildings.INFRASTRUCTURE_RESOURCE_BONUS = 0.05	-- vanilla 0.15
