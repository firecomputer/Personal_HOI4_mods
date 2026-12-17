#!/usr/bin/env python3
"""Verify that vanilla files overridden by this mod still match current vanilla.

The mod ships full copies of some vanilla files with targeted edits:
  - common/units/*.txt: terrain/amphibious penalties removed from mobile support units
  - common/units/artillery_brigade.txt: "Better Mechanics : Artillery Reborn" (workshop 3652307927)
    changes merged in (ARTILLERY_REBORN below); that mod must stay disabled
  - common/doctrines/subdoctrines/land/*.txt: motorized_rocket_brigade doctrine bonuses doubled

This script rebuilds each overridden file from the current vanilla file by applying
the same edits, then compares the result against the mod copy. Any difference means
vanilla changed (game update) or the mod copy was edited by hand.

It also checks:
  - vanilla land subdoctrine files NOT overridden that now affect motorized_rocket_brigade
  - gdo_land_subdoctrines.txt (mod-owned) has a motorized_rocket_brigade block wherever
    a matching category block exists, with values >= the category sum

Usage:
  python3 tools/verify_vanilla_overrides.py            # check only (exit 1 on problems)
  python3 tools/verify_vanilla_overrides.py --fix      # rewrite mod copies from current vanilla
  python3 tools/verify_vanilla_overrides.py --game "/path/to/Hearts of Iron IV"
"""
import argparse
import difflib
import json
import os
import re
import sys

MOD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_GAME = os.path.expanduser('~/.local/share/Steam/steamapps/common/Hearts of Iron IV')

# Units whose negative terrain/amphibious modifiers are removed, per vanilla file.
TERRAIN_UNITS = {
    'common/units/anti_tank_brigade.txt': ['mot_anti_tank_brigade'],
    'common/units/artillery_brigade.txt': ['mot_artillery_brigade', 'mot_rocket_artillery_brigade',
                                           'motorized_rocket_brigade'],
    'common/units/anti-air_brigade.txt': ['mot_anti_air_brigade'],
}
TERRAINS = {'forest', 'hills', 'mountain', 'jungle', 'marsh', 'plains', 'urban', 'desert',
            'river', 'amphibious', 'fort'}

# Ported from "Better Mechanics : Artillery Reborn" (workshop 3652307927), applied before terrain edits.
_LINE_ART = {'soft_attack': '0.25', 'hard_attack': '1.50', 'defense': '0.25', 'breakthrough': '0.25', 'ap_attack': '1.00'}
_MOT_ROCKET = {'soft_attack': '0.25', 'hard_attack': '1.50', 'breakthrough': '0.25', 'ap_attack': '1.50'}
_SIZE = {'combat_width': '2', 'max_strength': '0.6'}
ARTILLERY_REBORN = {
    'common/units/artillery_brigade.txt': {
        'artillery_brigade': {'set': _SIZE, 'stats': _LINE_ART, 'comment': 'Line artillery bonuses'},
        'mot_artillery_brigade': {'set': _SIZE, 'stats': _LINE_ART, 'comment': 'Motorized line artillery bonuses'},
        'rocket_artillery_brigade': {'set': _SIZE, 'comment': 'Rocket artillery bonuses',
                                     'stats': {'soft_attack': '0.50', 'hard_attack': '1.50',
                                               'breakthrough': '0.50', 'ap_attack': '1.50'}},
        'mot_rocket_artillery_brigade': {'set': _SIZE, 'stats': _MOT_ROCKET, 'comment': 'Motorized rocket artillery bonuses',
                                         'remove_categories': ['category_mobile_and_mobile_combat_sup']},
        'motorized_rocket_brigade': {'set': _SIZE, 'stats': _MOT_ROCKET, 'comment': 'Motorized rocket artillery bonuses',
                                     'remove_categories': ['category_mobile_and_mobile_combat_sup']},
    },
}

# Doctrine bonuses to this unit are doubled.
ROCKET = 'motorized_rocket_brigade'
EXCLUDED_CATEGORIES = {'category_army'}  # army-wide bonuses are not doubled
SUBDOCTRINE_DIR = 'common/doctrines/subdoctrines/land'
VANILLA_SUBDOCTRINES = ['combat_support_subdoctrines.txt', 'operations_subdoctrines.txt']
MOD_SUBDOCTRINES = ['gdo_land_subdoctrines.txt']
SKIP_BLOCKS = {'available', 'ai_will_do', 'allowed', 'visible'}


