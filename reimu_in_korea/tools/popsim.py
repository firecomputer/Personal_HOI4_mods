"""정치 우선 경로의 한반도 인구 추정. 실행: python3 tools/popsim.py

월 증가 = 인구 × 0.015 / 12 × (1 + monthly_population), 매월 1일 적용.
shortcut: 전쟁 손실·선택적 지역 개발은 제외, 실제 플레이 인구를 보정할 때 확장.
"""
import datetime as dt
from pathlib import Path
import re

MOD = Path(__file__).resolve().parents[1]
START = dt.date(1936, 1, 1)
END = dt.date(1940, 12, 31)
BASE = 0.015 / 12
KOR_ROUTE = [
    'reimu_arrives', 'constituent_assembly', 'donation_box', 'land_reform',
    'purge_collaborators', 'hakurei_barrier', 'youkai_extermination',
    'national_defense_force', 'prepare_northern_expedition', 'spell_card_rules',
    'march_north', 'proclaim_unified_government',
]
KPR_ROUTE = [
    'peoples_committee', 'pyongyang_arsenal', 'northern_heavy_industry',
    'chollima', 'end_the_purges', 'peoples_army', 'soviet_advisors',
    'liberation_war', 'southern_partisans', 'total_war', 'juche',
]


def read(path):
    return re.sub(r'#[^\n]*', '', path.read_text(encoding='utf-8-sig'))


def blocks(text, name):
    for match in re.finditer(r'\b' + re.escape(name) + r'\s*=\s*\{', text):
        start = end = match.end()
        depth = 1
        while depth and end < len(text):
            depth += {'{': 1, '}': -1}.get(text[end], 0)
            end += 1
        if depth:
            raise ValueError(f'Unclosed block: {name}')
        yield text[start:end - 1]


def starting_populations():
    populations = {'KOR': 0, 'KPR': 0}
    for path in (MOD / 'history/states').glob('*.txt'):
        text = read(path)
        owner = re.search(r'\bowner\s*=\s*(KOR|KPR)\b', text)
        if owner:
            populations[owner[1]] += int(re.search(r'\bmanpower\s*=\s*(\d+)', text)[1])
    return populations


def load_country(tag, route, focus_path):
    ideas = read(MOD / f'common/ideas/{tag}_ideas.txt')
    focuses = {re.search(r'\bid\s*=\s*(\w+)', body)[1]: body
               for body in blocks(read(MOD / focus_path), 'focus')}
    growth, policies, done = [], {}, {}
    day = 0

    def add_growth(idea, acquired, duration=None):
        body = next(blocks(ideas, idea))
        value = re.search(r'\bmonthly_population\s*=\s*([\d.]+)', body)
        if value:
            entry = (acquired, None if duration is None else acquired + duration, float(value[1]))
            growth.append(entry)
            if '_population_boom_' in idea:
                if idea in policies:
                    raise ValueError(f'Duplicate population reward: {idea}')
                policies[idea] = entry

    if tag == 'KPR':
        add_growth('KPR_human_wave', 0)
    for suffix in route:
        fid = f'{tag}_{suffix}'
        body = focuses[fid]
        for prerequisite in blocks(body, 'prerequisite'):
            alternatives = re.findall(r'\bfocus\s*=\s*(\w+)', prerequisite)
            if not any(focus in done for focus in alternatives):
                raise ValueError(f'Unmet prerequisite: {fid}')
        day += int(float(re.search(r'\bcost\s*=\s*([\d.]+)', body)[1]) * 7)
        done[fid] = day
        reward = next(blocks(body, 'completion_reward'))
        for idea in re.findall(r'\badd_ideas\s*=\s*(\w+)', reward):
            add_growth(idea, day)
        for timed in blocks(reward, 'add_timed_idea'):
            idea = re.search(r'\bidea\s*=\s*(\w+)', timed)[1]
            duration = int(re.search(r'\bdays\s*=\s*(\d+)', timed)[1])
            add_growth(idea, day, duration)
    return growth, policies, done


def load_scenario():
    kor, kp, completed = load_country('KOR', KOR_ROUTE, 'tools/focus_gen/parts/political.txt')
    kpr, np, _ = load_country('KPR', KPR_ROUTE, 'common/national_focus/KPR_focus.txt')
    return starting_populations(), {'KOR': kor, 'KPR': kpr}, {**kp, **np}, completed['KOR_proclaim_unified_government']


def active_modifier(schedule, day):
    return sum(value for acquired, expires, value in schedule
               if acquired <= day and (expires is None or day < expires))


def sim(populations, schedules, unify_day=None, end=END):
    populations = populations.copy()
    date = START
    while True:
        date = dt.date(date.year + (date.month == 12), date.month % 12 + 1, 1)
        if date > end:
            return populations
        day = (date - START).days
        for region in populations:
            controller = 'KOR' if unify_day is not None and day >= unify_day else region
            populations[region] *= 1 + BASE * (1 + active_modifier(schedules[controller], day))


if __name__ == '__main__':
    populations, schedules, policies, unify_day = load_scenario()
    permanent = sum(expires is None for _, expires, _ in policies.values())
    print(f'Population policies: {len(policies) - permanent} timed (1,024 days), {permanent} permanent')
    print(f'Start: KOR {populations["KOR"]:,}, KPR {populations["KPR"]:,}')
    print(f'Assumed unification: {START + dt.timedelta(days=unify_day)}')
    for label, day in [('Unified', unify_day), ('Divided', None)]:
        result = sim(populations, schedules, day)
        print(f'{END} {label}: {sum(result.values()):,.0f}')
    print('Estimate only: excludes war losses, foreign conquests and optional regional development.')
