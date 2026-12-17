#!/usr/bin/env python3
"""Export HOI4 launcher playsets to JSON and commit them to the `playset` branch.

Reads ../launcher-v2.sqlite (read-only), writes one JSON file per playset into
./playsets/, removes files of playsets that no longer exist, then commits if
anything changed.

Usage:
    python3 export_playsets.py            # export + commit
    python3 export_playsets.py --no-commit
"""
import argparse
import json
import re
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB = HERE.parent / "launcher-v2.sqlite"
OUT = HERE / "playsets"


def slug(name: str) -> str:
    s = re.sub(r"[^\w\-]+", "_", name.strip(), flags=re.UNICODE).strip("_")
    return s or "unnamed"


def load_playsets(db: Path):
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    playsets = con.execute(
        "SELECT id, name, isActive FROM playsets WHERE isRemoved = 0 ORDER BY createdOn, id"
    ).fetchall()
    result = []
    for p in playsets:
        rows = con.execute(
            """
            SELECT pm.position, pm.enabled, m.displayName, m.name, m.steamId,
                   m.pdxId, m.gameRegistryId, m.source
            FROM playsets_mods pm JOIN mods m ON m.id = pm.modId
            WHERE pm.playsetId = ?
            ORDER BY pm.position
            """,
            (p["id"],),
        ).fetchall()
        mods = []
        for r in rows:
            mod = {
                "displayName": r["displayName"] or r["name"],
                "enabled": bool(r["enabled"]),
                "position": r["position"],
                "source": r["source"],
            }
            if r["steamId"]:
                mod["steamId"] = r["steamId"]
            if r["pdxId"]:
                mod["pdxId"] = r["pdxId"]
            if r["gameRegistryId"]:
                mod["gameRegistryId"] = r["gameRegistryId"]
            mods.append(mod)
        result.append(
            {
                "game": "hoi4",
                "id": p["id"],
                "name": p["name"],
                "isActive": bool(p["isActive"]),
                "mods": mods,
            }
        )
    con.close()
    return result


def git(*args, check=True):
    return subprocess.run(
        ["git", "-C", str(HERE), *args], check=check, capture_output=True, text=True
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--db", type=Path, default=DB)
    args = ap.parse_args()

    if not args.db.exists():
        sys.exit(f"launcher DB not found: {args.db}")

    playsets = load_playsets(args.db)
    OUT.mkdir(exist_ok=True)

    written = set()
    for p in playsets:
        fname = f"{slug(p['name'])}.json"
        if fname in written:  # duplicate names: disambiguate with id prefix
            fname = f"{slug(p['name'])}_{p['id'][:8]}.json"
        written.add(fname)
        (OUT / fname).write_text(
            json.dumps(p, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"  {fname}: {len(p['mods'])} mods{' (active)' if p['isActive'] else ''}")

    for stale in OUT.glob("*.json"):
        if stale.name not in written:
            stale.unlink()
            print(f"  removed {stale.name}")

    if args.no_commit:
        return

    git("add", "-A", "playsets")
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("No playset changes.")
        return
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    git("commit", "-m", f"Update playsets ({stamp})")
    print(git("log", "-1", "--stat", "--oneline").stdout)


if __name__ == "__main__":
    main()