def read(path):
    with open(path, 'rb') as f:
        raw = f.read()
    bom = raw.startswith(b'\xef\xbb\xbf')
    return raw.decode('utf-8-sig'), bom


def write(path, text, bom):
    with open(path, 'wb') as f:
        f.write((b'\xef\xbb\xbf' if bom else b'') + text.encode('utf-8'))


def block_end(lines, start):
    depth = 0
    for i in range(start, len(lines)):
        code = lines[i].split('#')[0]
        depth += code.count('{') - code.count('}')
        if depth == 0:
            return i
    raise ValueError('unbalanced block at line %d' % (start + 1))


def find_block(lines, key):
    for i, l in enumerate(lines):
        if re.match(r'\s*%s\s*=\s*\{' % re.escape(key), l):
            return i, block_end(lines, i)
    return None


# ---------- unit terrain edit ----------

def strip_terrain(text, units):
    lines = text.split('\n')
    for unit in units:
        found = find_block(lines, unit)
        if not found:
            raise ValueError('unit %s not found' % unit)
        s, e = found
        blk, res, j = lines[s:e + 1], [], 0
        while j < len(blk):
            m = re.match(r'\s*(\w+)\s*=\s*\{\s*$', blk[j])
            if m and m.group(1) in TERRAINS:
                k = j + 1
                while not re.match(r'\s*\}\s*$', blk[k]):
                    k += 1
                keep = [x for x in blk[j + 1:k] if not re.search(r'=\s*-\d', x)]
                if keep:
                    res += [blk[j]] + keep + [blk[k]]
                elif res and res[-1].strip() == '':
                    res.pop()
                j = k + 1
            else:
                res.append(blk[j])
                j += 1
        lines[s:e + 1] = res
    return '\n'.join(lines)


def apply_artillery_reborn(text, edits):
    lines = text.split('\n')
    for unit, spec in edits.items():
        found = find_block(lines, unit)
        if not found:
            raise ValueError('unit %s not found' % unit)
        s, e = found
        blk = lines[s:e + 1]
        # top-level lines of the unit block (depth 1)
        depth, top = 0, []
        for i, l in enumerate(blk):
            code = l.split('#')[0]
            if depth == 1:
                top.append(i)
            depth += code.count('{') - code.count('}')
        ind = re.match(r'\s*', blk[top[0]]).group(0) if top else '\t\t'

        def find_key(key):
            for i in top:
                if re.match(r'\s*%s\s*=\s*[^{\s]' % key, blk[i]):
                    return i
            return None

        for key, val in spec.get('set', {}).items():
            i = find_key(key)
            if i is None:
                raise ValueError('%s: %s not found' % (unit, key))
            blk[i] = '%s%s = %s' % (ind, key, val)

        pending = []
        for key, val in spec.get('stats', {}).items():
            i = find_key(key)
            if i is not None:
                blk[i] = '%s%s = %s' % (ind, key, val)
            else:
                pending.append('%s%s = %s' % (ind, key, val))
        if pending:
            anchor = find_key('supply_consumption')
            if anchor is None:
                raise ValueError('%s: supply_consumption not found' % unit)
            blk[anchor + 1:anchor + 1] = ['', '%s# %s' % (ind, spec.get('comment', 'Artillery Reborn'))] + pending

        for cat in spec.get('remove_categories', []):
            blk = [l for l in blk if not re.match(r'\s*%s\s*$' % cat, l.split('#')[0])]
        lines[s:e + 1] = blk
    return '\n'.join(lines)


def build_unit_file(vanilla_text, rel):
    text = vanilla_text.replace('\r\n', '\n') if rel in ARTILLERY_REBORN else vanilla_text
    if rel in ARTILLERY_REBORN:
        text = apply_artillery_reborn(text, ARTILLERY_REBORN[rel])
    return strip_terrain(text, TERRAIN_UNITS[rel])


def rocket_categories(artillery_text):
    lines = artillery_text.split('\n')
    s, e = find_block(lines, ROCKET)
    cs, ce = find_block(lines[s:e + 1], 'categories')
    cats = set(re.findall(r'\bcategory_\w+', '\n'.join(lines[s + cs:s + ce + 1])))
    return cats - EXCLUDED_CATEGORIES


# ---------- doctrine doubling ----------

