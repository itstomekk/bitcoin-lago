"""Render page-specific 1200x630 social cards with the site logo, brand fonts and real imagery.
Run: C:/Python314/python.exe tools/build_og.py
No hosted generation API, no paid calls, no publishing.
"""
import argparse
import base64
import io
import json
from html import escape
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw
from playwright.sync_api import sync_playwright
import seo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'images/og'


def data_uri(path, mime):
    return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()


def logo_uri():
    """Site logo, trimmed: drops the 5 px grey scan border baked into the PNG and the empty margin."""
    with Image.open(ROOT/'images/logo/lago-bitcoin-logo.png') as im:
        im = im.convert('RGBA'); w, h = im.size
        inner = im.crop((10, 10, w-10, h-10)); l, t, r, b = inner.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
        im.paste((0, 0, 0, 0), (122, 130, 140, 150))  # remove the stray speck above the first i (scan artefact in the source file)
        logo = im.crop((10+l-2, 10+t-2, 10+r+4, 10+b+4)); buf = io.BytesIO(); logo.save(buf, 'PNG')
    return 'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()


def markup(a):
    font = data_uri(ROOT/'fonts/bricolage-grotesque-latin-wght-normal.woff2', 'font/woff2')
    sans = data_uri(ROOT/'fonts/geist-latin-wght-normal.woff2', 'font/woff2')
    photo = data_uri(ROOT/'images/sunrise-1600.jpg', 'image/jpeg')
    heading = a['heading']; size = 88 if len(heading)<26 else 76 if len(heading)<34 else 64 if len(heading)<49 else 54
    en = a['lang']=='en'
    sub = 'A bitcoin community on Lake Atitlán.' if en else 'Una comunidad bitcoin en el Lago de Atitlán.'
    return f'''<!doctype html><html lang="{a['lang']}"><head><meta charset="utf-8"><style>
@font-face{{font-family:Bricolage;src:url("{font}")}}@font-face{{font-family:Geist;src:url("{sans}")}}
*{{box-sizing:border-box}}body{{margin:0;width:1200px;height:630px;background:#F5EFDF;color:#1E2760;position:relative;overflow:hidden;font-family:Geist,sans-serif}}
.photo{{position:absolute;right:0;top:0;width:520px;height:630px;object-fit:cover;object-position:42% center}}
.shade{{position:absolute;right:0;bottom:0;width:520px;height:150px;background:linear-gradient(to top,rgba(14,20,52,.88),rgba(14,20,52,0))}}
.left{{position:absolute;left:0;top:0;width:680px;height:630px;padding:58px 0 0 62px}}
.logo{{display:block;height:100px;width:auto;margin-left:-4px}}
.label{{margin:48px 0 20px;font-size:16px;letter-spacing:2.2px;font-weight:700;color:#28736D}}
h1{{font-family:Bricolage;font-size:{size}px;font-weight:750;line-height:1.03;letter-spacing:-2.8px;margin:0;max-width:590px;text-wrap:balance}}
.sub{{font-size:25px;line-height:1.4;margin:26px 0 0;max-width:520px}}
.foot{{position:absolute;left:62px;bottom:44px;display:flex;align-items:center;gap:14px;font-size:19px;font-weight:650}}
.chip{{background:#1E2760;color:#F5EFDF;font-size:14px;letter-spacing:1.4px;padding:6px 11px;font-weight:700}}
.weave{{position:absolute;left:0;bottom:0;width:1200px;height:12px;background:repeating-linear-gradient(to right,#1E2760 0 56px,#C04E32 56px 84px,#E6AD38 84px 112px,#28736D 112px 168px)}}
.credit{{position:absolute;right:22px;bottom:28px;font-size:14px;font-weight:600;color:#fff;letter-spacing:.2px;opacity:.95}}
</style></head><body><img class="photo" src="{photo}" alt=""><div class="shade"></div><div class="left"><img class="logo" src="{logo_uri()}" alt="Bitcoin Lago"><p class="label">{escape(a['label'])}</p><h1>{escape(heading)}</h1><p class="sub">{sub}</p></div><div class="foot"><span>itstomekk.github.io/bitcoin-lago</span><span class="chip">{'ENGLISH' if en else 'ESPAÑOL'}</span></div><div class="credit">Photo: Murray Foubister / Wikimedia Commons · CC BY-SA 2.0</div><div class="weave"></div></body></html>'''


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--only', nargs='*'); args = parser.parse_args()
    manifest = seo.write_manifest()
    items = [a for a in manifest['pages'].values() if not args.only or a['key'] in args.only]
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True)
        page = browser.new_page(viewport={'width':1200, 'height':630}, device_scale_factor=1)
        for a in items:
            page.set_content(markup(a), wait_until='load')
            page.evaluate('document.fonts.ready')
            page.wait_for_function('Array.from(document.images).every(i => i.complete && i.naturalWidth > 0)')
            bounds = page.locator('h1').bounding_box()
            sub = page.locator('.sub').bounding_box()
            foot = page.locator('.foot').bounding_box()
            if bounds['y']+bounds['height'] > 450 or sub['y'] < bounds['y']+bounds['height']+14 or sub['y']+sub['height'] > foot['y']-24 or bounds['x']+bounds['width'] > 664:
                raise RuntimeError('Title/subtitle collision or clipping: '+a['path'])
            png = page.screenshot(type='png')
            image = Image.open(io.BytesIO(png)).convert('RGB')
            dest = ROOT/a['image']; image.save(dest, 'JPEG', quality=91, optimize=True, progressive=True)
            print('wrote', dest.relative_to(ROOT), dest.stat().st_size, flush=True)
        browser.close()
    if len(items)==len(manifest['pages']):
        thumb_w, thumb_h = 400, 210
        rows = (len(items)+2)//3
        sheet = Image.new('RGB', (1200, rows*(thumb_h+26)), '#ffffff')
        d = ImageDraw.Draw(sheet)
        for n,a in enumerate(items):
            x,y=(n%3)*thumb_w,(n//3)*(thumb_h+26)
            with Image.open(ROOT/a['image']) as im: sheet.paste(im.resize((thumb_w,thumb_h)),(x,y))
            d.text((x+8,y+thumb_h+5),f'{n+1}. {a["key"][:43]} ({a["lang"]})',fill='#1E2760')
        review = ROOT/'qa/og-contact-sheet.jpg'; sheet.save(review, quality=88)
    print('Rendered', len(items), 'cards', flush=True)

if __name__ == '__main__': main()
