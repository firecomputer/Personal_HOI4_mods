================================================================================
  VANILLA AND MORE UNITS
  33 new land battalions for Hearts of Iron IV - available to every country
================================================================================

WHAT THIS MOD DOES
------------------
Vanilla gives you rangers, mountaineers, marines and paratroopers, and then
stops. There is no mountain artillery, no desert division, no assault infantry,
no way to put a few tanks in a rifle battalion. This mod adds 33 battalions that
fill those gaps, and gives them proper 3D models and counter icons.

Everything here is available to ALL 439 countries. No unit, model or icon is
locked to a nation. Play Siam or Bolivia and you get exactly what Germany gets.


================================================================================
  THE UNITS
================================================================================
  SF = counts against your special forces cap.

INFANTRY
  Light Infantry Battalion            always available
  Heavy Infantry Battalion            always available
  Garrison Battalion                  always available
  Home Guard Battalion                always available
  Pack Infantry                       Mountaineers I or Rangers I
  Shock Troops                     SF Support Equipment
  Desert Infantry                  SF Rangers I or Mountaineers I
  Rangers with Light Tanks         SF Light Tank + Rangers I
  Mountaineers with Light Tanks    SF Light Tank + Mountaineers I
  Infantry with Light Tanks           Light Tank or GW Tank
  Infantry with Medium Tanks          Medium Tank
  Infantry with Heavy Tanks           Heavy Tank
  Infantry with Modern Tanks          Modern Tank

MOBILE
  Mounted Rangers                  SF Rangers I
  Mounted Mountaineers             SF Mountaineers I
  Elephant Mountaineers            SF Mountaineers I
  Armored Car Rangers              SF Armored Car I + Rangers I
  Armored Car Mountaineers         SF Armored Car I + Mountaineers I
  Mechanized Shock Troops             Support Equipment + Mechanized
  Desert Motorized                    Rangers I or Mountaineers I, + Motorized
  Desert Mechanized                   Rangers I or Mountaineers I, + Mechanized

ARMOR
  Desert Light Tanks                  Rangers I or Mountaineers I, + Light Tank

ARTILLERY / AA
  Mountain Artillery               SF Towed Artillery + Mountaineers I
  Ranger Artillery                 SF Towed Artillery + Rangers I
  Pack Artillery                   SF Towed Artillery + Mountaineers I or Rangers I
  Mountain Anti-Air                SF Anti-Air + Mountaineers I or Rangers I

SUPPORT COMPANIES
  Forward Headquarters                always available
  Semi-Armored Headquarters           always available
  Armored Headquarters                always available
  Reserve Personnel                   always available
  Light Support Company               always available
  Mountaineer Ranger Recon         SF Recon + Mountaineers I or Rangers I
  Mechanized Recon Company            Recon + Mechanized

NAMING RULE
  "X with Tanks"  = an infantry battalion carrying a few tanks -> INFANTRY tab
  "X Tanks"       = a real tank battalion, no riflemen         -> ARMOR tab
  Desert Light Tanks is 50 chassis and zero rifles. Rangers with Light Tanks is
  100 rifles and 12 chassis. They are different things and sit in different tabs.


================================================================================
  HOW UNLOCKING WORKS
================================================================================
Nothing to click. Every battalion starts active = no and is switched on the
moment you have the required vanilla technologies. A hidden technology does the
switching (common/technologies/BIU_unit_gates.txt) and a weekly on_action grants
it (common/on_actions/BIU_on_actions.txt). Nothing appears in your tech tree.

Units with no researchable tech of their own - militia, camelry, elephantry, the
HQ companies - are handed out at game start instead.

TWO DLC PITFALLS THIS MOD WORKS AROUND
  Arms Against Tyranny hides tech_special_forces entirely
    (allow_branch = { NOT = { has_dlc = "Arms Against Tyranny" } } in vanilla).
    With AAT installed nobody can ever research it, so anything gated behind it
    would be permanently unbuildable. The desert family now unlocks from
    Rangers I, with Mountaineers I as a DLC-free fallback.

  No Step Back renamed every tank chassis technology
    basic_light_tank -> basic_light_tank_chassis, gwtank -> gwtank_chassis, etc.
    Every tank gate accepts BOTH spellings, so it works with and without NSB.


================================================================================
  SPECIAL FORCES
================================================================================
14 units count against the cap, 19 do not.

  CAPPED     every ranger and mountaineer unit, plus Desert Infantry and
             Shock Troops.
  UNCAPPED   Pack Infantry, the desert vehicles, Mechanized Shock Troops,
             Mechanized Recon, and the plain infantry / tank-infantry / HQ units.

