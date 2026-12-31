"""Focused static/regression checks; run: python3 buffed_ai/test_balance.py."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GAME = Path('/home/firecomputer/.local/share/Steam/steamapps/common/Hearts of Iron IV')

def parse(text):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}]|[=<>]+|[^\s{}=<>#"]+', text)
    tokens = [t for t in tokens if not t.startswith('#')]
    position = 0
    def block(nested=False):
        nonlocal position
        result = []
        while position < len(tokens):
            key = tokens[position]
            position += 1
            if key == '}':
                assert nested, 'Unexpected closing brace'
                return result
            if position < len(tokens) and tokens[position] in ('=', '>', '<', '>=', '<=', '!=', '?='):
                op = tokens[position]
                position += 1
                value = tokens[position]
                position += 1
                if value == '{':
                    value = block(True)
                result.append((key, op, value))
            else:
                result.append(key)
        assert not nested, 'Unclosed block'
        return result
    return block()

def read(path):
    return parse((ROOT / path).read_text(encoding='utf-8-sig'))

def get(block, key):
    values = [x[2] for x in block if isinstance(x, tuple) and x[0] == key]
    assert len(values) == 1, (key, len(values))
    return values[0]

def check_limit(block, state):
    for key, op, value in block:
        assert op == '=' or key == 'surrender_progress'
        if key == 'NOT':
            passed = not check_limit(value, state)
        elif key == 'is_ai':
            passed = state['ai'] == (value == 'yes')
        elif key == 'tag':
            passed = state['tag'] == value
        elif key == 'any_allied_country':
            passed = any(check_limit(value, ally) for ally in state['allies'])
        elif key == 'any_enemy_country':
            passed = any(check_limit(value, enemy) for enemy in state.get('enemies', ()))
        elif key in ('is_major', 'has_civil_war'):
            passed = state.get(key, False) == (value == 'yes')
        elif key == 'surrender_progress':
            assert op == '>'
            passed = state.get(key, 0) > float(value)
        elif key == 'has_idea':
            passed = value in state['ideas']
        elif key == 'has_country_flag':
            passed = value in state['flags']
        else:
            raise AssertionError(key)
        if not passed:
            return False
    return True

def apply(block, state):
    taken = False
    for key, op, value in block:
        if key in ('if', 'else_if'):
            if key == 'if':
                taken = False
            if not taken and check_limit(get(value, 'limit'), state):
                apply([x for x in value if x[0] != 'limit'], state)
                taken = True
        elif key == 'add_ideas':
            state['ideas'].update(value if isinstance(value, list) else [value])
        elif key == 'remove_ideas':
            state['ideas'].difference_update(value if isinstance(value, list) else [value])
        elif key == 'add_research_slot':
            state['slots'] += int(value)
        elif key == 'clr_country_flag':
            state['flags'].discard(value)
        else:
            raise AssertionError(key)

def state(ai=False, ideas=(), flags=(), allies=(), tag='GER'):
    return dict(ai=ai, ideas=set(ideas), flags=set(flags), slots=4, tag=tag,
                allies=[dict(ai=ally, ideas=set(), flags=set(), allies=(), tag='GER') for ally in allies])

ai_ideas = get(get(read('buffed_ai/common/ideas/buffed_ai_ideas.txt'), 'ideas'), 'country')
ai_effects = read('buffed_ai/common/scripted_effects/buffed_ai_effects.txt')
ai_effect = get(ai_effects, 'BAI_sync_country')
assert get(get(get(ai_effects, 'BAI_sync_all_countries'), 'every_country'), 'BAI_sync_country') == 'yes'
for ai in (True, False):
    for human_ally in (True, False):
        for tag in ('GER', 'ETH'):
            surrender = {'BAI_surrender_limit'} | ({'BAI_ethiopia_surrender_limit'} if tag == 'ETH' else set())
            s = state(ai, allies=[False] if human_ally else [True], tag=tag)
            expected = ({'BAI_war_of_exhaustion'} if ai and not human_ally else
                        {'BAI_allied_ai_attrition'} if ai else {'BAI_player_army_buff'}) | surrender
            for _ in range(3):
                apply(ai_effect, s)
                assert s['ideas'] == expected
            s['allies'] = [state(ai=False)] if not human_ally else [state(ai=True)]
            apply(ai_effect, s)
            expected = ({'BAI_war_of_exhaustion'} if ai and human_ally else
                        {'BAI_allied_ai_attrition'} if ai else {'BAI_player_army_buff'}) | surrender
            assert s['ideas'] == expected
# Losing the ETH tag drops the offset but keeps the shared +10%.
s = state(tag='ETH'); apply(ai_effect, s); s['tag'] = 'GER'; apply(ai_effect, s)
assert s['ideas'] == {'BAI_player_army_buff', 'BAI_surrender_limit'}
# AI majors at war with a player gain the recovery spirit, then homeland defence above 20% surrender progress.
WAR, HOME = 'BAI_war_against_player', 'BAI_homeland_defence'
for change, expected in [({}, {WAR}), ({'surrender_progress': 0.2}, {WAR}), ({'surrender_progress': 0.21}, {WAR, HOME}),
                         ({'is_major': False}, set()), ({'has_civil_war': True}, set()), ({'ai': False}, set()),
                         ({'enemies': [state(ai=True)]}, set()), ({'enemies': []}, set())]:
    s = state(ai=True, ideas=[WAR, HOME])
    s.update({'is_major': True, 'enemies': [state(ai=False)], 'surrender_progress': 0.0 if not change else 0.5}, **change)
    for _ in range(2):
        apply(ai_effect, s)
        assert s['ideas'] & {WAR, HOME} == expected, change
# The last stand of national_sacrifice_for_total_war replaces the shared surrender bonus and hands it back.
s = state(ai=True, flags=['nsftw_last_stand_active'], ideas=['BAI_surrender_limit'])
apply(ai_effect, s); assert 'BAI_surrender_limit' not in s['ideas']
s['flags'].clear(); apply(ai_effect, s); assert 'BAI_surrender_limit' in s['ideas']
nsftw_text = (ROOT / 'national_sacrifice_for_total_war/common/scripted_effects/nsftw_scripted_effects.txt').read_text(encoding='utf-8-sig')
parse(nsftw_text)
assert re.search(r'set_variable = \{ nsftw_last_stand_surrender = next_stage \}\s+multiply_variable = \{ nsftw_last_stand_surrender = 0\.01 \}\s+add_to_variable = \{ nsftw_last_stand_surrender = 0\.10 \}', nsftw_text)
assert nsftw_text.count('set_country_flag = nsftw_last_stand_active') == 1
assert nsftw_text.count('clr_country_flag = nsftw_last_stand_active') == 1
actions = get(read('buffed_ai/common/on_actions/buffed_ai_on_actions.txt'), 'on_actions')
assert get(get(get(get(actions, 'on_startup'), 'effect'), 'every_country'), 'BAI_sync_country') == 'yes'
assert get(get(get(actions, 'on_daily'), 'effect'), 'BAI_sync_country') == 'yes'
for action in ('on_join_faction', 'on_leave_faction', 'on_puppet', 'on_release_as_puppet', 'on_subject_free'):
    assert get(get(get(actions, action), 'effect'), 'BAI_sync_all_countries') == 'yes'

known = set(re.findall(r'^## (\w+)$', (GAME / 'documentation/modifiers_documentation.md').read_text(), re.M))
def check_ideas(group, base, filename):
    for name, _, definition in group:
        for key, _, value in get(definition, 'modifier'):
            assert key in known, key
            float(value)
        for lang in ('korean', 'english'):
            data = (ROOT / f'{base}/localisation/{lang}/{filename}_l_{lang}.yml').read_bytes()
            assert data.startswith(b'\xef\xbb\xbf')
            assert f' {name}:0 ' in data.decode('utf-8-sig')

check_ideas(ai_ideas, 'buffed_ai', 'buffed_ai')
mods = dict((key, float(value)) for key, _, value in get(get(ai_ideas, 'BAI_war_of_exhaustion'), 'modifier'))
assert mods['army_attack_factor'] == 0.07 and mods['army_defence_factor'] == 0.05
assert mods['supply_consumption_factor'] == -0.15 and mods['attrition'] == -0.05
assert mods['research_speed_factor'] == -0.15 and mods['production_speed_buildings_factor'] == 0.3
assert mods['army_org_factor'] == 1.5 and mods['army_org_regain'] == 0.3
assert mods['experience_loss_factor'] > 0
assert mods['production_lack_of_resource_penalty_factor'] > 0 and mods['army_strength_factor'] == 0.55
allied_mods = dict((key, float(value)) for key, _, value in get(get(ai_ideas, 'BAI_allied_ai_attrition'), 'modifier'))
assert allied_mods == {'attrition': 0.5}
player_mods = dict((key, float(value)) for key, _, value in get(get(ai_ideas, 'BAI_player_army_buff'), 'modifier'))
assert player_mods == {
    'army_attack_factor': -0.1, 'army_defence_factor': -0.5,
    'army_org_factor': 0.5, 'army_strength_factor': 0.5, 'attrition': -0.8,
    'land_reinforce_rate': 0.1, 'initiative_factor': 0.15, 'combat_width_factor': -0.35,
    'max_command_power': 50, 'command_power_gain_mult': 0.5, 'factory_energy_consumption': -0.3,
}
war_mods, home_mods = (dict((k, float(v)) for k, _, v in get(get(ai_ideas, idea), 'modifier')) for idea in (WAR, HOME))
assert war_mods == {
    'training_time_army_factor': -0.25, 'mobilization_speed': 0.5, 'experience_loss_factor': -0.5,
    'production_lack_of_resource_penalty_factor': -0.5, 'production_factory_efficiency_gain_factor': 0.15,
    'industry_repair_factor': 0.25, 'enemy_army_bonus_air_superiority_factor': -0.15, 'land_reinforce_rate': 0.02,
}
assert home_mods == {'army_core_defence_factor': 0.1, 'supply_combat_penalties_on_core_factor': -0.15, 'training_time_army_factor': -0.15}
# +10% gives ordinary countries 88% (BASE_SURRENDER_LIMIT 0.8); France's -50% leaves it at 48%.
# Ethiopia stacks -25% on top: 0.8 x (1 - 0.15 + 0.10 - 0.25) = 56% with its vanilla -15% idea.
for idea, value in (('BAI_surrender_limit', 0.1), ('BAI_ethiopia_surrender_limit', -0.25)):
    assert dict((k, float(v)) for k, _, v in get(get(ai_ideas, idea), 'modifier')) == {'surrender_limit': value}
assert 'surrender_limit' not in mods and 'surrender_limit' not in player_mods
laws = read('buffed_ai/common/occupation_laws/buffed_ai_occupation_laws.txt')
law = get(laws, 'BAI_exploitation_occupation')
assert get(get(law, 'visible'), 'has_government') == 'fascism'
law_mods = dict((key, float(value)) for key, _, value in get(law, 'state_modifier'))
assert law_mods == {'resistance_target': -0.4, 'local_factories': 0.5, 'local_resources': 0.5}
assert all(key in known for key in law_mods)
assert float(get(get(law, 'ai_will_do'), 'base')) > 1000, 'Must outrank vanilla brutal oppression (1000)'
for lang in ('korean', 'english'):
    assert ' BAI_exploitation_occupation:0 ' in (ROOT / f'buffed_ai/localisation/{lang}/buffed_ai_l_{lang}.yml').read_text(encoding='utf-8-sig')
# Performance defines: our file must load last and match faster_fps_and_buffed_armor.
def defines(path):
    text = path.read_text(encoding='utf-8-sig', errors='replace')
    return {m[1]: float(m[2]) for m in re.finditer(r'^NDefines\.(NAI\.\w+)\s*=\s*(-?[\d.]+)', text, re.M)}

ours_path = ROOT / 'buffed_ai/common/defines/zzzzzzzzz_buffed_ai_defines.lua'
ours = defines(ours_path)
fast = defines(ROOT / 'faster_fps_and_buffed_armor/common/defines/zz_ffba_defines.lua')
assert ours and all(fast[key] == value for key, value in ours.items())
for path in ours_path.parent.glob('*.lua'):
    for key in set(defines(path)) & set(fast):
        assert key in ours, f'{path.name} overrides {key}'
        # AI files win by name order, so ours must sort last among files touching these keys.
        assert path.name <= ours_path.name, path.name

# buffed_ai is standalone: both AI mods are bundled and nothing is required at runtime.
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'buffed_ai/tools'))
import build_ai_bundle as bundle
for descriptor in ('buffed_ai/descriptor.mod', 'buffed_ai.mod'):
    assert 'dependencies' not in (ROOT / descriptor).read_text()
files = bundle.build()
assert len(bundle.gated) == 31, bundle.gated
strategies = []
for relative, content in files.items():
    assert (ROOT / 'buffed_ai' / relative).read_bytes() == content, f'Rerun build_ai_bundle.py: {relative}'
    if relative.endswith('.txt'):
        block = parse(content.decode('utf-8-sig', errors='replace'))
        if relative.startswith('common/ai_strategy/'):
            strategies += [x[0] for x in block if isinstance(x, tuple)]
assert len(strategies) == len(set(strategies)), [x for x in set(strategies) if strategies.count(x) > 1]
rule_keys = [set(re.findall(r'^ (\w+):', (ROOT / 'buffed_ai/localisation' / name).read_text(encoding='utf-8-sig'), re.M))
             for name in ('fai_game_rules_l_english.yml', 'korean/fai_game_rules_l_korean.yml')]
assert rule_keys[0] == rule_keys[1], rule_keys[0] ^ rule_keys[1]

print('PASS: buffed_ai sync, buffs, surrender limit, occupation law, performance defines, standalone AI bundle')

# Soviet progression (five_year_plan_with_war)
sov = 'five_year_plan_with_war/'
ideas = get(get(read(sov + 'common/ideas/zz_sov_national_buffs.txt'), 'ideas'), 'country')
focus_tree = get(read(sov + 'common/national_focus/soviet.txt'), 'focus_tree')
focuses = {get(x[2], 'id'): x[2] for x in focus_tree if isinstance(x, tuple) and x[0] == 'focus'}
for mid_focus, late_focus, early, mid, late in [
    ('SOV_third_five_year_plan','SOV_fourth_five_year_plan','SOV_five_year_plan_momentum','SOV_five_year_plan_recovery','SOV_five_year_plan_superpower'),
    ('SOV_military_reorganization','SOV_lessons_of_war','SOV_mass_mobilization_readiness','SOV_mass_mobilization_recovery','SOV_mass_mobilization_veterans')]:
    middle = get(focuses[mid_focus], 'completion_reward')[:1]
    final = get(focuses[late_focus], 'completion_reward')[:2]
    s = state(ideas=[early])
    apply(middle, s)
    assert s['ideas'] == {mid}
    apply(final, s)
    assert s['ideas'] == {late}
    apply(middle, s)
    assert s['ideas'] == {late}, 'Reorganization must not downgrade war veterans'
    s = state(ideas=[early])
    apply(final, s)
    assert s['ideas'] == {late}, 'Lessons of War can precede Military Reorganization'
assert ('date', '>', '1941.12.31') in get(focuses['SOV_fourth_five_year_plan'], 'available')
stalin_waits = re.findall(r'flag = SOV_(?:first_moscow_trial|second_moscow_trial|trial_of_the_generals|third_moscow_trial)_flag\s+days > (\d+)', (ROOT / (sov + 'common/national_focus/soviet.txt')).read_text())
assert stalin_waits == ['87'] * 8, stalin_waits
trotsky = re.search(r'trotskyite_plot_nsb = \{.*?modifier = \{(.*?)\n\s*\}', (ROOT / (sov + 'common/ideas/SOV.txt')).read_text(), re.S)
assert trotsky and re.findall(r'(stability_factor|political_power_factor) = (-?[.\d]+)', trotsky.group(1)) == [('stability_factor', '-0.2'), ('political_power_factor', '-0.15')]
assert re.search(r'^set_research_slots = 5$', (ROOT / (sov + 'history/countries/SOV - Soviet union.txt')).read_text(), re.M)
assert (ROOT / (sov + 'common/national_focus/soviet.txt')).read_bytes().count(b'\r\n') > 1000
check_ideas(ideas, 'five_year_plan_with_war', 'zz_sov_national_buffs')
print('PASS: Soviet progression')

# Original files kept since 20260905
for relative in json.loads((ROOT / 'balance_backup_20260905/original_mod_files.json').read_text()):
    assert (ROOT / relative).is_file(), f'Original file deleted: {relative}'
print('PASS: file preservation')
