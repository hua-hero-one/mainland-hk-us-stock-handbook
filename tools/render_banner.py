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
        title = page.locator("#headline").text_content()
        (ART / "logo.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -5 64 64" '
            f'role="img" aria-label="{title}">' + logo + "</svg>\n",
            encoding="utf-8",
            newline="\n",
        )

        page.set_viewport_size({"width": 900, "height": 860})
        page.evaluate("""() => {
          const svg = document.documentElement;
          svg.setAttribute('width', 900);
          svg.setAttribute('height', 860);
          svg.setAttribute('viewBox', '0 0 900 860');
          svg.insertAdjacentHTML('afterbegin', `
            <rect width="900" height="360" fill="#03102b"/>
            <rect width="900" height="360" fill="url(#grid)" opacity=".15"/>`);
          document.getElementById('backdrop').remove();
          const move = (id, t) => document.getElementById(id).setAttribute('transform', t);
          const center = (id, scale, baseline) => {
            const {x, width} = document.getElementById(id).getBBox();
            const left = 450 - (x + width / 2) * scale;
            const y = Number(document.getElementById(id).getAttribute('y'));
            move(id, `translate(${left} ${baseline - y * scale}) scale(${scale})`);
          };
          move('panorama', 'translate(-700 360)');
          move('logo', 'translate(106 27) scale(1.1)');
          move('cities', 'translate(20 -25) scale(1.1)');
          center('headline', 1.1, 205);
          center('subtitle', 1.12, 278);
          center('topics', 1.05, 336);
        }""")
        export(page, "banner-mobile.png")
        browser.close()


if __name__ == "__main__":
    main()
