from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "gfx" / "interface" / "zsgs_ip"


def draw_steel_plate(image: Image.Image) -> ImageDraw.ImageDraw:
    draw = ImageDraw.Draw(image)
    draw.ellipse((4, 5, 61, 62), fill=(0, 0, 0, 120))
    draw.ellipse((3, 3, 60, 60), fill=(12, 15, 16, 255))
    draw.ellipse(
        (5, 5, 59, 59),
        fill=(112, 119, 118, 255),
        outline=(185, 190, 186, 255),
        width=1,
    )
    draw.ellipse((8, 8, 56, 56), fill=(30, 35, 36, 255), outline=(5, 8, 9, 255), width=2)
    draw.arc((10, 10, 54, 54), 205, 335, fill=(78, 84, 83, 255), width=1)

    for x, y in ((12, 32), (52, 32), (32, 12), (32, 52)):
        draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(177, 182, 178, 255))
        draw.point((x - 1, y - 1), fill=(235, 237, 230, 255))
        draw.point((x + 1, y + 1), fill=(45, 49, 49, 255))
    return draw


def draw_inset(image: Image.Image, fill: tuple[int, int, int, int]) -> ImageDraw.ImageDraw:
    draw = ImageDraw.Draw(image)
    draw.ellipse((13, 13, 51, 51), fill=fill, outline=(157, 170, 169, 255), width=2)
    draw.arc((16, 16, 48, 48), 205, 330, fill=(85, 153, 180, 255), width=1)
    return ImageDraw.Draw(image)


def draw_factory_icon(draw: ImageDraw.ImageDraw) -> None:
    outline = (0, 43, 27, 255)
    light = (245, 247, 238, 255)
    draw.rectangle((19, 31, 46, 46), fill=light, outline=outline, width=2)
    draw.polygon(
        ((19, 32), (25, 26), (25, 32), (32, 26), (32, 32), (39, 26), (39, 32)),
        fill=light,
        outline=outline,
    )
    draw.rectangle((40, 20, 46, 32), fill=light, outline=outline, width=2)
    for x in (23, 30, 37):
        draw.rectangle((x, 37, x + 3, 41), fill=(42, 116, 72, 255))


def draw_warning_badge(draw: ImageDraw.ImageDraw) -> None:
    draw.ellipse((43, 42, 58, 57), fill=(20, 18, 16, 255), outline=(170, 176, 171, 255), width=1)
    draw.ellipse((45, 44, 56, 55), fill=(133, 82, 34, 255), outline=(55, 37, 22, 255), width=1)
    draw.rectangle((50, 46, 51, 51), fill=(238, 224, 190, 255))
    draw.rectangle((50, 53, 51, 54), fill=(238, 224, 190, 255))


def draw_check_icon(draw: ImageDraw.ImageDraw) -> None:
    draw.line((20, 33, 28, 41, 45, 23), fill=(24, 28, 28, 255), width=6, joint="curve")
    draw.line((20, 32, 28, 40, 45, 22), fill=(207, 211, 204, 255), width=3, joint="curve")


def draw_blocked_marker(image: Image.Image) -> None:
    draw = ImageDraw.Draw(image)
    draw.ellipse((7, 8, 57, 58), fill=(0, 0, 0, 100))
    draw.ellipse((7, 6, 56, 55), fill=(13, 15, 15, 255), outline=(104, 109, 106, 255), width=2)
    draw.ellipse((11, 10, 52, 51), fill=(35, 39, 39, 255), outline=(10, 12, 12, 255), width=2)

    factory = (112, 116, 112, 255)
    shadow = (20, 23, 23, 255)
    draw.rectangle((18, 31, 44, 43), fill=factory, outline=shadow, width=2)
    draw.polygon(((18, 31), (24, 26), (24, 31), (30, 26), (30, 31), (36, 26), (36, 31)), fill=factory, outline=shadow)
    draw.rectangle((38, 21, 44, 32), fill=factory, outline=shadow, width=2)

    draw.arc((31, 31, 43, 44), 180, 360, fill=(185, 188, 180, 255), width=2)
    draw.rectangle((30, 37, 44, 48), fill=(62, 66, 64, 255), outline=(11, 13, 13, 255), width=2)
    draw.ellipse((36, 40, 38, 42), fill=(188, 191, 183, 255))
    draw.line((37, 42, 37, 45), fill=(188, 191, 183, 255), width=1)


