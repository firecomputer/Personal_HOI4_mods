#!/usr/bin/env python3
"""
Touhou in Korea - Portrait Generator
=====================================
Cleaned_Images에서 캐릭터 이미지를 가져와 HOI4 모드용 포트레이트를 생성합니다.

생성되는 이미지 종류:
  1. 지도자/장교 대형 초상화 (156x210) - gfx/leaders/TIK/
  2. 장교단(어드바이저) 소형 초상화 (65x67) - gfx/interface/ideas/

또한 다음 파일을 자동 생성합니다:
  - interface/TIK_portraits.gfx (스프라이트 정의)
  - common/characters/TIK_characters.txt (업데이트된 캐릭터 파일)
"""

import os
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageFilter, ImageEnhance

# ============================================================
# Configuration
# ============================================================

MOD_ROOT = Path(__file__).parent
CLEANED_IMAGES_DIR = Path.home() / "문서" / "TouhouImages" / "V9" / "Cleaned_Images"

# Output directories
LEADERS_DIR = MOD_ROOT / "gfx" / "leaders" / "TIK"
IDEAS_DIR = MOD_ROOT / "gfx" / "interface" / "ideas"
INTERFACE_DIR = MOD_ROOT / "interface"

# Portrait sizes
LARGE_SIZE = (156, 210)   # Leader / Commander portrait
SMALL_SIZE = (65, 67)     # Advisor / Officer corps portrait

# Source image dimensions (assumed)
SRC_WIDTH = 832
SRC_HEIGHT = 1216

# Crop parameters (fraction of source image)
# Large portrait: upper body
LARGE_CROP_TOP_FRAC = 0.00       # Start from top
LARGE_CROP_BOTTOM_FRAC = 0.72    # Take top 72% of height
LARGE_CROP_WIDTH_FRAC = 0.82     # Take center 82% of width

# Small portrait: face close-up
SMALL_CROP_TOP_FRAC = 0.00       # Start from top
SMALL_CROP_BOTTOM_FRAC = 0.40    # Take top 40% of height
SMALL_CROP_WIDTH_FRAC = 0.56     # Take center 56% of width

# Character name mapping: mod_id -> image_filename (without .png)
CHARACTER_MAP = {
    "TIK_remilia_scarlet":       "Remilia Scarlet",
    "TIK_flandre_scarlet":       "Flandre Scarlet",
    "TIK_hong_meiling":          "Hong Meiling",
    "TIK_koakuma":               "Koakuma",
    "TIK_patchouli_knowledge":   "Patchouli Knowledge",
    "TIK_sakuya_izayoi":         "Sakuya Izayoi",
    "TIK_letty_whiterock":       "Letty Whiterock",
    "TIK_hinanawi_tenshi":       "Tenshi Hinanawi",
    "TIK_matara_okina":          "Okina Matara",
    "TIK_reisen_udongein_inaba": "Reisen Udongein Inaba",
}


# ============================================================
# Image Processing Functions
# ============================================================

def crop_center(img: Image.Image, crop_top_frac: float, crop_bottom_frac: float,
                crop_width_frac: float) -> Image.Image:
    """Crop the image to a centered region based on fractional parameters."""
    w, h = img.size

    crop_h_top = int(h * crop_top_frac)
    crop_h_bottom = int(h * crop_bottom_frac)
    crop_w = int(w * crop_width_frac)

    left = (w - crop_w) // 2
    right = left + crop_w
    top = crop_h_top
    bottom = crop_h_bottom

    return img.crop((left, top, right, bottom))


def create_large_portrait(src_img: Image.Image) -> Image.Image:
    """Create a large portrait (156x210) for leader/commander."""
    cropped = crop_center(src_img, LARGE_CROP_TOP_FRAC, LARGE_CROP_BOTTOM_FRAC,
                          LARGE_CROP_WIDTH_FRAC)

    # Fit to target aspect ratio
    target_ratio = LARGE_SIZE[0] / LARGE_SIZE[1]  # 0.743
    crop_ratio = cropped.size[0] / cropped.size[1]

    if crop_ratio > target_ratio:
        # Too wide, crop width
        new_w = int(cropped.size[1] * target_ratio)
        offset = (cropped.size[0] - new_w) // 2
        cropped = cropped.crop((offset, 0, offset + new_w, cropped.size[1]))
    elif crop_ratio < target_ratio:
        # Too tall, crop height
        new_h = int(cropped.size[0] / target_ratio)
        cropped = cropped.crop((0, 0, cropped.size[0], new_h))

    # High quality resize
    resized = cropped.resize(LARGE_SIZE, Image.LANCZOS)

    # Slight sharpening for small output
    resized = resized.filter(ImageFilter.SHARPEN)

    return resized


