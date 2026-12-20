"""从 assets/branding/banner.svg 导出 README 的两种布局和独立标识。

依赖：pip install playwright pillow && playwright install chromium
字体：Noto Sans SC、Arial（或 SVG 中列出的替代字体）。
"""

from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright


ART = Path(__file__).resolve().parents[1] / "assets" / "branding"


def export(page, name):
    page.evaluate("document.fonts.ready")
    image = Image.open(BytesIO(page.screenshot()))
    size = (image.width // 2, image.height // 2)
    image.resize(size, Image.Resampling.LANCZOS).save(ART / name, optimize=True)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1600, "height": 500}, device_scale_factor=2)
        page.goto((ART / "banner.svg").as_uri())
        export(page, "banner.png")
        logo = page.locator("#logo").inner_html()
        (ART / "logo.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -5 64 64" '
            'role="img" aria-label="跨境通">' + logo + "</svg>\n",
            encoding="utf-8",
        )

        page.set_viewport_size({"width": 900, "height": 940})
        page.evaluate("""() => {
          const svg = document.documentElement;
          svg.setAttribute('width', 900);
          svg.setAttribute('height', 940);
          svg.setAttribute('viewBox', '0 0 900 940');
          svg.insertAdjacentHTML('afterbegin', `
            <rect width="900" height="440" fill="#03102b"/>
            <rect width="900" height="440" fill="url(#grid)" opacity=".15"/>`);
          document.getElementById('backdrop').remove();
          const move = (id, t) => document.getElementById(id).setAttribute('transform', t);
          const center = (id, scale, baseline) => {
            const {x, width} = document.getElementById(id).getBBox();
            const left = 450 - (x + width / 2) * scale;
            const y = Number(document.getElementById(id).getAttribute('y') || 411);
            move(id, `translate(${left} ${baseline - y * scale}) scale(${scale})`);
          };
          move('panorama', 'translate(-700 440)');
          move('logo', 'translate(106 27) scale(1.1)');
          move('cities', 'translate(20 -25) scale(1.1)');
          center('headline', 1.1, 228);
          center('subtitle', 1.15, 306);
          center('cards', 1.34, 366);
          center('services', 1.34, 420);
        }""")
        export(page, "banner-mobile.png")
        browser.close()


if __name__ == "__main__":
    main()