The cap itself is raised well above vanilla in common/defines/47_defines.lua
(0.25 base / 100 minimum, against vanilla's 0.05 / 24). Change it there.

Pack Infantry deliberately keeps category_mountaineers and category_rangers
while staying uncapped, so the Special Forces subdoctrine tree still improves it
(roughly +15% soft attack, +20 org, +10% defence, -0.02 supply at full mastery).
Strip those two categories from its block if you would rather it gained nothing.

WHAT THE FLAG ACTUALLY BUYS
  special_forces = yes     counts against the cap, picks up
                           special_forces_attack_factor and friends
  category_special_forces  the 5% acclimatization from tech_special_forces and
                           the generic special forces subdoctrines
  NOT the mountaineer/ranger upgrade techs - those buff by SUB_UNIT NAME
  (mountaineers = {...}, ranger_battalion = {...}), never by category, so they
  never reach a modded unit either way.


================================================================================
  MODELS AND ICONS
================================================================================
66 entities in gfx/entities/BIU_unit_skins.asset, every one of them TAGLESS.

HOI4 resolves a model as
    <TAG>_<sprite>_entity -> <culture>_gfx_<sprite>_entity -> <sprite>_entity
Only that last, tagless form answers for every country, so that is the only form
this mod defines. 18 units carry a custom skin; the rest use vanilla sprites.

VEHICLE AND TANK SKINS
  A vanilla motorized/mechanized model is not one mesh. It is an invisible
  motorized_frame_mesh carrying a "vehicle" attach and an "infantry" attach.
  Swapping only the infantry slot puts our uniforms in a stock vehicle. The same
  trick puts a tank in the vehicle slot for the tank-carrying battalions.

  Anything riding in a frame is scaled to 0.6-1.0 to sit correctly next to the
  0.8-scale riders. Retune BIU_skin_tank_light/medium/heavy_entity if you want a
  different size - that is why they are separate entities.

COUNTER ICONS
  32 large icons (152x42, two 76x42 frames: green art | NATO box) and 32 on-map
  icons (60x12, two 30x12 frames: pictogram | NATO box). Both were built to
  vanilla's measured format, including brightness.

TEXTURE FILENAMES
  Several .dds files still carry GER_ names. A mesh stores its texture filename
  as a hard string inside the binary, so renaming the texture makes the model
  render untextured. The prefix is leftover text, not a country lookup - these
  models are tagless and reach every nation.


================================================================================
  DLC
================================================================================
The mod runs on a bare Hearts of Iron IV install with two exceptions, both of
which are MODELS ONLY - the units themselves always work.

  Sd.Kfz. 222 on the armoured cars     needs La Resistance
  the elephant model                    needs Graveyard of Empires

Neither DLC's files are included. They are referenced, never copied - shipping
DLC assets would hand paid content to people who have not bought it.

Without those DLCs the unit simply draws no vehicle or animal and error.log
notes a missing entity. Nothing crashes.

TO MAKE IT FULLY DLC-FREE
  armoured cars   replace GER_armored_car_0_entity with
                  GER_mechanized_vehicle_0_entity (Sd.Kfz. 251, base game)
                  in gfx/entities/BIU_unit_skins.asset
  elephant        set sprite = camelry on BIU_elephant_mountaineer
                  in common/units/BIU_extra_battalions.txt


================================================================================
  COMPATIBILITY
================================================================================
This mod adds files, it does not replace them. Every filename is unique, so no
vanilla file is shadowed.

  A mod file REPLACES a vanilla file of the same name - it does not merge.
  If you add files here, do not reuse a vanilla filename.

It changes two vanilla things on purpose:
  common/units/armored_car_battalion.txt   armoured car rebalance (below)
  common/defines/47_defines.lua            special forces cap

ACHIEVEMENTS ARE DISABLED
  Changing a defines file breaks the checksum, and Paradox gates achievements on
  the checksum. Ironman still works and saves are unaffected - you just will not
  earn achievements with this enabled. If you want them back, delete
  common/defines/47_defines.lua; the mod then runs on vanilla's cap
  (0.05 per battalion / 24 minimum) and you will hit it quickly.

Should work with most content mods. Will conflict with anything that also
replaces the armoured car battalion or the defines file.

LANGUAGES
  Complete: English, German, French, Spanish
  Partial:  Portuguese, Polish, Russian, Japanese, Korean, Chinese
            (13 of 32 units, no descriptions - the rest fall back to English)


================================================================================
  ARMOURED CAR REBALANCE
================================================================================
Vanilla armoured cars cost as much as a medium tank battalion and die to a stiff
breeze. This mod does not touch equipment cost - it cuts how many the battalion
needs and gives the early cars enough armour penetration to matter.

  battalion equipment need     60 -> 40      (330 -> 220 IC)
  suppression                  2.5 -> 3.0
  armored_car_equipment AP     8 -> 24
  armored_car_equipment brk    16 -> 20
  gw_armored_car_equipment AP  6 -> 16

Per-unit build costs are unchanged from vanilla.


================================================================================
  CREDITS
================================================================================
This mod is built on other people's work. Full links are in the Steam Workshop
description; in short:

  Better Infantry Units          several line battalions, incl. Light Infantry.
                                 The BIU_ prefix on every file here is theirs.
  More Support Companies & HQ    several support battalions, the HQ concept.
  Armored Car Rebalance          used in full - equipment need, armour
                                 penetration, breakthrough, suppression.
  GERMANIA                       unit skins - Afrikakorps, SS grenadier,
                                 Gebirgsjaeger, Fallschirmjaeger, gun crew.
  The Road to 56                 counter icon art - Desert Infantry, Shock
                                 Troops and Mechanized Shock Troops icons, plus
                                 the palm and special-forces marks reused on the
                                 desert vehicle icons.

Art and stats from those mods were adapted into this mod's own files, so none of
them needs to be enabled alongside it.

If you recognise your work here and want it credited differently or removed,
please say so and it will be handled.


================================================================================
  FILE MAP
================================================================================
  common/units/                 the 32 battalions + armoured car rebalance
  common/technologies/          hidden unlock gates
  common/on_actions/            grants those gates weekly
  common/defines/               special forces cap
  gfx/entities/                 BIU_unit_skins .asset + .gfx (66 entities)
  gfx/models/units/             meshes and textures
  gfx/interface/counters/       large + on-map counter icons
  interface/                    sprite definitions
  localisation/                 10 languages