def create_small_portrait(src_img: Image.Image) -> Image.Image:
    """Create a small portrait (65x67) for advisor/officer corps."""
    cropped = crop_center(src_img, SMALL_CROP_TOP_FRAC, SMALL_CROP_BOTTOM_FRAC,
                          SMALL_CROP_WIDTH_FRAC)

    # Fit to target aspect ratio
    target_ratio = SMALL_SIZE[0] / SMALL_SIZE[1]  # 0.97
    crop_ratio = cropped.size[0] / cropped.size[1]

    if crop_ratio > target_ratio:
        new_w = int(cropped.size[1] * target_ratio)
        offset = (cropped.size[0] - new_w) // 2
        cropped = cropped.crop((offset, 0, offset + new_w, cropped.size[1]))
    elif crop_ratio < target_ratio:
        new_h = int(cropped.size[0] / target_ratio)
        cropped = cropped.crop((0, 0, cropped.size[0], new_h))

    resized = cropped.resize(SMALL_SIZE, Image.LANCZOS)
    resized = resized.filter(ImageFilter.SHARPEN)

    return resized


def save_as_dds(img: Image.Image, output_path: Path):
    """Save a Pillow image as DDS using ImageMagick convert."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Save as temporary PNG first
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
        img.save(tmp_path, "PNG")

    try:
        # Convert to DDS using ImageMagick
        subprocess.run(
            ["convert", tmp_path, "-define", "dds:compression=none", str(output_path)],
            check=True,
            capture_output=True,
        )
    finally:
        os.unlink(tmp_path)


# ============================================================
# GFX Sprite Definition Generator
# ============================================================

def generate_gfx_file(character_ids: list[str]) -> str:
    """Generate the .gfx sprite definition file content."""
    lines = ["spriteTypes = {", ""]

    for char_id in character_ids:
        sprite_name = f"GFX_idea_{char_id}"
        texture_path = f"gfx/interface/ideas/idea_{char_id}.dds"
        lines.append(f"\tspriteType = {{")
        lines.append(f'\t\tname = "{sprite_name}"')
        lines.append(f'\t\ttexturefile = "{texture_path}"')
        lines.append(f"\t}}")
        lines.append("")

    lines.append("}")
    return "\n".join(lines)


# ============================================================
# Character File Generator
# ============================================================

def generate_characters_file(character_ids: list[str]) -> str:
    """Generate the updated TIK_characters.txt with custom portrait references."""

    # Character definitions with their roles and stats
    characters = {
        "TIK_remilia_scarlet": {
            "portraits": {
                "civilian_large": True,
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tfield_marshal = {
\t\t\ttraits = { organizer aggressive_assaulter }
\t\t\tskill = 2
\t\t\tattack_skill = 11
\t\t\tdefense_skill = 7
\t\t\tplanning_skill = 7
\t\t\tlogistics_skill = 5
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = army_chief
\t\t\tidea_token = TIK_remilia_scarlet_chief
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { army_chief_offensive_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}""",
        },
        "TIK_flandre_scarlet": {
            "portraits": {
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tfield_marshal = {
\t\t\ttraits = { organizer }
\t\t\tskill = 3
\t\t\tattack_skill = 11
\t\t\tdefense_skill = 3
\t\t\tplanning_skill = 9
\t\t\tlogistics_skill = 9
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = air_chief
\t\t\tidea_token = TIK_flandre_scarlet_air
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { air_chief_reform_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}
\t\tinstance = {
\t\t\tname = TIK_flandre_scarlet
\t\t\tportraits = { civilian = { small = "GFX_idea_TIK_flandre_scarlet" } }
\t\t\tadvisor = {
\t\t\t\tslot = theorist
\t\t\t\tidea_token = TIK_flandre_scarlet_theorist
\t\t\t\tallowed = { original_tag = TIK }
\t\t\t\ttraits = { air_warfare_theorist }
\t\t\t\tai_will_do = { base = 1 }
\t\t\t}
\t\t}""",
        },
        "TIK_hong_meiling": {
            "portraits": {
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tadvisor = {
\t\t\tslot = high_command
\t\t\tidea_token = TIK_hong_meiling_commando
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { army_commando_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}
\t\tinstance = {
\t\t\tname = TIK_hong_meiling
\t\t\tportraits = { army = { small = "GFX_idea_TIK_hong_meiling" } }
\t\t\tadvisor = {
\t\t\t\tslot = high_command
\t\t\t\tidea_token = TIK_hong_meiling_armor
\t\t\t\tallowed = { original_tag = TIK }
\t\t\t\ttraits = { army_armored_3 }
\t\t\t\tai_will_do = { base = 1 }
\t\t\t}
\t\t}
\t\tcorps_commander = {
\t\t\ttraits = { trait_mountaineer commando armor_officer }
\t\t\tskill = 1
\t\t\tattack_skill = 9
\t\t\tdefense_skill = 9
\t\t\tplanning_skill = 3
\t\t\tlogistics_skill = 2
\t\t\tlegacy_id = -1
\t\t}""",
        },
        "TIK_koakuma": {
            "portraits": {
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tadvisor = {
\t\t\tslot = navy_chief
\t\t\tidea_token = TIK_koakuma_navy
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { navy_chief_commerce_raiding_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}
\t\tcorps_commander = {
\t\t\ttraits = { infantry_officer commando }
\t\t\tskill = 1
\t\t\tattack_skill = 7
\t\t\tdefense_skill = 5
\t\t\tplanning_skill = 6
\t\t\tlogistics_skill = 4
\t\t\tlegacy_id = -1
\t\t}
\t\tinstance = {
\t\t\tname = TIK_koakuma
\t\t\tportraits = { army = { small = "GFX_idea_TIK_koakuma" } }
\t\t\tadvisor = {
\t\t\t\tslot = high_command
\t\t\t\tidea_token = TIK_koakuma_infantry
\t\t\t\tallowed = { original_tag = TIK }
\t\t\t\ttraits = { army_infantry_3 }
\t\t\t\tai_will_do = { base = 1 }
\t\t\t}
\t\t}""",
        },
        "TIK_patchouli_knowledge": {
            "portraits": {
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\ttraits = { trickster organizer }
\t\t\tskill = 2
\t\t\tattack_skill = 3
\t\t\tdefense_skill = 5
\t\t\tplanning_skill = 12
\t\t\tlogistics_skill = 10
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = political_advisor
\t\t\tidea_token = TIK_patchouli_knowledge_minister
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { TIK_patchouli_research_minister }
\t\t\tai_will_do = { base = 1 }
\t\t}
\t\tinstance = {
\t\t\tname = TIK_patchouli_knowledge
\t\t\tportraits = { civilian = { small = "GFX_idea_TIK_patchouli_knowledge" } }
\t\t\tadvisor = {
\t\t\t\tslot = high_command
\t\t\t\tidea_token = TIK_patchouli_naval_aviation
\t\t\t\tallowed = { original_tag = TIK }
\t\t\t\ttraits = { navy_chief_naval_aviation_3 }
\t\t\t\tai_will_do = { base = 1 }
\t\t\t}
\t\t}""",
        },
        "TIK_sakuya_izayoi": {
            "portraits": {
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\ttraits = { cavalry_officer }
\t\t\tskill = 2
\t\t\tattack_skill = 12
\t\t\tdefense_skill = 11
\t\t\tplanning_skill = 8
\t\t\tlogistics_skill = 5
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = high_command
\t\t\tidea_token = TIK_sakuya_mobility
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { army_armored_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}""",
        },
        "TIK_letty_whiterock": {
            "portraits": {
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\ttraits = { winter_specialist hill_fighter adaptable }
\t\t\tskill = 1
\t\t\tattack_skill = 10
\t\t\tdefense_skill = 9
\t\t\tplanning_skill = 8
\t\t\tlogistics_skill = 7
\t\t\tlegacy_id = -1
\t\t}""",
        },
        "TIK_hinanawi_tenshi": {
            "portraits": {
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\tskill = 1
\t\t\tattack_skill = 15
\t\t\tdefense_skill = 3
\t\t\tplanning_skill = 3
\t\t\tlogistics_skill = 5
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = political_advisor
\t\t\tidea_token = TIK_hinanawi_tenshi_minister
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { TIK_hinanawi_tenshi_minister }
\t\t\tai_will_do = { base = 1 }
\t\t}""",
        },
        "TIK_matara_okina": {
            "portraits": {
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\tskill = 2
\t\t\tattack_skill = 10
\t\t\tdefense_skill = 10
\t\t\tplanning_skill = 10
\t\t\tlogistics_skill = 10
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = high_command
\t\t\tidea_token = TIK_matara_okina_infantry
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { army_infantry_3 }
\t\t\tai_will_do = { base = 1 }
\t\t}""",
        },
        "TIK_reisen_udongein_inaba": {
            "portraits": {
                "civilian_small": True,
                "army_large": True,
                "army_small": True,
            },
            "body": """\t\tcorps_commander = {
\t\t\tskill = 3
\t\t\tattack_skill = 12
\t\t\tdefense_skill = 12
\t\t\tplanning_skill = 12
\t\t\tlogistics_skill = 12
\t\t\tlegacy_id = -1
\t\t}
\t\tadvisor = {
\t\t\tslot = political_advisor
\t\t\tidea_token = TIK_reisen_udongein_inaba_minister
\t\t\tallowed = { original_tag = TIK }
\t\t\ttraits = { TIK_reisen_udongein_inaba_minister }
\t\t\tai_will_do = { base = 1 }
\t\t}""",
        },
    }

    lines = ["characters = {"]

    for char_id in character_ids:
        char = characters[char_id]
        p = char["portraits"]

        large_path = f"gfx/leaders/TIK/Portrait_{char_id}.dds"
        small_gfx = f"GFX_idea_{char_id}"

        # Build portraits block
        portrait_parts = []

        has_civilian = p.get("civilian_large") or p.get("civilian_small")
        has_army = p.get("army_large") or p.get("army_small")

        if has_civilian:
            civ_parts = []
            if p.get("civilian_large"):
                civ_parts.append(f'large = "{large_path}"')
            civ_parts.append(f'small = "{small_gfx}"')
            portrait_parts.append(f'civilian = {{ {" ".join(civ_parts)} }}')

        if has_army:
            army_parts = []
            if p.get("army_large"):
                army_parts.append(f'large = "{large_path}"')
            army_parts.append(f'small = "{small_gfx}"')
            portrait_parts.append(f'army = {{ {" ".join(army_parts)} }}')

        portraits_str = " ".join(portrait_parts)

        lines.append(f"")
        lines.append(f"\t{char_id} = {{")
        lines.append(f"\t\tname = {char_id}")
        lines.append(f"\t\tportraits = {{ {portraits_str} }}")
        lines.append(char["body"])
        lines.append(f"\t}}")

    lines.append("}")
    lines.append("")
    return "\n".join(lines)


# ============================================================
# Main
# ============================================================

def main():
    print("=" * 60)
    print("Touhou in Korea - Portrait Generator")
    print("=" * 60)
    print()

    # Verify source directory
    if not CLEANED_IMAGES_DIR.exists():
        print(f"ERROR: Source directory not found: {CLEANED_IMAGES_DIR}")
        return

    # Create output directories
    LEADERS_DIR.mkdir(parents=True, exist_ok=True)
    IDEAS_DIR.mkdir(parents=True, exist_ok=True)
    INTERFACE_DIR.mkdir(parents=True, exist_ok=True)

    character_ids = list(CHARACTER_MAP.keys())
    success_count = 0
    error_count = 0

    for char_id, image_name in CHARACTER_MAP.items():
        src_path = CLEANED_IMAGES_DIR / f"{image_name}.png"

        if not src_path.exists():
            print(f"  [SKIP] {char_id}: Image not found - {src_path}")
            error_count += 1
            continue

        print(f"  Processing: {char_id} <- {image_name}.png")

        try:
            src_img = Image.open(src_path).convert("RGBA")

            # Generate large portrait (leader/commander)
            large = create_large_portrait(src_img)
            large_path = LEADERS_DIR / f"Portrait_{char_id}.dds"
            save_as_dds(large, large_path)
            print(f"    -> Large portrait: {large_path.relative_to(MOD_ROOT)}")

            # Generate small portrait (advisor/officer corps)
            small = create_small_portrait(src_img)
            small_path = IDEAS_DIR / f"idea_{char_id}.dds"
            save_as_dds(small, small_path)
            print(f"    -> Small portrait: {small_path.relative_to(MOD_ROOT)}")

            success_count += 1

        except Exception as e:
            print(f"  [ERROR] {char_id}: {e}")
            error_count += 1

    print()
    print(f"Portraits generated: {success_count}/{len(CHARACTER_MAP)}")

    if error_count > 0:
        print(f"Errors: {error_count}")

    # Generate .gfx sprite definition file
    gfx_content = generate_gfx_file(character_ids)
    gfx_path = INTERFACE_DIR / "TIK_portraits.gfx"
    gfx_path.write_text(gfx_content, encoding="utf-8")
    print(f"\nSprite definitions written: {gfx_path.relative_to(MOD_ROOT)}")

    # Generate updated character file
    chars_content = generate_characters_file(character_ids)
    chars_path = MOD_ROOT / "common" / "characters" / "TIK_characters.txt"
    chars_path.write_text(chars_content, encoding="utf-8-sig")
    print(f"Character file updated: {chars_path.relative_to(MOD_ROOT)}")

    print()
    print("=" * 60)
    print("Done! Generated files:")
    print(f"  - gfx/leaders/TIK/ ({success_count} large portraits)")
    print(f"  - gfx/interface/ideas/ ({success_count} small portraits)")
    print(f"  - interface/TIK_portraits.gfx")
    print(f"  - common/characters/TIK_characters.txt")
    print("=" * 60)


if __name__ == "__main__":
    main()
