from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def balanced_braces(text: str) -> bool:
    depth = 0
    quoted = False
    escaped = False
    for line in text.splitlines():
        for char in line.split("#", 1)[0]:
            if quoted:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quoted = False
            elif char == '"':
                quoted = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                assert depth >= 0
    return depth == 0 and not quoted


def main() -> None:
    paths = [
        ROOT / "common/ideas/france_strengthening.txt",
        ROOT / "common/national_focus/france.txt",
        ROOT / "common/on_actions/france_strengthening_on_actions.txt",
        ROOT / "events/france_strengthening_events.txt",
    ]
    for path in paths:
        assert balanced_braces(path.read_text(encoding="utf-8-sig")), path

    actions = paths[2].read_text()
    stages = [
        "FRA_f5hf_state_in_suspension",
        "FRA_f5hf_awakening_republic",
        "FRA_f5hf_republic_restarted",
        "FRA_f5hf_lost_years_reclaimed",
        "FRA_f5hf_sun_of_europe",
        "FRA_f5hf_france_as_a_concept",
    ]
    assert all(stage in actions for stage in stages)
    assert all(date in actions for date in ("1938.12.31", "1939.12.31", "1940.12.31", "1942.12.31", "1944.12.31"))
    assert "has_completed_focus = FRA_army_reform" in actions
    assert "has_completed_focus = FRA_military_factories" in actions
    assert "has_completed_focus = FRA_global_integration" in actions

    focuses = paths[1].read_text()
    assert focuses.count("date > 1939.12.31") == 3

    events = paths[3].read_text()
    for language in ("english", "korean"):
        loc = (ROOT / f"localisation/{language}/france_strengthening_l_{language}.yml").read_text(encoding="utf-8-sig")
        for number in range(1, 6):
            assert f"id = f5hf_timeline.{number}" in events
            assert f"f5hf_timeline.{number}.t:" in loc
            assert f"f5hf_timeline.{number}.d:" in loc
            assert f"f5hf_timeline.{number}.a:" in loc

    print("timeline checks passed")


if __name__ == "__main__":
    main()
