"""Regenerates the social card and icon set in public/.

    python scripts/generate-og.py

Outputs (all under public/), derived from the real OhMy logo, brand palette
(src/index.css) and site copy (index.html):
    og.png                1200x630  Open Graph / Twitter card
    favicon-48.png        48x48     tab icon
    icon-192.png          192x192   manifest icon
    icon-512.png          512x512   manifest icon
    apple-touch-icon.png  180x180   iOS home screen

Arial/Segoe UI/Consolas/Georgia stand in for the self-hosted DM family, which
is not installed on this machine. Needs Pillow.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
FONTS = Path("C:/Windows/Fonts")

# Brand tokens from src/index.css (@theme)
NAVY = "#0F2854"  # --color-background
BLUE = "#1C4D8D"  # --color-secondary
MID = "#4988C4"  # --color-text
SKY = "#BDE8F5"  # --color-primary
SKY_SOFT = "#A9D4E2"

W, H = 1200, 630
MARGIN = 72
BAND = 104  # accent band on the right edge


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def logo_mark() -> Image.Image:
    """The OhMy! mark, cropped from the high-resolution transparent banner."""
    banner = Image.open(PUBLIC / "Banner_OhMy_Alt.png").convert("RGBA")
    mark_region = banner.crop((0, 0, 1200, banner.height))
    return mark_region.crop(mark_region.getchannel("A").getbbox())


def logo_banner() -> Image.Image:
    """The full horizontal OhMy! logo, cropped to its visible content."""
    banner = Image.open(PUBLIC / "Banner_OhMy_Alt.png").convert("RGBA")
    return banner.crop(banner.getchannel("A").getbbox())


def card() -> Image.Image:
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    d.rectangle([W - BAND, 0, W, H], fill=BLUE)

    # Header: the real logo, scaled down
    logo = logo_banner()
    logo_w = 500
    logo_h = round(logo.height * logo_w / logo.width)
    resized = logo.resize((logo_w, logo_h), Image.LANCZOS)
    img.paste(resized, (MARGIN - 8, 66), resized)

    d.line([(MARGIN, 248), (W - BAND - MARGIN, 248)], fill=MID, width=2)

    d.text((MARGIN - 4, 268), "OhMy! Suite", font=font("georgiab.ttf", 108), fill=SKY)

    body = font("segoeui.ttf", 31)
    d.text(
        (MARGIN, 410),
        "Local-first tools for documents, email templates, forms, grids,",
        font=body,
        fill=SKY_SOFT,
    )
    d.text(
        (MARGIN, 452),
        "charts, Gantt and UML diagrams. No sign-up, your data stays local.",
        font=body,
        fill=SKY_SOFT,
    )

    d.line([(MARGIN, 530), (W - BAND - MARGIN, 530)], fill=MID, width=2)
    mono = font("consola.ttf", 28)
    d.text((MARGIN, 548), "ohmy.lat", font=mono, fill=SKY)
    right = "github.com/ohmyapps-org"
    rfont = font("consola.ttf", 26)
    d.text(
        (W - BAND - MARGIN - d.textlength(right, font=rfont), 550),
        right,
        font=rfont,
        fill="#8CC2DA",
    )

    return img


def icons() -> dict[str, Image.Image]:
    """Reproduce public/favicon.png (navy mark on sky square) at crisp sizes."""
    mark = logo_mark()
    mask = mark.getchannel("A")
    out: dict[str, Image.Image] = {}
    for name, size in {
        "favicon-48.png": 48,
        "icon-192.png": 192,
        "icon-512.png": 512,
        "apple-touch-icon.png": 180,
    }.items():
        icon = Image.new("RGB", (size, size), SKY)
        target_w = round(size * 0.71)
        target_h = round(target_w * mark.height / mark.width)
        resized_mask = mask.resize((target_w, target_h), Image.LANCZOS)
        solid = Image.new("RGB", (target_w, target_h), NAVY)
        icon.paste(
            solid, ((size - target_w) // 2, (size - target_h) // 2), resized_mask
        )
        out[name] = icon
    return out


def main() -> None:
    card().save(PUBLIC / "og.png", optimize=True)
    for name, img in icons().items():
        img.save(PUBLIC / name, optimize=True)
    for name in [
        "og.png",
        "favicon-48.png",
        "icon-192.png",
        "icon-512.png",
        "apple-touch-icon.png",
    ]:
        print(f"{name}: {(PUBLIC / name).stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()