def parse_tree(lines):
    root = {'k': None, 's': -1, 'e': len(lines), 'c': []}
    st = [root]
    for i, l in enumerate(lines):
        code = l.split('#')[0]
        o, c = code.count('{'), code.count('}')
        m = re.match(r'\s*([\w\-]+)\s*=\s*\{', code)
        if m and o == c:
            st[-1]['c'].append({'k': m.group(1), 's': i, 'e': i, 'c': []})
            continue
        if m and o - c == 1:
            n = {'k': m.group(1), 's': i, 'e': None, 'c': []}
            st[-1]['c'].append(n)
            st.append(n)
            continue
        for _ in range(o):
            n = {'k': None, 's': i, 'e': None, 'c': []}
            st[-1]['c'].append(n)
            st.append(n)
        for _ in range(c):
            st[-1]['e'] = i
            st.pop()
    if len(st) != 1:
        raise ValueError('unbalanced braces')
    return root


def block_values(lines, n):
    d = {}
    for i in range(n['s'] + 1, n['e']):
        m = re.match(r'\s*(\w+)\s*=\s*(-?[\d.]+)', lines[i])
        if m:
            d[m.group(1)] = float(m.group(2))
    return d


def fmt(v):
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    s = ('%.3f' % v).rstrip('0')
    return s if len(s.split('.')[1]) > 2 else '%.2f' % v


def iter_parents(node, path):
    """Yield (path, node) for every block that may hold unit modifiers."""
    yield path, node
    for c in node['c']:
        if c['k'] not in SKIP_BLOCKS and not str(c['k']).startswith('category_') and c['k'] != ROCKET:
            yield from iter_parents(c, path + [str(c['k'])])


def double_rocket(text, cats):
    lines = text.split('\n')
    root = parse_tree(lines)
    edits = []
    for top in root['c']:
        for path, p in iter_parents(top, [str(top['k'])]):
            cat_blocks = [c for c in p['c'] if c['k'] in cats]
            direct = [c for c in p['c'] if c['k'] == ROCKET]
            if not cat_blocks and not direct:
                continue
            add = {}
            for c in cat_blocks + direct:
                for k, v in block_values(lines, c).items():
                    add[k] = add.get(k, 0) + v
            if direct:
                d = direct[0]
                new = block_values(lines, d)
                for k in add:
                    new[k] = new.get(k, 0) + add[k]
                ind = re.match(r'\s*', lines[d['s']]).group(0)
                ii = ind + ('\t' if '\t' in ind else '    ')
                edits.append((d['s'], d['e'] - d['s'] + 1,
                              [lines[d['s']]] + ['%s%s = %s' % (ii, k, fmt(v)) for k, v in new.items()]
                              + [lines[d['e']]]))
            else:
                last = max(cat_blocks, key=lambda c: c['e'])
                ind = re.match(r'\s*', lines[last['s']]).group(0)
                ii = ind + ('\t' if '\t' in ind else '    ')
                edits.append((last['e'] + 1, 0,
                              ['%s%s = {' % (ind, ROCKET)]
                              + ['%s%s = %s' % (ii, k, fmt(v)) for k, v in add.items()]
                              + ['%s}' % ind]))
    for s, n, new in sorted(edits, reverse=True):
        lines[s:s + n] = new
    return '\n'.join(lines)


def rocket_touching_parents(text, cats):
    lines = text.split('\n')
    root = parse_tree(lines)
    out = []
    for top in root['c']:
        for path, p in iter_parents(top, [str(top['k'])]):
            cat_blocks = [c for c in p['c'] if c['k'] in cats]
            direct = [c for c in p['c'] if c['k'] == ROCKET]
            if cat_blocks or direct:
                out.append(('/'.join(path), lines, cat_blocks, direct))
    return out


# ---------- checks ----------

