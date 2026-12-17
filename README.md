# HOI4 playsets

`playset` branch: launcher playset snapshot (`../launcher-v2.sqlite`) as JSON.

Worktree: `Hearts of Iron IV/playsets` (main mod repo: `Hearts of Iron IV/mod`).

```bash
cd "~/.local/share/Paradox Interactive/Hearts of Iron IV/playsets"
python3 export_playsets.py           # export + commit if changed
python3 export_playsets.py --no-commit
```

- `playsets/<name>.json`: one file per playset, mods sorted by load position.
- Workshop mods carry `steamId`; local mods carry `gameRegistryId` (`mod/<x>.mod`).
- Playsets deleted in launcher get their JSON removed on next export.