def shrink_on_canvas(image: Image.Image, size: int = 48) -> Image.Image:
    artwork = image.resize((size, size), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    offset = (64 - size) // 2
    canvas.alpha_composite(artwork, (offset, offset))
    return canvas


def draw_confirmation_icon(draw: ImageDraw.ImageDraw, crossed: bool) -> None:
    paper = (202, 204, 194, 255)
    ink = (34, 39, 39, 255)
    draw.rectangle((20, 17, 44, 47), fill=paper, outline=(8, 11, 11, 255), width=2)
    draw.polygon(((37, 17), (44, 24), (37, 24)), fill=(139, 145, 141, 255), outline=ink)
    draw.line((24, 28, 40, 28), fill=(88, 95, 92, 255), width=2)
    draw.line((24, 34, 32, 41, 41, 30), fill=(38, 102, 71, 255), width=3, joint="curve")
    if crossed:
        draw.line((17, 17, 47, 47), fill=(35, 22, 19, 255), width=6)
        draw.line((17, 17, 47, 47), fill=(168, 74, 56, 255), width=3)


def draw_tracking_reset_icon(draw: ImageDraw.ImageDraw) -> None:
    factory = (197, 201, 193, 255)
    ink = (22, 27, 27, 255)
    draw.rectangle((20, 29, 43, 43), fill=factory, outline=ink, width=2)
    draw.polygon(((20, 29), (26, 24), (26, 29), (32, 24), (32, 29), (38, 24), (38, 29)), fill=factory, outline=ink)
    draw.rectangle((38, 19, 43, 30), fill=factory, outline=ink, width=2)
    draw.arc((15, 13, 49, 49), 205, 345, fill=(185, 195, 190, 255), width=3)
    draw.polygon(((46, 17), (48, 27), (39, 23)), fill=(185, 195, 190, 255))


def draw_infrastructure_control_icon(image: Image.Image, allowed: bool) -> None:
    inset = (36, 126, 66, 255) if allowed else (157, 45, 39, 255)
    draw = draw_inset(image, inset)

    # A perspective road makes the subject immediately read as infrastructure.
    road = ((27, 17), (37, 17), (44, 48), (20, 48))
    draw.polygon(road, fill=(48, 53, 52, 255), outline=(234, 236, 226, 255))
    for y in (22, 30, 39):
        half = 1 + (y - 20) // 9
        draw.rectangle((32 - half, y, 32 + half, y + 4), fill=(238, 211, 91, 255))

    if allowed:
        # Green field plus a large white check: infrastructure is permitted.
        draw.ellipse((34, 33, 57, 56), fill=(24, 91, 47, 255), outline=(232, 239, 228, 255), width=2)
        draw.line((39, 44, 45, 50, 54, 38), fill=(10, 35, 21, 255), width=6, joint="curve")
        draw.line((39, 43, 45, 49, 54, 37), fill=(245, 250, 241, 255), width=3, joint="curve")
    else:
        # Red field plus a prohibition ring and slash: never add infrastructure.
        draw.ellipse((10, 10, 54, 54), outline=(255, 244, 235, 255), width=5)
        draw.line((15, 15, 49, 49), fill=(68, 15, 13, 255), width=9)
        draw.line((15, 14, 50, 49), fill=(255, 239, 231, 255), width=5)


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    number_font = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 33)
    markers = [
        ("to5", "5", (30, 111, 148, 255)),
        ("to4", "4", (30, 111, 148, 255)),
        ("to3", "3", (30, 111, 148, 255)),
        ("to2", "2", (30, 111, 148, 255)),
        ("to1", "1", (30, 111, 148, 255)),
        ("direct", None, (42, 116, 72, 255)),
    ]

    for key, label, fill in markers:
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw_steel_plate(image)
        draw = draw_inset(image, fill)
        if key == "direct":
            draw_factory_icon(draw)
        else:
            bounds = draw.textbbox((0, 0), label, font=number_font, stroke_width=1)
            x = (64 - (bounds[2] - bounds[0])) / 2 - bounds[0]
            y = (64 - (bounds[3] - bounds[1])) / 2 - bounds[1] - 1
            draw.text(
                (x, y),
                label,
                font=number_font,
                fill=(255, 255, 255, 255),
                stroke_width=1,
                stroke_fill=(0, 34, 52, 255),
            )
        image.save(OUTPUT / f"marker_{key}.tga")

        if label is not None:
            warning = image.copy()
            draw_warning_badge(ImageDraw.Draw(warning))
            warning.save(OUTPUT / f"marker_{key}_warning.tga")

    queued = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw_steel_plate(queued)
    queued_draw = draw_inset(queued, (84, 89, 88, 255))
    draw_check_icon(queued_draw)
    queued.save(OUTPUT / "marker_queued.tga")

    blocked = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw_blocked_marker(blocked)
    blocked.save(OUTPUT / "marker_blocked.tga")

    for key, hidden in (("show", False), ("hide", True)):
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = draw_steel_plate(image)
        eye = (191, 207, 209, 255)
        draw.line((17, 32, 24, 25, 32, 22, 40, 25, 47, 32), fill=eye, width=3, joint="curve")
        draw.line((17, 32, 24, 39, 32, 42, 40, 39, 47, 32), fill=eye, width=3, joint="curve")
        draw.ellipse((27, 27, 37, 37), fill=(53, 126, 153, 255), outline=(224, 229, 224, 255), width=2)
        if hidden:
            draw.line((17, 17, 47, 47), fill=(35, 22, 19, 255), width=6)
            draw.line((17, 17, 47, 47), fill=(168, 74, 56, 255), width=3)
        shrink_on_canvas(image).save(OUTPUT / f"toggle_{key}.tga")

    for key, crossed in (("enable", False), ("disable", True)):
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = draw_steel_plate(image)
        draw_confirmation_icon(draw, crossed)
        shrink_on_canvas(image).save(OUTPUT / f"confirm_{key}.tga")

    for key, allowed in (("allowed", True), ("forbidden", False)):
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw_steel_plate(image)
        draw_infrastructure_control_icon(image, allowed)
        image.save(OUTPUT / f"infra_{key}.tga")

    tracking = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    tracking_draw = draw_steel_plate(tracking)
    draw_tracking_reset_icon(tracking_draw)
    shrink_on_canvas(tracking).save(OUTPUT / "tracking_reset.tga")


if __name__ == "__main__":
    main()