def compare(rel, expected, bom, fix, problems):
    mod_path = os.path.join(MOD, rel)
    if not os.path.exists(mod_path):
        problems.append('%s: missing in mod' % rel)
        if fix:
            os.makedirs(os.path.dirname(mod_path), exist_ok=True)
            write(mod_path, expected, bom)
            print('  FIXED  %s (created)' % rel)
        return
    actual, _ = read(mod_path)
    if actual == expected:
        print('  OK     %s' % rel)
        return
    problems.append('%s: differs from current vanilla + mod edits' % rel)
    print('  DIFF   %s' % rel)
    diff = difflib.unified_diff(actual.split('\n'), expected.split('\n'),
                                'mod/' + rel, 'expected/' + rel, n=2, lineterm='')
    for i, line in enumerate(diff):
        if i >= 80:
            print('         ... (diff truncated)')
            break
        print('         ' + line)
    if fix:
        write(mod_path, expected, bom)
        print('  FIXED  %s' % rel)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--game', default=DEFAULT_GAME, help='Hearts of Iron IV install directory')
    ap.add_argument('--fix', action='store_true', help='rewrite mod copies from current vanilla')
    args = ap.parse_args()

    if not os.path.isdir(os.path.join(args.game, 'common')):
        sys.exit('vanilla game not found: %s (use --game)' % args.game)

    problems = []
    vanilla = lambda rel: os.path.join(args.game, rel)

    print('[units] terrain/amphibious penalties removed')
    for rel, units in TERRAIN_UNITS.items():
        try:
            text, bom = read(vanilla(rel))
            compare(rel, build_unit_file(text, rel), bom, args.fix, problems)
        except (OSError, ValueError) as e:
            problems.append('%s: %s' % (rel, e))
            print('  ERROR  %s: %s' % (rel, e))

    # categories as the game sees them (mod copy, i.e. after Artillery Reborn edits)
    art_text, _ = read(vanilla('common/units/artillery_brigade.txt'))
    cats = rocket_categories(build_unit_file(art_text, 'common/units/artillery_brigade.txt'))
    print('[doctrines] %s bonuses doubled (categories: %s)' % (ROCKET, ', '.join(sorted(cats))))
    for name in VANILLA_SUBDOCTRINES:
        rel = '%s/%s' % (SUBDOCTRINE_DIR, name)
        try:
            text, bom = read(vanilla(rel))
            compare(rel, double_rocket(text, cats), bom, args.fix, problems)
        except (OSError, ValueError) as e:
            problems.append('%s: %s' % (rel, e))
            print('  ERROR  %s: %s' % (rel, e))

    print('[doctrines] vanilla subdoctrine files not overridden')
    vdir = vanilla(SUBDOCTRINE_DIR)
    for name in sorted(os.listdir(vdir)):
        if not name.endswith('.txt') or name in VANILLA_SUBDOCTRINES:
            continue
        text, _ = read(os.path.join(vdir, name))
        hits = rocket_touching_parents(text, cats)
        if hits:
            for path, _, _, _ in hits:
                problems.append('%s/%s: %s affects %s but file is not overridden' % (SUBDOCTRINE_DIR, name, path, ROCKET))
            print('  NEW    %s: %s' % (name, ', '.join(h[0] for h in hits)))
            print('         add it to VANILLA_SUBDOCTRINES and rerun with --fix')
        else:
            print('  OK     %s' % name)

    print('[doctrines] mod-owned subdoctrine files')
    for name in MOD_SUBDOCTRINES:
        rel = '%s/%s' % (SUBDOCTRINE_DIR, name)
        text, _ = read(os.path.join(MOD, rel))
        bad = []
        for path, lines, cat_blocks, direct in rocket_touching_parents(text, cats):
            if not cat_blocks:
                continue
            need = {}
            for c in cat_blocks:
                for k, v in block_values(lines, c).items():
                    need[k] = need.get(k, 0) + v
            have = block_values(lines, direct[0]) if direct else {}
            for k, v in need.items():
                if abs(have.get(k, 0)) + 1e-9 < abs(v):
                    bad.append('%s: %s %s < category sum %s' % (path, k, fmt(have.get(k, 0)), fmt(v)))
        for b in bad:
            problems.append('%s: %s' % (rel, b))
            print('  BAD    %s' % b)
        if not bad:
            print('  OK     %s' % name)

    print('[playset] Artillery Reborn must be disabled (its content is merged here)')
    dlc_load = os.path.join(os.path.dirname(MOD), os.pardir, 'dlc_load.json')
    try:
        with open(dlc_load, encoding='utf-8') as f:
            enabled = json.load(f).get('enabled_mods', [])
        if 'mod/ugc_3652307927.mod' in enabled:
            problems.append('Artillery Reborn is enabled and overrides common/units/artillery_brigade.txt')
            print('  BAD    Artillery Reborn enabled; disable it in the launcher')
        else:
            print('  OK     not enabled')
    except (OSError, ValueError):
        print('  SKIP   dlc_load.json not readable')

    print()
    if problems:
        print('%d problem(s) found.%s' % (len(problems), ' Fixable ones were rewritten.' if args.fix else ' Run with --fix to regenerate overridden files.'))
        return 1
    print('All overrides match current vanilla.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
