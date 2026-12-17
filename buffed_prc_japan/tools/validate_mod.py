#!/usr/bin/env python3
"""Static checks and territorial regression cases; no game launch required."""
from pathlib import Path
import argparse
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
GAME = Path('/home/firecomputer/.local/share/Steam/steamapps/common/Hearts of Iron IV')


def parse(text):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|#[^\n]*|>=|<=|!=|[{}=<>]|[^\s{}=<>!#]+', text)
    tokens = [t for t in tokens if not t.startswith('#')]
    pos = 0

    def body(nested=False):
        nonlocal pos
        result = []
        while pos < len(tokens):
            key = tokens[pos]
            pos += 1
            if key == '}':
                assert nested, 'Unexpected closing brace'
                return result
            assert key != '{', 'Unexpected opening brace'
            if pos < len(tokens) and tokens[pos] in ('=', '>', '<', '>=', '<=', '!='):
                op = tokens[pos]
                pos += 1
                value = tokens[pos]
                pos += 1
                if value == '{':
                    value = body(True)
                result.append((key, op, value))
            else:
                result.append(key)
        assert not nested, 'Unclosed block'
        return result
    return body()


def entries(nodes, name):
    return [n[2] for n in nodes if isinstance(n, tuple) and n[0] == name]


def walk(nodes):
    for n in nodes:
        if isinstance(n, tuple):
            yield n
            if isinstance(n[2], list):
                yield from walk(n[2])


def canonical(nodes, halve=False, parent=''):
    result = []
    has_cost = False
    for n in nodes:
        if not isinstance(n, tuple):
            result.append(n)
            continue
        key, op, value = n
        if key == 'cost' and parent in ('focus', 'reduce_focus_completion_cost'):
            value = float(value) / (2 if halve else 1)
            has_cost = True
        elif isinstance(value, list):
            value = canonical(value, halve, key)
        result.append((key, op, value))
    if parent == 'focus' and not has_cost:
        result.append(('cost', '=', 5.0 if halve else 10.0))
    # A newly explicit cost can be anywhere in a focus block.
    if parent == 'focus':
        result.sort(key=lambda n: repr(n))
    return result


