#!/usr/bin/env python3
"""In-game smoke test: builds a temporary test mod, runs HoI4 headless-ish (no input), reads game.log.

The test mod is a copy of this mod with the 1941 demand date moved to 1936 plus the
harness in tools/ingame_test/. dlc_load.json is swapped for the run and always restored.
"""
from pathlib import Path
import argparse, json, re, shutil, signal, subprocess, sys, time

ROOT = Path(__file__).resolve().parents[1]
USER = ROOT.parents[1]
GAME = Path('/home/firecomputer/.local/share/Steam/steamapps/common/Hearts of Iron IV')
TEST_NAME = 'bpc_ingame_test'
TEST_DIR = USER / 'mod' / TEST_NAME
DLC_LOAD = USER / 'dlc_load.json'
LOG = USER / 'logs' / 'game.log'
ERR = USER / 'logs' / 'error.log'


def build(harness):
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR)
    shutil.copytree(ROOT, TEST_DIR, ignore=shutil.ignore_patterns('tools', '*.pyc', '__pycache__'))
    trig = TEST_DIR / 'common/scripted_triggers/bpc_triggers.txt'
    text = trig.read_text()
    assert text.count('date > 1940.12.31') == 1
    trig.write_text(text.replace('date > 1940.12.31', 'date > 1935.12.31'))
    for src in (ROOT / 'tools/ingame_test' / harness).rglob('*'):
        if src.is_file():
            dst = TEST_DIR / src.relative_to(ROOT / 'tools/ingame_test' / harness)
            dst.parent.mkdir(parents=True, exist_ok=True)
            data = src.read_bytes()
            if dst.suffix == '.yml' and not data.startswith(b'\xef\xbb\xbf'):
                data = b'\xef\xbb\xbf' + data
            dst.write_bytes(data)
    desc = (ROOT / 'descriptor.mod').read_text().replace('name="Buffed PRC and Japan"', f'name="{TEST_NAME}"')
    (TEST_DIR / 'descriptor.mod').write_text(desc)
    (USER / 'mod' / f'{TEST_NAME}.mod').write_text(desc + f'\npath="{TEST_DIR}"\n')


def run(timeout, tag, extra):
    original = DLC_LOAD.read_text()
    data = json.loads(original)
    data['enabled_mods'] = [f'mod/{TEST_NAME}.mod']
    proc = None
    try:
        DLC_LOAD.write_text(json.dumps(data, indent=2))
        start = time.time()
        args = [str(GAME / 'run_hoi4'), '-debug', '-nosound', f'-start_tag={tag}', *extra]
        print('launch:', ' '.join(args), flush=True)
        proc = subprocess.Popen(args, cwd=GAME, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
        last_date, last_print = None, 0
        while time.time() - start < timeout:
            time.sleep(5)
            if proc.poll() is not None:
                print('game exited, code', proc.returncode)
                break
            if not LOG.exists() or LOG.stat().st_mtime < start:
                continue
            text = LOG.read_text(errors='replace')
            dates = re.findall(r'\]\[(\d{4}\.\d\d\.\d\d)', text)
            if dates and dates[-1] != last_date and time.time() - last_print > 30:
                last_date, last_print = dates[-1], time.time()
                print(f'{int(time.time() - start)}s game date {last_date}', flush=True)
            if 'BPCTEST DONE' in text:
                print('harness finished')
                break
        else:
            print('TIMEOUT')
    finally:
        if proc and proc.poll() is None:
            import os
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(20)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
        DLC_LOAD.write_text(original)
        print('dlc_load.json restored')


def report():
    text = LOG.read_text(errors='replace') if LOG.exists() else ''
    lines = [l for l in text.splitlines() if 'BPCTEST' in l]
    for l in lines:
        print(l)
    passed = sum(' PASS ' in l for l in lines)
    failed = sum(' FAIL ' in l for l in lines)
    print(f'\nPASS {passed}  FAIL {failed}')
    if ERR.exists():
        errs = [l for l in ERR.read_text(errors='replace').splitlines()
                if re.search(r'bpc|BPC', l)]
        print(f'error.log lines mentioning bpc: {len(errs)}')
        for l in errs[:40]:
            print('  ', l)
    return failed == 0 and 'BPCTEST DONE' in text


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--harness', default='full')
    ap.add_argument('--timeout', type=int, default=3600)
    ap.add_argument('--tag', default='SOV')
    ap.add_argument('--keep', action='store_true', help='keep the temporary test mod')
    ap.add_argument('extra', nargs='*')
    a = ap.parse_args()
    build(a.harness)
    try:
        run(a.timeout, a.tag, a.extra)
        ok = report()
    finally:
        if not a.keep:
            shutil.rmtree(TEST_DIR, ignore_errors=True)
            (USER / 'mod' / f'{TEST_NAME}.mod').unlink(missing_ok=True)
    sys.exit(0 if ok else 1)
