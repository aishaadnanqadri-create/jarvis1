"""Generate a custom JARVIS icon in blue/cyan holographic style."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ICON_PATH = Path(__file__).resolve().parent / "assets" / "jarvis_icon.ico"
ICON_PATH.parent.mkdir(parents=True, exist_ok=True)

WIDTH = 256
HEIGHT = 256

BACKGROUND_COLOR = (3, 12, 22)
GLOW_COLOR = (16, 255, 216)


def generate_icon() -> Path:
    """Generate the JARVIS icon file and return its path."""
    base_image = Image.new("RGBA", (WIDTH, HEIGHT), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(base_image)

    for i in range(8):
        radius = 90 + i * 8
        alpha = max(0, 120 - i * 14)
        draw.ellipse(
            [WIDTH // 2 - radius, HEIGHT // 2 - radius, WIDTH // 2 + radius, HEIGHT // 2 + radius],
            outline=(GLOW_COLOR[0], GLOW_COLOR[1], GLOW_COLOR[2], alpha),
            width=3,
        )

    draw.ellipse([62, 62, 194, 194], outline=(0, 150, 230, 200), width=6)
    draw.ellipse([86, 86, 170, 170], outline=(116, 220, 255, 230), width=4)

    try:
        font = ImageFont.truetype("arial.ttf", 82)
    except OSError:
        font = ImageFont.load_default()

    text = "J"
    bbox = draw.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(
        ((WIDTH - w) / 2, (HEIGHT - h) / 2 - 12),
        text,
        font=font,
        fill=(66, 255, 247, 255),
    )

    base_image.save(ICON_PATH, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32)])
    return ICON_PATH


if __name__ == "__main__":
    icon_path = generate_icon()
    print(f"Generated icon: {icon_path}")