class ModChecks(unittest.TestCase):
    def test_all_scripts_balanced(self):
        for folder in ('common', 'events'):
            for path in (ROOT / folder).rglob('*.txt'):
                with self.subTest(path=path):
                    parse(path.read_text(encoding='utf-8-sig'))

    def test_focus_tree_only_changes_time(self):
        relative = 'common/national_focus/china_communist_sea.txt'
        text = (GAME / relative).read_text(encoding='utf-8-sig')
        # Expedition spirits point at the mod copies in bpc_expedition_ideas.txt.
        for side in ('western', 'eastern'):
            text = text.replace(f'idea = PRC_{side}_expedition_idea', f'idea = bpc_PRC_{side}_expedition_idea')
        original = parse(text)
        modified_text = (ROOT / relative).read_text(encoding='utf-8-sig')
        bonus = '\n\t\t\tadd_manpower = 500000 # bpc'
        modified = parse(modified_text)
        self.assertEqual(canonical(original, True), canonical(parse(modified_text.replace(bonus, ''))))
        # Early military focuses each grant 500k manpower as the first completion reward.
        granted = {entries(v, 'id')[0] for k, _, v in walk(modified) if k == 'focus' and isinstance(v, list)
                   and entries(entries(v, 'completion_reward')[0], 'add_manpower') == ['500000']}
        self.assertEqual(granted, {'PRC_long_march_to_recovery', 'PRC_three_rules_of_discipline',
                                   'PRC_master_the_terrain', 'PRC_reinforce_base_area', 'PRC_red_army_reborn'})
        self.assertEqual(modified_text.count(bonus), 5)
        self.assertEqual(sum(k == 'focus' and isinstance(v, list) for k, _, v in walk(modified)), 203)

    def test_united_front_refusal_disabled(self):
        relative = 'events/SEA_Communist_China.txt'
        original = (GAME / relative).read_text(encoding='utf-8-sig')
        modified = (ROOT / relative).read_text(encoding='utf-8-sig')
        refused = [e for k, _, e in parse(modified) if k == 'country_event' and entries(e, 'id') == ['SEA_PRC_faction_events.10']]
        option = next(o for o in entries(refused[0], 'option') if entries(o, 'name') == ['SEA_PRC_faction_events.10.b'])
        self.assertEqual(entries(option, 'ai_chance'), [[('base', '=', '0')]])
        # Everything else stays vanilla.
        def strip(nodes):
            for k, _, e in nodes:
                if k == 'country_event' and entries(e, 'id') == ['SEA_PRC_faction_events.10']:
                    for o in entries(e, 'option'):
                        if entries(o, 'name') == ['SEA_PRC_faction_events.10.b']:
                            o[:] = [n for n in o if not (isinstance(n, tuple) and n[0] == 'ai_chance')]
            return nodes
        self.assertEqual(strip(parse(original)), strip(parse(modified)))

    def test_startup_buildings(self):
        effects = parse((ROOT / 'common/scripted_effects/bpc_effects.txt').read_text())
        block = entries(effects, 'bpc_startup_buildings')[0]
        built = {}
        for state, _, body in block:
            for b in entries(body, 'add_building_construction'):
                built[(state, entries(b, 'type')[0])] = int(entries(b, 'level')[0])
                self.assertEqual(entries(b, 'instant_build'), ['yes'])
        self.assertEqual(built, {('1046', 'industrial_complex'): 1, ('1046', 'arms_factory'): 1,
                                 ('622', 'industrial_complex'): 1, ('622', 'arms_factory'): 1})
        startup = parse((ROOT / 'common/on_actions/bpc_on_actions.txt').read_text())
        self.assertIn(('bpc_startup_buildings', '=', 'yes'), list(walk(startup)))

    def test_japan_startup_buildings(self):
        effects = parse((ROOT / 'common/scripted_effects/bpc_effects.txt').read_text())
        block = entries(effects, 'bpc_japan_startup_buildings')[0]
        totals = {'industrial_complex': 0, 'arms_factory': 0}
        for state, _, body in block:
            added = 0
            for b in entries(body, 'add_building_construction'):
                level = int(entries(b, 'level')[0])
                totals[entries(b, 'type')[0]] += level
                added += level
                self.assertEqual(entries(b, 'instant_build'), ['yes'])
            self.assertEqual(entries(body, 'add_extra_state_shared_building_slots'), [str(added)])
        self.assertEqual(totals, {'industrial_complex': 12, 'arms_factory': 13})
        startup = parse((ROOT / 'common/on_actions/bpc_on_actions.txt').read_text())
        self.assertIn(('bpc_japan_startup_buildings', '=', 'yes'), list(walk(startup)))

    def test_modifiers_are_documented(self):
        docs = (GAME / 'documentation/modifiers_documentation.md').read_text()
        source = parse((ROOT / 'common/ideas/bpc_spirits.txt').read_text())
        modifiers = [v for k, _, v in walk(source) if k == 'modifier']
        self.assertEqual(len(modifiers), 21)
        for modifier in modifiers:
            for key, _, _ in modifier:
                self.assertIn('## ' + key + '\n', docs)

    def test_ai_strategy_types_are_documented(self):
        docs = (GAME / 'common/ai_strategy/_documentation.md').read_text()
        source = parse((ROOT / 'common/ai_strategy/bpc_strategy.txt').read_text())
        for k, _, v in walk(source):
            if k == 'ai_strategy':
                self.assertIn('`' + entries(v, 'type')[0] + '`', docs)

    def test_localisation_and_refs(self):
        loc = (ROOT / 'localisation/korean/bpc_l_korean.yml').read_bytes()
        self.assertTrue(loc.startswith(b'\xef\xbb\xbf'))
        keys = re.findall(r'^ ([\w.]+):0 ', loc.decode('utf-8-sig'), re.M)
        self.assertEqual(len(keys), len(set(keys)))
        for k, _, v in walk(parse((ROOT / 'events/bpc_events.txt').read_text())):
            if k in ('title', 'desc', 'name'):
                self.assertIn(entries(v, 'text')[0] if isinstance(v, list) else v, keys)
        ideas = entries(parse((ROOT / 'common/ideas/bpc_spirits.txt').read_text()), 'ideas')[0]
        for key, _, _ in entries(ideas, 'country')[0]:
            self.assertIn(key, keys)
            self.assertIn(key + '_desc', keys)

    def test_soviet_event_and_restoration_guards(self):
        events = parse((ROOT / 'events/bpc_events.txt').read_text())
        event = next(v for v in entries(events, 'country_event') if entries(v, 'id') == ['bpc.2'])
        trigger = entries(event, 'trigger')[0]
        self.assertEqual(entries(trigger, 'is_ai'), ['yes'])
        self.assertEqual(entries(trigger, 'bpc_unified'), ['yes'])
        self.assertEqual(entries(trigger, 'bpc_soviet_valid'), ['yes'])
        effects = parse((ROOT / 'common/scripted_effects/bpc_effects.txt').read_text())
        pulse = entries(effects, 'bpc_monthly')[0]
        restoration = [v for k, _, v in walk(pulse)
                       if k == 'if' and ('bpc_restore_subordination', '=', 'yes') in list(walk(v))]
        self.assertTrue(restoration)
        outer = entries(restoration[0], 'limit')[0]
        self.assertEqual(entries(outer, 'is_ai'), ['yes'])
        self.assertEqual(entries(outer, 'bpc_soviet_valid'), ['yes'])

    def test_expedition_focus_order(self):
        relative = 'common/ai_strategy_plans/PRC_TSR_historical_strategy_plan.txt'
        original = parse((GAME / relative).read_text(encoding='utf-8-sig'))
        modified = parse((ROOT / relative).read_text())
        old = entries(original[0][2], 'ai_national_focuses')[0]
        expected = list(old)
        expected.insert(expected.index('PRC_the_westward_expedition') + 1, 'PRC_the_eastward_expedition')
        actual = entries(modified[0][2], 'ai_national_focuses')[0]
        self.assertEqual(actual, expected)
        for key in ('allowed', 'enable', 'abort', 'focus_factors'):
            self.assertEqual(entries(original[0][2], key), entries(modified[0][2], key))

    def test_expedition_decisions_keep_vanilla_combat(self):
        relative = 'common/decisions/PRC.txt'
        original = parse((GAME / relative).read_text(encoding='utf-8-sig'))
        modified = parse((ROOT / relative).read_text())
        west = 'PRC_the_westward_expedition_decision'
        east = 'PRC_the_eastward_expedition_decision'
        old_category = entries(original, 'PRC_border_wars_cat')[0]
        # Exactly the requested AI weights and AI-only border exemption may differ.
        for name in (west, east):
            ai = entries(entries(old_category, name)[0], 'ai_will_do')[0]
            ai[ai.index(('base', '=', '10'))] = ('base', '=', '100')
        decision = entries(old_category, east)[0]
        ai = entries(decision, 'ai_will_do')[0]
        historical = next(m for m in entries(ai, 'modifier') if entries(m, 'is_historical_focus_on') == ['yes'])
        historical[historical.index(('factor', '=', '0'))] = ('factor', '=', '5')
        available = entries(decision, 'available')[0]
        border = next(n for n in available if n[0] == 'divisions_in_border_state')
        available[available.index(border)] = ('OR', '=', [('is_ai', '=', 'yes'), border])
        self.assertEqual(original, modified)

    def test_expedition_bonuses_do_not_buff_against_japan(self):
        ideas = entries(parse((ROOT / 'common/ideas/bpc_spirits.txt').read_text()), 'ideas')[0]
        spirit = entries(entries(ideas, 'country')[0], 'bpc_enemy_logistics')[0]
        targeted = entries(spirit, 'targeted_modifier')
        self.assertEqual({entries(v, 'tag')[0] for v in targeted}, {'NXM', 'SHX'})
        docs = (GAME / 'documentation/modifiers_documentation.md').read_text()
        for modifiers in targeted:
            for key, _, value in modifiers:
                if key != 'tag':
                    self.assertIn('## ' + key + '\n', docs)
                    self.assertEqual(float(value), 0.75)

    def test_expedition_ideas_are_separate_copies(self):
        self.assertFalse((ROOT / 'common/ideas/comchina.txt').exists())
        vanilla = entries(entries(parse((GAME / 'common/ideas/comchina.txt').read_text(encoding='utf-8-sig')), 'ideas')[0], 'country')[0]
        mod = entries(entries(parse((ROOT / 'common/ideas/bpc_expedition_ideas.txt').read_text()), 'ideas')[0], 'country')[0]
        self.assertEqual([k for k, _, _ in mod], ['bpc_PRC_western_expedition_idea', 'bpc_PRC_eastern_expedition_idea'])
        loc = (ROOT / 'localisation/korean/bpc_l_korean.yml').read_text(encoding='utf-8-sig')
        for key, _, idea in mod:
            self.assertIn(' ' + key + ':0 ', loc)
            base = entries(vanilla, key[len('bpc_'):])[0]
            for field in ('picture', 'allowed'):
                self.assertEqual(entries(base, field), entries(idea, field))
            targeted = entries(idea, 'targeted_modifier')[0]
            self.assertEqual(entries(targeted, 'tag'), entries(entries(base, 'targeted_modifier')[0], 'tag'))
            self.assertEqual(entries(targeted, 'attack_bonus_against'), ['5.0'])
            self.assertEqual(entries(targeted, 'breakthrough_bonus_against'), ['3.0'])

    def test_no_custom_prewar_deployment_overrides(self):
        source = parse((ROOT / 'common/ai_strategy/bpc_strategy.txt').read_text())
        names = {key for key, _, value in source}
        removed = {'bpc_expand_SHX', 'bpc_expand_NXM', 'bpc_assemble_west_expedition',
                   'bpc_assemble_east_expedition', 'bpc_expedition_counter_passivity'}
        self.assertTrue(removed.isdisjoint(names))
        strategies = [v for k, _, v in walk(source) if k == 'ai_strategy']
        self.assertFalse(any(entries(v, 'type') in (['put_unit_buffers'], ['garrison']) for v in strategies))
        self.assertIn('bpc_PRC_front', names)
        self.assertIn('bpc_unify_NXM', names)

    def test_territorial_regressions(self):
        source = parse((ROOT / 'common/scripted_triggers/bpc_triggers.txt').read_text())
        definitions = {key: value for key, _, value in source}
        mainland = {int(v) for k, _, v in walk(definitions['bpc_mainland_state']) if k == 'state'}
        self.assertEqual(len(mainland), 68)
        self.assertTrue({1032, 749, 608, 328}.issubset(mainland))
        self.assertTrue({524, 591, 322, 324}.isdisjoint(mainland))
        unified = definitions['bpc_unified']
        self.assertEqual(unified, [
            ('has_completed_focus', '=', 'PRC_the_peoples_republic'),
            ('NOT', '=', [('any_country', '=', [('bpc_chinese_country', '=', 'yes'), ('NOT', '=', [('tag', '=', 'PRC')])])]),
        ])
        focus = (ROOT / 'common/national_focus/china_communist_sea.txt').read_text(encoding='utf-8-sig')
        self.assertIn('id = PRC_the_peoples_republic', focus)
        # The removed territorial blockers must not linger.
        self.assertNotIn('bpc_other_soviet_subject_holds_china', definitions)
        self.assertNotIn('bpc_korea_ceded_state', definitions)

    def test_transfer_demands(self):
        triggers = {k: v for k, _, v in parse((ROOT / 'common/scripted_triggers/bpc_triggers.txt').read_text())}
        issue = triggers['bpc_can_issue_demand']
        self.assertIn(('date', '>', '1940.12.31'), issue)
        self.assertIn(('NOT', '=', [('has_war_with', '=', 'JAP')]), issue)
        target = triggers['bpc_demand_target_valid']
        self.assertIn(('is_subject_of', '=', 'JAP'), entries(target, 'OR')[1])
        self.assertIn(('is_subject_of', '=', 'CHI'), entries(target, 'OR')[1])
        self.assertIn(('is_subject_of', '=', 'SOV'), entries(target, 'OR')[1])
        # Non-Chinese holders of PRC cores (KOR, MON, ...) are never asked.
        self.assertIn(('bpc_chinese_country', '=', 'yes'), target)
        self.assertIn(('OR', '=', [('NOT', '=', [('has_war_with', '=', 'PRC')]), ('bpc_refuses_demand', '=', 'yes')]), target)
        self.assertEqual(triggers['bpc_refuses_demand'], [('OR', '=', [('tag', '=', 'CHI'), ('is_subject_of', '=', 'CHI')])])
        events = parse((ROOT / 'events/bpc_events.txt').read_text())
        demand = next(v for v in entries(events, 'country_event') if entries(v, 'id') == ['bpc.1'])
        options = entries(demand, 'option')
        self.assertEqual([entries(o, 'trigger')[0] for o in options],
                         [[('NOT', '=', [('bpc_refuses_demand', '=', 'yes')])], [('bpc_refuses_demand', '=', 'yes')]])
        # A refusal frees the queue; the refuser keeps its target flag.
        self.assertIn(('PRC', '=', [('clr_country_flag', '=', 'bpc_active_demand'),
                                    ('if', '=', [('limit', '=', [('is_in_faction_with', '=', 'ROOT')]), ('leave_faction', '=', 'yes')]),
                                    ('if', '=', [('limit', '=', [('NOT', '=', [('has_war_with', '=', 'ROOT')])]),
                                                 ('create_wargoal', '=', [('type', '=', 'annex_everything'), ('target', '=', 'ROOT'), ('expire', '=', '0')])])]),
                      list(walk(options[1])))
        self.assertFalse(any(k == 'ai_chance' for k, _, _ in walk(demand)))
        self.assertIn(('annex_country', '=', [('target', '=', 'ROOT'), ('transfer_troops', '=', 'yes')]), list(walk(options[0])))
        self.assertIn(('type', '=', 'annex_everything'), list(walk(options[1])))
        # CHI is queued last so its refusal war does not hold back the warlords.
        effects = {k: v for k, _, v in parse((ROOT / 'common/scripted_effects/bpc_effects.txt').read_text())}
        queue = [k for k, _, v in walk(effects['bpc_monthly']) if isinstance(v, list)
                 and ('set_country_flag', '=', 'bpc_current_target') in v]
        self.assertEqual(queue[-1], 'CHI')
        self.assertEqual(len(queue), 18)
        self.assertEqual(queue[-4:-1], ['KHM', 'GSM', 'KUM'])
        chinese = {v for k, _, v in walk(triggers['bpc_chinese_country']) if k == 'original_tag'}
        self.assertEqual(chinese - {'PRC'}, set(queue))

    def test_taiwan_and_korea(self):
        effects = {k: v for k, _, v in parse((ROOT / 'common/scripted_effects/bpc_effects.txt').read_text())}
        self.assertEqual(effects['bpc_monthly'][0], ('bpc_korea_renounce_cores', '=', 'yes'))
        renounce = list(walk(effects['bpc_korea_renounce_cores']))
        self.assertIn(('remove_core_of', '=', 'PRC'), renounce)
        self.assertIn(('is_owned_by', '=', 'KOR'), renounce)
        demand = list(walk(effects['bpc_japan_taiwan_demand']))
        self.assertIn(('has_country_flag', '=', 'bpc_fought_japan'), demand)
        self.assertIn(('country_event', '=', [('id', '=', 'bpc.5')]), demand)
        events = parse((ROOT / 'events/bpc_events.txt').read_text())
        taiwan = next(v for v in entries(events, 'country_event') if entries(v, 'id') == ['bpc.5'])
        self.assertEqual(len(entries(taiwan, 'option')), 1)
        self.assertIn(('JAP', '=', [('transfer_state', '=', '524')]), list(walk(taiwan)))
        hooks = parse((ROOT / 'common/on_actions/bpc_on_actions.txt').read_text())
        self.assertIn(('bpc_japan_taiwan_demand', '=', 'yes'), list(walk(entries(entries(hooks, 'on_actions')[0], 'on_monthly_JAP')[0])))

if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--game', type=Path, default=GAME)
    options, remaining = args.parse_known_args()
    GAME = options.game
    unittest.main(argv=[__file__] + remaining)
