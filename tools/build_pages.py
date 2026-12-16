"""Generates the HKS Vision site pages, 404 page and sitemap.xml.

Every page shares the same <head>, nav and footer, so edit them here rather than in the
HTML files, then regenerate from the repository root:

    python3 tools/build_pages.py

Optional arguments: an output folder, then the folder holding styles.css and main.js
(both default to the repository root).
"""
import hashlib
import shutil
import subprocess
import tempfile
import html as htmllib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
REPO = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT   # where styles.css / main.js live
SITE = "https://www.hksvision.com/"
ORG_ID = SITE + "#organization"
LASTMOD = "2026-12-16"


def ver(name):
    """Short content hash for cache-busting static assets."""
    p = REPO / name
    return hashlib.md5(p.read_bytes()).hexdigest()[:8] if p.exists() else "1"


def page_url(path):
    return SITE + ("" if path in ("", "index.html") else path.removesuffix(".html"))


def plain(s):
    """HTML fragment -> plain text for JSON-LD."""
    return htmllib.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def jsonld(*nodes):
    data = {"@context": "https://schema.org", "@graph": list(nodes)}
    return ('    <script type="application/ld+json">\n'
            + json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
            + "\n    </script>\n")


ORG = {
    "@type": "Organization", "@id": ORG_ID, "name": "HKS Vision",
    "alternateName": ["HKSVision", "HKS Vision Italy"], "url": SITE,
    "logo": {"@type": "ImageObject", "url": SITE + "images/hks-vision-logo.png", "width": 400, "height": 338},
    "image": SITE + "images/hks-vision-logo.png",
    "slogan": "The Third Eye",
    "description": ("HKS Vision designs LED color analyzers and industrial machine vision cameras, "
                    "including 12 MP and 20 MP cameras and a 1,600 fps high-speed camera. Designed and engineered in Italy."),
    "email": "info@hksvision.com",
    "address": {"@type": "PostalAddress", "addressCountry": "IT"},
    "contactPoint": [
        {"@type": "ContactPoint", "contactType": "sales", "email": "info@hksvision.com"},
    ],
    "knowsAbout": ["Machine vision", "Industrial cameras", "High-speed cameras",
                   "LED color measurement", "Colorimetry", "Spectral analysis"],
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "#website", "name": "HKS Vision",
           "alternateName": "HKSVision", "url": SITE, "inLanguage": "en", "publisher": {"@id": ORG_ID}}


def breadcrumb(*crumbs):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": page_url(p)} for i, (n, p) in enumerate(crumbs)]}

ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
FLAG = '<span class="italy-flag" aria-hidden="true"><span></span><span></span><span></span></span>'


def head(title, desc, keywords, path, og_image="images/hks-vision-hks-4p-led-analyser.jpg", og_type="website",
         ld="", robots="index, follow"):
    url = page_url(path)
    canonical = f'\n    <!-- Canonical URL -->\n    <link rel="canonical" href="{url}">\n' if robots.startswith("index") else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <!-- SEO Meta Tags -->
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="keywords" content="{keywords}">
    <meta name="robots" content="{robots}">

    <!-- Open Graph / Social Media Meta Tags -->
    <meta property="og:site_name" content="HKS Vision">
    <meta property="og:locale" content="en_US">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:type" content="{og_type}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{SITE}{og_image}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{title}">
    <meta name="twitter:description" content="{desc}">
    <meta name="twitter:image" content="{SITE}{og_image}">
{canonical}
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=DM+Mono:ital,wght@0,300;0,400;0,500;1,300&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/styles.css?v={ver("styles.css")}">
    <link rel="icon" href="/favicon.ico" sizes="48x48">
    <link rel="icon" type="image/png" sizes="48x48" href="/images/favicon-48.png">
    <link rel="icon" type="image/png" sizes="192x192" href="/images/icon-192.png">
    <link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
    <meta name="theme-color" content="#080808">

    <!-- Google Search Console Verification -->
    <meta name="google-site-verification" content="qfSq9VXidlqEUKSuDQrUewm8gAPwl-ew5H_DX4gD2oU" />

    <!-- Structured data -->
{ld}</head>
<body>
'''


NAV_ITEMS = [("Home", "index.html"), ("Products", "products.html"), ("Technology", "technology.html"),
             ("Guides", "guides.html"), ("About", "about.html"), ("Contact", "contact.html")]


def nav(active):
    links = "\n".join(
        f'            <li><a class="nav-link{" active" if name == active else ""}" href="{href}"'
        f'{" aria-current=\"page\"" if name == active else ""}>{name}</a></li>'
        for name, href in NAV_ITEMS)
    return f'''    <nav class="nav" aria-label="Main">
        <a class="nav-logo" href="index.html">
            <img src="images/hks-vision-logo.png" alt="HKS Vision" width="400" height="338">
        </a>
        <ul class="nav-links" id="nav-links">
{links}
        </ul>
        <a class="nav-cta" href="contact.html">Request Info</a>
        <button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav-links">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>
        </button>
    </nav>
'''


FOOTER = f'''    <footer class="footer">
        <div class="footer-main">
            <div class="footer-brand">
                <img src="images/hks-vision-logo.png" alt="HKS Vision" width="400" height="338" loading="lazy" decoding="async">
                <p>Professional LED color measurement &amp; industrial vision systems. Engineered in Italy.</p>
                <div class="made-in-italy">{FLAG}<span>Designed in Italy</span></div>
            </div>
            <div>
                <div class="footer-col-title">Products</div>
                <a class="footer-link" href="led-color-analyzer.html">LED Color Analyzer</a>
                <a class="footer-link" href="cd12mp-cs-camera.html">CD12MP-CS Camera</a>
                <a class="footer-link" href="cd20mp-camera.html">CD20MP-C Camera</a>
                <a class="footer-link" href="high-speed-camera.html">HS1600 High-Speed Camera</a>
            </div>
            <div>
                <div class="footer-col-title">Company</div>
                <a class="footer-link" href="about.html">About</a>
                <a class="footer-link" href="technology.html">Technology</a>
                <a class="footer-link" href="guides.html">LED Measurement Guides</a>
                <a class="footer-link" href="/catalogue/hks-vision-product-catalogue.pdf" download>Product Catalogue (PDF)</a>
                <a class="footer-link" href="contact.html">Contact</a>
            </div>
            <div>
                <div class="footer-col-title">Contact</div>
                <a class="footer-link" href="mailto:info@hksvision.com">info@hksvision.com</a>
                <span class="footer-link small">Italy, EU</span>
            </div>
        </div>
        <div class="footer-bottom">
            <span class="footer-bottom-text">&copy; 2026 HKS Vision. All rights reserved.</span>
            <span class="footer-bottom-text">The Third Eye</span>
        </div>
    </footer>

    <script src="/main.js?v={ver("main.js")}" defer></script>
</body>
</html>
'''

CTA_BAND = f'''        <section class="accent-band" aria-label="Contact us">
            <div class="accent-band-inner">
                <div>
                    <div class="accent-band-eyebrow">Ready to see more?</div>
                    <div class="accent-band-text">Request technical specifications &amp; pricing</div>
                </div>
                <a class="btn-white" href="contact.html">Contact Us {ARROW}</a>
            </div>
        </section>
'''

# LED colour measurement guides: (slug, card title, card description)
GUIDES = [
    ("what-is-an-led-color-analyzer.html", "What Is an LED Color Analyzer?",
     "What an LED color analyzer (LED colour analyser) does, how it works, what it measures and how to choose one."),
    ("how-to-measure-led-color.html", "How to Measure LED Color and CCT",
     "Instruments, test conditions, tolerances and common mistakes when measuring LED color and color temperature."),
    ("led-color-metrics-explained.html", "LED Color Metrics Explained",
     "CIE xy, u′v′, CCT, Duv, dominant wavelength, HSI, CRI and ΔE: what the numbers on an LED report mean."),
    ("led-analyzer-vs-spectrometer-vs-colorimeter.html", "LED Analyzer vs Spectrometer vs Colorimeter",
     "How the three instruments differ, what each one measures and which to use in production or in the lab."),
]


def guide_cards(indent="                ", skip=None):
    cards = "\n".join(f'''{indent}    <a class="guide-card" href="{slug}">
{indent}        <span class="guide-card-title">{t}</span>
{indent}        <span class="guide-card-desc">{d}</span>
{indent}        <span class="guide-card-more">Read the guide {ARROW}</span>
{indent}    </a>''' for slug, t, d in GUIDES if slug != skip)
    n = sum(1 for g in GUIDES if g[0] != skip)
    cls = "guide-grid cols-2" if n % 2 == 0 else "guide-grid"
    return f'{indent}<div class="{cls}">\n{cards}\n{indent}</div>'


# Product data. Spec values follow the existing site's published specs.
LED_SPECS = [("Channels", "4, 6, 8, 12, 16 or 20 fiber-optic channels"), ("Outputs", "CIE xy, u′v′, dominant wavelength, CCT, RGB, HSI"),
             ("Accuracy", "CIE xy ±0.01"), ("Wavelength", "380–760 nm"), ("Test Time", "20 channels in &lt; 300 ms"),
             ("Interface", "USB-C and RS232")]
CAM_SPECS = [("Resolution", "12.3 Megapixel"), ("Mount", "C/CS-Mount"),
             ("Lens Focus", "Adjustable back focus (12.5–22.4 mm)"), ("Optical Range", "450–650 nm"),
             ("Output Formats", "RAW12/10/8, COMP8"), ("Data Outputs", "RGB, HSI, Wavelength, CCT, CIE xy")]

LED_SPECS_FULL = [("Channels", "4, 6, 8, 12, 16 or 20 (HKS-4P, -6P, -8P, -12P, -16P, -20P)"),
                  ("Fiber Optics", "1 mm flexible fiber, 1 m long; fits light guide probes"),
                  ("Wavelength", "380–760 nm"),
                  ("Outputs", "CIE 1931 xy, CIE 1976 u′v′, dominant wavelength, CCT, RGB, hue, saturation, intensity"),
                  ("Accuracy", "CIE xy ±0.01"), ("Intensity", "Relative, 0–99999; repeatability &lt; 3%"),
                  ("Brightness Range", "LEDs from 0 to 600 lm"), ("Test Time", "20 channels in &lt; 300 ms, in parallel"),
                  ("Interface", "USB-C and RS232"), ("Power", "USB bus power or 8–24 V external"),
                  ("Calibration", "User calibration of xy, dominant wavelength and intensity"),
                  ("Software", "Free debugging tool and reference code"), ("Size", "92 × 54 × 30 mm")]
# LED analyser models: (model, channels). Every model shares the common specs; only the channel count differs.
LED_MODELS = [("HKS-4P", 4), ("HKS-6P", 6), ("HKS-8P", 8), ("HKS-12P", 12), ("HKS-16P", 16), ("HKS-20P", 20)]
MODEL_PAGE_CHANNELS = (4, 6, 8, 12, 16, 20)   # models with their own page
DATASHEET = "datasheets/hks-vision-led-analyser-datasheet.pdf"
CHANNEL_OPTIONS = "4, 6, 8, 12, 16 or 20"
MODEL_LIST = "HKS-4P, HKS-6P, HKS-8P, HKS-12P, HKS-16P and HKS-20P"


def print_channel_overlay(shown=True, compact=False):
    """Overlay for the HKS-4P photo in PDFs: the six channel options, and which model the photo shows."""
    chip = ("background:#1847D4;color:#fff;padding:0.7mm 1.9mm;border-radius:0.7mm;font-weight:500;"
            "font-size:7pt;letter-spacing:0.04em")
    chips = "".join(f'<span style="{chip}">{n}</span>' for _, n in LED_MODELS)
    words = ('<span style="color:#9db3ff;margin-right:0.6mm">Channels</span>' + chips if compact else
             f'<span style="color:#9db3ff;margin-right:1mm">Available in</span>{chips}<span style="margin-left:0.6mm">channels</span>')
    bar = ('<div style="position:absolute;left:0;right:0;bottom:0;padding:2.3mm 2mm;background:rgba(8,8,10,.88);'
           f"color:#fff;display:flex;align-items:center;justify-content:center;gap:{'1.1mm' if compact else '1.5mm'};"
           f"font-family:'DM Mono',Menlo,monospace;font-size:6.2pt;letter-spacing:.1em;text-transform:uppercase\">{words}</div>")
    tag = ('<div style="position:absolute;left:2.6mm;top:2.6mm;background:#fff;border:0.3mm solid #d6dbe8;color:#5b6070;'
           "padding:0.7mm 2mm;border-radius:0.7mm;font-family:'DM Mono',Menlo,monospace;font-size:5.8pt;"
           'letter-spacing:.1em;text-transform:uppercase">Shown: HKS-4P · 4 channels</div>') if shown else ""
    return tag + bar


def model_slug(n):
    return f"{n}-channel-led-analyser.html"


def models_table(current=None, indent="                    "):
    rows = []
    for model, n in LED_MODELS:
        name = f'<a href="{model_slug(n)}">{model}</a>' if n in MODEL_PAGE_CHANNELS and n != current else model
        mark = ' class="is-current"' if n == current else ""
        best = {4: "Small boards, a few indicator LEDs", 6: "Small panels and modules",
                8: "Control panels and keypads", 12: "HMI panels, LED bars, interior lighting",
                16: "Dense boards, LED strips, panelised PCBs", 20: "Large arrays and high-volume lines"}[n]
        rows.append(f'{indent}            <tr{mark}><td>{name}</td><td>{n}</td><td>{best}</td></tr>')
    body = "\n".join(rows)
    return f'''{indent}<div class="table-wrap">
{indent}    <table>
{indent}        <thead><tr><th scope="col">Model</th><th scope="col">Channels (LEDs per test)</th><th scope="col">Typical use</th></tr></thead>
{indent}        <tbody>
{body}
{indent}        </tbody>
{indent}    </table>
{indent}</div>'''


LED_DESC = ("A multi-channel LED analyser that tests the color and brightness of up to 20 LEDs at once through 1 mm "
            "fiber-optic probes, reporting CIE xy, u′v′, dominant wavelength, CCT, RGB and HSI over USB-C or RS232.")
CAM_DESC = ("Professional 12.3 Megapixel industrial camera with adjustable back focus and versatile C/CS mount "
            "compatibility. Engineered for high-precision color analysis and spectral measurement.")

LED_VISUAL = '''<div class="product-visual">
                        <img src="images/hks-vision-hks-4p-led-analyser.jpg" alt="HKS Vision 4-channel LED analyser, model HKS-4P, with fiber-optic channel ports, RS232 terminal block and USB-C" width="1400" height="1050">
                        <div class="visual-shown">Shown: HKS-4P · 4 channels</div>
                        <div class="visual-channels"><span class="vc-label">Available in</span><b>4</b><b>6</b><b>8</b><b>12</b><b>16</b><b>20</b><span>channels</span></div>
                    </div>'''
HS_SPECS_SHORT = [("Sensor", "Sony IMX426 global shutter CMOS"), ("Resolution", "0.5 MP color (816 × 624)"),
                  ("Frame Rate", "Up to 1,594.75 fps (full res.)"), ("Exposure", "0.0008–838.86 ms"),
                  ("Interface", "10GigE · GigE Vision / GenICam"), ("Mount", "C-Mount")]
HS_SPECS = [("Sensor", "Sony IMX426 global shutter CMOS"), ("Sensor Format", "1/1.7″, 9.0 μm pixel size"),
            ("Resolution", "0.5 MP color (816 × 624)"),
            ("Frame Rate", "Up to 1,594.75 fps at full resolution; up to 1,609.25 fps"),
            ("Exposure Time", "0.0008–838.86 ms"),
            ("Interface", "10GigE (works with slower Ethernet), CAT 6A cabling"),
            ("Standards", "GigE Vision / GenICam"), ("Lens Mount", "C-Mount"),
            ("I/O", "Hardware trigger, GPIO for trigger / flash sync")]
C20_SPECS_SHORT = [("Sensor", "Sony IMX183, 1″ CMOS"), ("Resolution", "20 MP (5488 × 3672)"),
                   ("Frame Rate", "~19–19.5 fps (full res.)"), ("Shutter", "Rolling shutter"),
                   ("Interface", "USB 3.0 (5 Gbps), bus powered"), ("Mount", "C-Mount (CS optional)")]
C20_SPECS = [("Sensor", "Sony IMX183, 1″ CMOS"), ("Resolution", "20 MP (5488 × 3672)"),
             ("Pixel Size", "2.4 × 2.4 μm"), ("Color / Depth", "Color, Bayer RGB 8-bit / 10-bit"),
             ("Shutter", "Rolling shutter"), ("Frame Rate", "~19–19.5 fps at full resolution"),
             ("Interface", "USB 3.0 (5 Gbps)"), ("Power", "USB bus power, &lt; 3 W"),
             ("Frame Buffer", "128 MB onboard"),
             ("Trigger Modes", "Continuous, software, hardware"), ("I/O", "Opto-isolated GPIO"),
             ("Lens Mount", "C-Mount (CS-Mount optional)"), ("Dimensions", "29 × 29 × 32.7 mm, ~75 g"),
             ("Operating Systems", "Windows, Linux (x86 &amp; ARM), macOS, Android")]

HS_DESC = ("A 1,600 fps color camera built around Sony's IMX426 global shutter sensor. Captures fast motion "
           "on automation lines without blur, over 10GigE with GigE Vision and GenICam support.")
C20_DESC = ("A compact 20 MP color camera with Sony's 1-inch IMX183 sensor. Bus powered over USB 3.0, "
            "with a 128 MB frame buffer and support for every major vision library.")

HS_VISUAL = '''<div class="product-visual">
                        <img src="images/high-speed-camera.jpg" alt="HKS Vision HS1600 1,600 fps high-speed industrial camera with C-mount" width="814" height="764">
                        <span class="visual-mark tl" aria-hidden="true"></span>
                        <span class="visual-mark br" aria-hidden="true"></span>
                    </div>'''
C20_VISUAL = '''<div class="product-visual">
                        <img src="images/cd20mp-camera.jpg" alt="HKS Vision CD20MP-C 20MP USB 3.0 industrial camera" width="1000" height="1061">
                        <span class="visual-mark tl" aria-hidden="true"></span>
                        <span class="visual-mark br" aria-hidden="true"></span>
                    </div>'''

CAM_VISUAL = '''<div class="product-visual">
                        <img src="images/cd12mp-cs-camera.jpg" alt="HKS Vision CD12MP-CS 12.3MP industrial camera with C/CS-mount lens" width="1400" height="764">
                        <span class="visual-mark tl" aria-hidden="true"></span>
                        <span class="visual-mark br" aria-hidden="true"></span>
                    </div>'''


def specs(rows, indent="                    "):
    inner = "\n".join(
        f'{indent}    <div class="spec-row"><dt class="spec-key">{k}</dt><dd class="spec-val">{v}</dd></div>'
        for k, v in rows)
    return f'{indent}<dl class="product-specs">\n{inner}\n{indent}</dl>'


def clean(html):
    """Root-relative assets and extensionless internal links (Cloudflare Pages serves /page for page.html)."""
    html = re.sub(r'href="index\.html"', 'href="/"', html)
    html = re.sub(r'href="([a-z0-9-]+)\.html"', r'href="/\1"', html)
    html = re.sub(r'(src|href)="(images/[^"]+)"', r'\1="/\2"', html)
    return html


def write(name, html):
    (OUT / name).write_text(clean(html), encoding="utf-8")
    print("wrote", name)


# ── Home ────────────────────────────────────────────────────────────────────
home = head("HKS Vision | LED Color Analyzers & Industrial Cameras",
            "HKS Vision designs LED colour analysers and machine vision cameras in Italy: multi-channel LED color analyzers, 12.3MP and 20MP cameras and a 1,600 fps high-speed camera.",
            "HKS Vision, HKSVision, LED color analyzer, LED colour analyser, LED analyser, LED color measurement, industrial camera, machine vision camera, high-speed camera, 20MP camera, Designed in Italy",
            "", ld=jsonld(ORG, WEBSITE)) + nav("Home") + f'''
    <main class="page">
        <section class="hero">
            <div class="hero-grid" aria-hidden="true"></div>
            <div class="hero-scan" aria-hidden="true"></div>
            <div class="hero-corner tl" aria-hidden="true"></div>
            <div class="hero-corner tr" aria-hidden="true"></div>
            <div class="hero-corner bl" aria-hidden="true"></div>
            <div class="hero-corner br" aria-hidden="true"></div>

            <div class="hero-content">
                <div class="hero-eyebrow">
                    <div class="hero-eyebrow-line"></div>
                    <span class="label">Designed in Italy · Professional Vision Systems</span>
                </div>
                <h1 class="hero-title">
                    <span class="sr-only">HKS Vision: </span>The Third<br>
                    <em>Eye</em>
                    <span class="line2" aria-hidden="true">The Third Eye.</span>
                </h1>
                <p class="hero-desc">HKS Vision builds industrial machine vision cameras and LED color analyzers, from 20MP inspection cameras to 1,600 fps high-speed imaging. Engineered in Italy.</p>
                <div class="hero-actions">
                    <a class="btn-primary" href="products.html">Explore Products {ARROW}</a>
                    <a class="btn-outline" href="technology.html">How It Works</a>
                </div>
            </div>

            <dl class="hero-stats">
                <div class="hero-stat"><dt class="hero-stat-num">20MP</dt><dd class="hero-stat-label">Resolution</dd></div>
                <div class="hero-stat"><dt class="hero-stat-num">1,600</dt><dd class="hero-stat-label">fps High-Speed</dd></div>
                <div class="hero-stat"><dt class="hero-stat-num">20</dt><dd class="hero-stat-label">LED Channels</dd></div>
                <div class="hero-stat"><dt class="hero-stat-num">10GigE</dt><dd class="hero-stat-label">Connectivity</dd></div>
            </dl>

            <div class="hero-badge">
                {FLAG}
                <span class="made-in-italy">Designed in Italy</span>
            </div>
        </section>

        <section class="product-strip" aria-label="Products">
            <div class="product-strip-inner">
                <a class="product-strip-item" href="led-color-analyzer.html">
                    <div>
                        <span class="label">01</span>
                        <span class="product-strip-name">LED Color Analyzer</span>
                        <span class="product-strip-tag">Color &amp; Brightness Testing</span>
                    </div>
                    <span class="strip-arrow">{ARROW}</span>
                </a>
                <a class="product-strip-item" href="cd12mp-cs-camera.html">
                    <div>
                        <span class="label">02</span>
                        <span class="product-strip-name">CD12MP-CS Industrial Camera</span>
                        <span class="product-strip-tag">Machine Vision</span>
                    </div>
                    <span class="strip-arrow">{ARROW}</span>
                </a>
                <a class="product-strip-item" href="cd20mp-camera.html">
                    <div>
                        <span class="label">03</span>
                        <span class="product-strip-name">CD20MP-C Industrial Camera</span>
                        <span class="product-strip-tag">20 MP · Machine Vision</span>
                    </div>
                    <span class="strip-arrow">{ARROW}</span>
                </a>
                <a class="product-strip-item" href="high-speed-camera.html">
                    <div>
                        <span class="label">04</span>
                        <span class="product-strip-name">HS1600 High-Speed Camera</span>
                        <span class="product-strip-tag">1,600 fps · Motion Analysis</span>
                    </div>
                    <span class="strip-arrow">{ARROW}</span>
                </a>
            </div>
        </section>

        <section class="teaser">
            <div>
                <div class="label">About HKS Vision</div>
                <h2 class="section-title">Italian precision.<br>Global standards.</h2>
                <p>HKS Vision represents the pinnacle of Italian engineering excellence. Each instrument is meticulously crafted combining traditional Italian precision with cutting-edge optical technology.</p>
                <p>Our commitment to quality is reflected in every component — from advanced optical sensors to the sophisticated software powering them.</p>
                <a class="btn-outline" href="about.html">Our Story {ARROW}</a>
            </div>
            <div class="feature-tiles">
                <div class="feature-tile"><div class="feature-tile-title">Italian<br>Engineering</div><div class="feature-tile-desc">Designed in Italy</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Precision<br>Optics</div><div class="feature-tile-desc">CIE xy ±0.01 accuracy</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Industrial<br>Grade</div><div class="feature-tile-desc">IP65 certified</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Global<br>Standards</div><div class="feature-tile-desc">ISO 9001 compliant</div></div>
            </div>
        </section>

{CTA_BAND}    </main>

''' + FOOTER
write("index.html", home)


# ── Products ────────────────────────────────────────────────────────────────
products = head("LED Color Analyzers & Machine Vision Cameras | HKS Vision",
                "HKS Vision products: the LED Color Analyzer for CIE color and CCT testing, the CD12MP-CS 12.3MP and CD20MP-C 20MP industrial cameras, and the HS1600 1,600 fps high-speed camera.",
                "HKS Vision products, LED color analyzer, LED colour analyser, machine vision camera, industrial camera, high-speed camera, 1600 fps, 20MP camera, CD12MP-CS",
                "products.html", ld=jsonld(
                    {"@type": "ItemList", "name": "HKS Vision products", "itemListElement": [
                        {"@type": "ListItem", "position": i + 1, "url": page_url(u), "name": n} for i, (n, u) in enumerate([
                            ("LED Color Analyzer", "led-color-analyzer.html"),
                            ("CD12MP-CS Industrial Camera", "cd12mp-cs-camera.html"),
                            ("CD20MP-C Industrial Camera", "cd20mp-camera.html"),
                            ("HS1600 High-Speed Camera", "high-speed-camera.html")])]},
                    breadcrumb(("Home", ""), ("Products", "products.html")))) + nav("Products") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">Product Line</div>
                <h1 class="section-title">Instruments of<br>Precision</h1>
                <a class="btn-outline header-download" href="/catalogue/hks-vision-product-catalogue.pdf" download>Download the product catalogue (PDF) {ARROW}</a>
            </header>
            <div class="products-grid is-linked">
                <article class="product-card">
                    <div class="product-number">PRODUCT — 01</div>
                    {LED_VISUAL}
                    <h2 class="product-name"><a href="led-color-analyzer.html">LED Color Analyzer</a></h2>
                    <div class="product-model">HKS-LCA SERIES</div>
                    <p class="product-desc">{LED_DESC}</p>
{specs(LED_SPECS)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request Datasheet {ARROW}</a>
                        <a class="btn-outline" href="led-color-analyzer.html">View Details</a>
                    </div>
                </article>

                <article class="product-card">
                    <div class="product-number">PRODUCT — 02</div>
                    {CAM_VISUAL}
                    <h2 class="product-name"><a href="cd12mp-cs-camera.html">CD12MP-CS Camera</a></h2>
                    <div class="product-model">HKS-CD12MP-CS</div>
                    <p class="product-desc">{CAM_DESC}</p>
{specs(CAM_SPECS)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request Datasheet {ARROW}</a>
                        <a class="btn-outline" href="cd12mp-cs-camera.html">View Details</a>
                    </div>
                </article>

                <article class="product-card">
                    <div class="product-number">PRODUCT — 03</div>
                    {C20_VISUAL.replace('height="1061">', 'height="1061" loading="lazy" decoding="async">')}
                    <h2 class="product-name"><a href="cd20mp-camera.html">CD20MP-C Camera</a></h2>
                    <div class="product-model">HKS-CD20MP-C</div>
                    <p class="product-desc">{C20_DESC}</p>
{specs(C20_SPECS_SHORT)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request Datasheet {ARROW}</a>
                        <a class="btn-outline" href="cd20mp-camera.html">View Details</a>
                    </div>
                </article>

                <article class="product-card">
                    <div class="product-number">PRODUCT — 04</div>
                    {HS_VISUAL.replace('height="764">', 'height="764" loading="lazy" decoding="async">')}
                    <h2 class="product-name"><a href="high-speed-camera.html">HS1600 High-Speed Camera</a></h2>
                    <div class="product-model">HKS-HS1600-10G</div>
                    <p class="product-desc">{HS_DESC}</p>
{specs(HS_SPECS_SHORT)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request Datasheet {ARROW}</a>
                        <a class="btn-outline" href="high-speed-camera.html">View Details</a>
                    </div>
                </article>
            </div>
        </div>
    </main>

''' + FOOTER
write("products.html", products)


# ── Technology ──────────────────────────────────────────────────────────────
DIAGRAMS = {
    1: '''<svg width="120" height="80" viewBox="0 0 120 80" fill="none" role="img" aria-label="Visible wavelength bands">
                            <rect x="0" y="20" width="16" height="40" fill="hsl(200,80%,40%)" opacity="0.8"/>
                            <rect x="22" y="20" width="16" height="40" fill="hsl(220,80%,48%)" opacity="0.8"/>
                            <rect x="44" y="20" width="16" height="40" fill="hsl(240,80%,56%)" opacity="0.8"/>
                            <rect x="66" y="20" width="16" height="40" fill="hsl(260,80%,64%)" opacity="0.8"/>
                            <rect x="88" y="20" width="16" height="40" fill="hsl(280,80%,72%)" opacity="0.8"/>
                            <line x1="0" y1="60" x2="110" y2="60" stroke="#444" stroke-width="1"/>
                            <text x="55" y="76" fill="#888" font-size="8" text-anchor="middle" font-family="monospace">380–760 NM</text>
                        </svg>''',
    2: '''<svg width="120" height="80" viewBox="0 0 120 80" fill="none" aria-hidden="true">
                            <circle cx="60" cy="40" r="30" stroke="var(--accent)" stroke-width="1" opacity="0.4"/>
                            <circle cx="60" cy="40" r="20" stroke="var(--accent)" stroke-width="1" opacity="0.6"/>
                            <circle cx="60" cy="40" r="8" fill="var(--accent)" opacity="0.8"/>
                            <line x1="60" y1="10" x2="60" y2="30" stroke="var(--accent)" stroke-width="1.5"/>
                            <line x1="90" y1="40" x2="70" y2="40" stroke="var(--accent)" stroke-width="1.5"/>
                        </svg>''',
    3: '''<svg width="120" height="80" viewBox="0 0 120 80" fill="none" aria-hidden="true">
                            <rect x="10" y="15" width="100" height="50" rx="2" stroke="#333" stroke-width="1"/>
''' + "\n".join(
        f'                            <line x1="{20 + i * 14}" y1="20" x2="{20 + i * 14}" y2="60" stroke="#1847D4" stroke-width="1" opacity="{0.3 + i * 0.1:.1f}"/>'
        for i in range(7)) + '''
                            <polyline points="10,60 30,45 50,50 70,30 90,35 110,20" stroke="var(--accent)" stroke-width="1.5" fill="none"/>
                        </svg>''',
    4: '''<svg width="120" height="80" viewBox="0 0 120 80" fill="none" aria-hidden="true">
                            <rect x="30" y="20" width="60" height="40" rx="2" stroke="#444" stroke-width="1"/>
                            <text x="60" y="44" fill="var(--accent-light)" font-size="10" text-anchor="middle" font-family="monospace">xy ±0.01</text>
                            <rect x="10" y="30" width="16" height="20" fill="#1847D4" opacity="0.8"/>
                            <rect x="94" y="30" width="16" height="20" fill="#1847D4" opacity="0.6"/>
                            <line x1="26" y1="40" x2="30" y2="40" stroke="#444" stroke-width="1" stroke-dasharray="2,2"/>
                            <line x1="90" y1="40" x2="94" y2="40" stroke="#444" stroke-width="1" stroke-dasharray="2,2"/>
                        </svg>''',
}
STEPS = [
    ("01", "Light Capture Through Fiber Optics",
     "Flexible 1 mm fiber-optic cables, or light guide probes, sit over each LED and carry its light to the analyzer: up to 20 channels, one per LED, for LEDs from 380 to 760 nm."),
    ("02", "Parallel Multi-Channel Measurement",
     "Every channel is measured at the same time, capturing the red, green and blue content and the intensity of each LED's light. A 20-channel analyzer completes a full test in under 300 ms."),
    ("03", "Color Calculation",
     "The readings are converted into CIE 1931 xy (±0.01) and CIE 1976 u′v′ chromaticity, dominant wavelength, correlated color temperature (CCT), and hue, saturation and intensity (HSI). Users can calibrate xy, dominant wavelength and intensity against their own reference LEDs."),
    ("04", "Output to Your Test System",
     "Results for every channel are read over USB-C or RS232. A free debugging tool and reference code make it simple to build the analyzer into automated test fixtures."),
]
steps_html = "\n".join(f'''                <li class="tech-step">
                    <div class="tech-step-num" aria-hidden="true">{n}</div>
                    <div class="tech-step-content">
                        <h2 class="tech-step-title">{t}</h2>
                        <p class="tech-step-desc">{d}</p>
                    </div>
                    <div class="tech-step-visual">
                        {DIAGRAMS[i + 1]}
                    </div>
                </li>''' for i, (n, t, d) in enumerate(STEPS))
PERF = [("Channels", "Up to 20", "4, 6, 8, 12, 16 or 20 per model"), ("Wavelength", "380–760 nm", "Visible LEDs"),
        ("Color Accuracy", "xy ±0.01", "CIE 1931 xy / 1976 u′v′"), ("Test Time", "&lt; 300 ms", "All 20 channels"),
        ("Intensity", "&lt; 3%", "Repeatability"), ("Interface", "USB-C / RS232", "USB or 8–24 V power")]
perf_html = "\n".join(f'''                    <div class="perf-cell">
                        <div class="spec-key">{k}</div>
                        <div class="perf-value">{v}</div>
                        <div class="perf-sub">{s}</div>
                    </div>''' for k, v, s in PERF)

technology = head("How LED Color Measurement Works | HKS Vision Technology",
                  "How the HKS Vision LED Color Analyzer works: fiber-optic probes, parallel multi-channel measurement, and CIE xy, u′v′, CCT, dominant wavelength and HSI over USB-C or RS232.",
                  "how an LED analyzer works, LED colour analyser, fiber optic LED testing, multi-channel LED measurement, CIE 1931, chromaticity, CCT, dominant wavelength, HSI, HKS Vision technology",
                  "technology.html", ld=jsonld(breadcrumb(("Home", ""), ("Technology", "technology.html")))) + nav("Technology") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">How It Works</div>
                <h1 class="section-title">The Science of<br>Seeing Color</h1>
                <p class="section-intro">The HKS Vision LED Color Analyzer combines fiber optics, parallel multi-channel sensing and calibrated color processing to test every LED on a board in a fraction of a second.</p>
            </header>

            <ol class="tech-steps">
{steps_html}
            </ol>

            <section class="specs-section">
                <h2 class="specs-title">Technical Performance Overview</h2>
                <div class="perf-grid">
{perf_html}
                </div>
            </section>

            <section class="content-section" aria-labelledby="learn-title">
                <div class="label">Learn More</div>
                <h2 class="content-heading" id="learn-title">LED color measurement guides</h2>
{guide_cards()}
            </section>
        </div>
    </main>

''' + FOOTER
write("technology.html", technology)


# ── About ───────────────────────────────────────────────────────────────────
ICON_PRECISION = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="3"/><line x1="12" y1="2" x2="12" y2="6"/><line x1="12" y1="18" x2="12" y2="22"/><line x1="2" y1="12" x2="6" y2="12"/><line x1="18" y1="12" x2="22" y2="12"/></svg>'
ICON_EYE = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>'
ICON_SPECTRUM = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 2v20M2 12h20M5.64 5.64l12.72 12.72M18.36 5.64L5.64 18.36"/></svg>'
ICON_CAMERA = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>'
ICON_CHIP = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="6" y="6" width="12" height="12"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>'
ICON_BOLT = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>'
ICON_SCREEN = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="2" y="4" width="20" height="13"/><path d="M8 21h8M12 17v4M7 13l3-3 2 2 4-4"/></svg>'
ICON_NETWORK = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><rect x="9" y="2" width="6" height="5"/><rect x="2" y="17" width="6" height="5"/><rect x="16" y="17" width="6" height="5"/><path d="M12 7v5M5 17v-5h14v5"/></svg>'


def value_cards(items):
    return "\n".join(f'''                <div class="value-card">
                    <div class="value-icon">{icon}</div>
                    <h3 class="value-title">{t}</h3>
                    <p class="value-desc">{d}</p>
                </div>''' for icon, t, d in items)


about = head("About HKS Vision | Italian Machine Vision & Color Measurement",
             "HKS Vision is an Italian company designing industrial machine vision cameras, high-speed cameras and LED color analyzers: precision instruments, designed and engineered in Italy.",
             "HKS Vision, about, Italian engineering, color measurement company, machine vision, Designed in Italy",
             "about.html", ld=jsonld({"@type": "AboutPage", "url": page_url("about.html"), "name": "About HKS Vision", "about": {"@id": ORG_ID}},
                                     breadcrumb(("Home", ""), ("About", "about.html")))) + nav("About") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">About Us</div>
                <h1 class="section-title">The Third Eye<br>of Industry</h1>
            </header>

            <div class="about-layout">
                <div class="about-visual">
                    <div class="scan-visual" aria-hidden="true">
                        <div class="scan-visual-label">HKS Vision — Italy</div>
                        <div class="scan-visual-line"></div>
                    </div>
                    <div class="visual-caption">{FLAG}<span>Designed in Italy</span></div>
                </div>

                <div class="about-text">
                    <p><strong>HKS Vision</strong> was founded with a single mission: to give industry the precision of a third eye. We build instruments that see what human vision cannot — the exact spectral composition of light, the precise coordinates of color, the infinitesimal differences that define quality.</p>
                    <p>Our products are designed and engineered in Italy, drawing on a deep tradition of optical craftsmanship and engineering excellence. Each instrument combines <strong>traditional precision machining</strong> with modern photonics and embedded systems engineering.</p>
                    <p>From LED luminaire factories to automotive paint lines, from pharmaceutical QC labs to broadcast studios — HKS Vision instruments work where color accuracy is not optional. They work where <strong>precision is the product</strong>.</p>
                    <p>We are committed to giving our customers not just instruments, but complete measurement solutions: hardware, software, calibration, and support — all from a single, accountable partner.</p>
                </div>
            </div>

            <div class="values-grid">
{value_cards([
    (ICON_PRECISION, "Precision First", "Every component, every algorithm, every calibration is optimized for accuracy above all else."),
    (ICON_EYE, "Italian Craft", "Designed and engineered in Italy. A heritage of Italian precision engineering is embedded in our DNA."),
    (ICON_SPECTRUM, "Full Spectrum", "From hardware to software to support, we provide complete measurement solutions."),
])}
            </div>
        </div>
    </main>

''' + FOOTER
write("about.html", about)


# ── Contact ─────────────────────────────────────────────────────────────────
contact = head("Contact HKS Vision | Request Datasheets & Pricing",
               "Request information, datasheets and pricing for HKS Vision LED color analyzers and industrial cameras. Our team responds within one business day.",
               "contact HKS Vision, request datasheet, LED color analyzer price, industrial camera enquiry",
               "contact.html", ld=jsonld({"@type": "ContactPage", "url": page_url("contact.html"), "name": "Contact HKS Vision", "about": {"@id": ORG_ID}},
                                         breadcrumb(("Home", ""), ("Contact", "contact.html")))) + nav("Contact") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">Get in Touch</div>
                <h1 class="section-title">Request Information</h1>
                <p class="section-intro">Our team will respond within one business day.</p>
            </header>

            <div class="contact-layout">
                <div class="contact-info">
                    <div>
                        <div class="contact-item-label">Enquiries &amp; Support</div>
                        <div class="contact-item-value"><a href="mailto:info@hksvision.com">info@hksvision.com</a></div>
                    </div>
                    <div>
                        <div class="contact-item-label">Headquarters</div>
                        <div class="contact-item-value">Italy<br>European Union</div>
                    </div>
                    <div>
                        <div class="contact-item-label">Website</div>
                        <div class="contact-item-value">www.hksvision.com</div>
                    </div>

                    <div class="contact-products">
                        <div class="label-dim">Our Products</div>
                        <ul>
                            <li><a href="led-color-analyzer.html">LED Color Analyzer</a></li>
                            <li><a href="cd12mp-cs-camera.html">CD12MP-CS Industrial Camera</a></li>
                            <li><a href="cd20mp-camera.html">CD20MP-C Industrial Camera</a></li>
                            <li><a href="high-speed-camera.html">HS1600 High-Speed Camera</a></li>
                        </ul>
                    </div>
                </div>

                <div>
                    <form class="contact-form" id="contact-form" action="https://formspree.io/f/xpwpjpqr" method="POST">
                        <div class="form-row">
                            <div class="form-field">
                                <label class="form-label" for="name">Full Name *</label>
                                <input class="form-input" id="name" name="name" type="text" required placeholder="Your name" autocomplete="name">
                            </div>
                            <div class="form-field">
                                <label class="form-label" for="company">Company</label>
                                <input class="form-input" id="company" name="company" type="text" placeholder="Company name" autocomplete="organization">
                            </div>
                        </div>
                        <div class="form-row">
                            <div class="form-field">
                                <label class="form-label" for="email">Email *</label>
                                <input class="form-input" id="email" name="email" type="email" required placeholder="you@company.com" autocomplete="email">
                            </div>
                            <div class="form-field">
                                <label class="form-label" for="phone">Phone</label>
                                <input class="form-input" id="phone" name="phone" type="tel" placeholder="+1 000 000 0000" autocomplete="tel">
                            </div>
                        </div>
                        <div class="form-field">
                            <label class="form-label" for="product">Product of Interest</label>
                            <select class="form-input" id="product" name="product">
                                <option value="">Select a product…</option>
                                <option>LED Color Analyzer</option>
                                <option>CD12MP-CS Industrial Camera</option>
                                <option>CD20MP-C Industrial Camera</option>
                                <option>HS1600 High-Speed Camera</option>
                                <option>Several / General Enquiry</option>
                            </select>
                        </div>
                        <div class="form-field">
                            <label class="form-label" for="message">Message</label>
                            <textarea class="form-textarea" id="message" name="message" placeholder="Describe your application or requirements…"></textarea>
                        </div>
                        <p class="form-error" role="alert" hidden>There was a problem sending your message. Please try again or email info@hksvision.com.</p>
                        <button type="submit" class="btn-primary"><span class="btn-label">Send Message</span> {ARROW}</button>
                    </form>

                    <div class="form-success" id="form-success" hidden>
                        <div class="form-success-icon">
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><polyline points="20 6 9 17 4 12"/></svg>
                        </div>
                        <h2 class="form-success-title" tabindex="-1">Message Sent</h2>
                        <p class="form-success-text">We'll be in touch within 24 hours.</p>
                        <button type="button" class="btn-outline" id="form-reset">Send Another</button>
                    </div>
                </div>
            </div>
        </div>
    </main>

''' + FOOTER
write("contact.html", contact)


# ── Product detail pages ────────────────────────────────────────────────────
def faq_html(faqs):
    items = "\n".join(f'''                    <div class="faq-item">
                        <h3 class="faq-q">{q}</h3>
                        <p class="faq-a">{a}</p>
                    </div>''' for q, a in faqs)
    return f'''            <section class="faq" aria-labelledby="faq-title">
                <div class="label">FAQ</div>
                <h2 class="faq-heading" id="faq-title">Frequently asked questions</h2>
                <div class="faq-list">
{items}
                </div>
            </section>
'''


LLM_PRODUCTS = []   # (name, model, path, description, spec rows, faqs) for llms-full.txt


def detail_page(meta, model_no, name, model, desc, visual, spec_rows, highlights_label, highlights, cols,
                category, faqs, extra="", alt_names=None):
    title, mdesc, keywords, path, image = meta
    url = page_url(path)
    product = {
        "@type": "Product", "@id": url + "#product", "name": f"HKS Vision {name}", "url": url,
        "brand": {"@type": "Brand", "name": "HKS Vision"},
        "model": model, "sku": model, "category": category, "image": SITE + image,
        "description": plain(desc),
        "additionalProperty": [{"@type": "PropertyValue", "name": plain(k), "value": plain(v)} for k, v in spec_rows],
    }
    if alt_names:
        product["alternateName"] = alt_names
    faq_ld = {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
        {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
        for q, a in faqs]}
    ld = jsonld(product, faq_ld, breadcrumb(("Home", ""), ("Products", "products.html"), (name, path)))
    LLM_PRODUCTS.append((name, model, path, plain(desc), spec_rows, faqs))
    return head(title, mdesc, keywords, path, image, og_type="product", ld=ld) + nav("Products") + f'''
    <main class="page">
        <div class="section">
            <nav class="breadcrumb" aria-label="Breadcrumb">
                <a href="index.html">Home</a><span aria-hidden="true">/</span><a href="products.html">Products</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span>
            </nav>

            <article class="product-detail">
                {visual}
                <div>
                    <div class="product-number">PRODUCT — {model_no}</div>
                    <h1 class="product-name">{name}</h1>
                    <div class="product-model">{model}</div>
                    <p class="product-desc">{desc}</p>
{specs(spec_rows)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request Datasheet {ARROW}</a>
                        <a class="btn-outline" href="products.html">All Products</a>
                    </div>
                </div>
            </article>

            <section aria-label="{highlights_label}">
                <div class="values-grid{cols}">
{value_cards(highlights)}
                </div>
            </section>

{extra}{faq_html(faqs)}        </div>

{CTA_BAND}    </main>

''' + FOOTER


LED_EXTRA = f'''            <section class="content-section" aria-labelledby="overview-title">
                <div class="label">Overview</div>
                <h2 class="content-heading" id="overview-title">A multi-channel LED analyser for production testing</h2>
                <div class="prose">
                    <p>The HKS Vision LED Color Analyzer, also called an <strong>LED colour analyser</strong> or simply an <strong>LED analyser</strong>, tests the color and brightness of LEDs during production testing. Up to 20 flexible 1 mm fiber-optic probes, one per LED, guide each LED's light to the analyzer, which measures every channel in parallel: all 20 channels in under 300 ms.</p>
                    <p>For each LED it reports RGB values, hue, saturation and intensity (HSI), dominant wavelength, correlated color temperature (CCT), CIE 1931 xy and CIE 1976 u′v′ chromaticity, which your test system reads over USB-C or RS232. It runs from USB power or an 8–24 V supply, so it fits bench setups and automated test fixtures alike, and comes with a free debugging tool and reference code.</p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="models-title">
                <div class="label">Models</div>
                <h2 class="content-heading" id="models-title">Six models: 4, 6, 8, 12, 16 or 20 channels</h2>
                <div class="prose">
                    <p>Every model has the same housing, optics, accuracy and interfaces; they differ only in the number of fiber-optic channels, which is the number of LEDs you can test at once. Choose a model with at least as many channels as the LEDs you need to check in one test cycle.</p>
{models_table()}
                    <p><a class="btn-outline" href="/{DATASHEET}" download>Download the datasheet (PDF) {ARROW}</a></p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="measures-title">
                <div class="label">Measurements</div>
                <h2 class="content-heading" id="measures-title">What the LED color analyzer measures</h2>
                <div class="prose">
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col">Output</th><th scope="col">What it tells you</th></tr></thead>
                            <tbody>
                                <tr><td>CIE 1931 x, y</td><td>The LED's color point, to ±0.01: the standard way LED colors, bins and limits are specified.</td></tr>
                                <tr><td>CIE 1976 u′, v′</td><td>The color point in a more uniform color space, for color-consistency limits (Δu′v′).</td></tr>
                                <tr><td>Dominant wavelength</td><td>The hue of a colored LED in nanometres, across 380–760 nm.</td></tr>
                                <tr><td>CCT</td><td>How warm or cool a white LED looks, in kelvin.</td></tr>
                                <tr><td>RGB</td><td>The red, green and blue content of the LED's light, used to tell different colored LEDs apart.</td></tr>
                                <tr><td>Hue and saturation</td><td>The LED's position on a 360° color wheel (red near 0°, green near 120°, blue near 240°) and how pure the color is, from 0% for white to around 95–100% for a solid color.</td></tr>
                                <tr><td>Intensity</td><td>Relative brightness from 0 to 99999, with under 3% repeatability, to catch missing, dim or wrongly driven LEDs.</td></tr>
                            </tbody>
                        </table>
                    </div>
                    <p>Intensity is a relative value for comparing LEDs against each other and against a reference, not an absolute photometric unit. <a href="led-color-metrics-explained.html">LED color metrics explained</a> covers each output in more detail.</p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="how-title">
                <div class="label">How It Works</div>
                <h2 class="content-heading" id="how-title">From LED to pass/fail in under 300 ms</h2>
                <div class="prose">
                    <ol>
                        <li><strong>Fit the probes.</strong> A 1 mm fiber-optic cable, or a light guide probe on the end of one, is fixed over each LED in your test fixture.</li>
                        <li><strong>Measure in parallel.</strong> The analyzer measures every channel at the same time; a 20-channel unit finishes in under 300 ms.</li>
                        <li><strong>Read the results.</strong> Your test system reads RGB, HSI, dominant wavelength, CCT, xy and u′v′ for each channel over USB-C or RS232.</li>
                        <li><strong>Decide.</strong> The test system compares each reading with limits taken from known-good LEDs and passes or fails the board.</li>
                    </ol>
                </div>
            </section>

            <section class="content-section" aria-labelledby="reliable-title">
                <div class="label">Best Practice</div>
                <h2 class="content-heading" id="reliable-title">Getting repeatable readings</h2>
                <div class="prose">
                    <p>Brightness readings in particular depend on how the light reaches the fiber. For consistent results, keep these the same from one board to the next:</p>
                    <ul>
                        <li>The position of the fiber relative to the LED, and its offset from the LED's optical center.</li>
                        <li>The gap between the end of the fiber or light guide and the LED.</li>
                        <li>The fiber end: cut square at 90° and kept clean.</li>
                        <li>Whether the LED is steady or flashing when it is measured.</li>
                        <li>Light from neighbouring LEDs and the room.</li>
                        <li>The type of light guide probe in use.</li>
                    </ul>
                    <p>The analyzer supports user calibration of xy coordinates, dominant wavelength and intensity, so you can calibrate it against your own reference LEDs. More advice is in <a href="how-to-measure-led-color.html">how to measure LED color and CCT</a>.</p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="apps-title">
                <div class="label">Applications</div>
                <h2 class="content-heading" id="apps-title">Who uses an LED colour analyser</h2>
                <div class="prose">
                    <ul>
                        <li><strong>Electronics production test</strong>: checking that the LEDs on assembled boards are fitted, lit and the right color, inside automated test fixtures.</li>
                        <li><strong>LED luminaire and module manufacturers</strong>: confirming color point, CCT and brightness before products ship.</li>
                        <li><strong>Quality control labs</strong>: incoming inspection of LED batches and checking that parts match their bin.</li>
                        <li><strong>R&amp;D teams</strong>: comparing LEDs, drivers and light guides during development.</li>
                    </ul>
                    <p>New to LED testing? Start with <a href="what-is-an-led-color-analyzer.html">what an LED color analyzer is</a>.</p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="guides-title">
                <div class="label">Guides</div>
                <h2 class="content-heading" id="guides-title">LED color measurement guides</h2>
{guide_cards()}
            </section>

'''

write("led-color-analyzer.html", detail_page(
    ("LED Color Analyzer & LED Colour Analyser | HKS Vision",
     "HKS Vision LED colour analyser: tests up to 20 LEDs in parallel through fiber optics, reporting CIE xy, u′v′, dominant wavelength, CCT, RGB and HSI over USB-C or RS232.",
     "LED color analyzer, LED colour analyser, LED analyser, LED analyzer, LED color analyser, LED tester, LED color tester, multi-channel LED analyzer, fiber optic LED analyzer, LED HSI, dominant wavelength, HKS Vision",
     "led-color-analyzer.html", "images/hks-vision-hks-4p-led-analyser.jpg"),
    "01", "LED Color Analyzer", "HKS-LCA SERIES", LED_DESC, LED_VISUAL.replace("\n                    ", "\n                "), LED_SPECS_FULL,
    "Features",
    [(ICON_CHIP, "Up to 20 Channels", "Six models with 4, 6, 8, 12, 16 or 20 fiber-optic channels, and good consistency between channels."),
     (ICON_BOLT, "Parallel Testing", "Every channel is measured at once: 20 LEDs in under 300 ms, so LED tests add almost nothing to cycle time."),
     (ICON_NETWORK, "USB-C &amp; RS232", "Connects to any test system over USB-C or RS232, powered over USB or from an 8–24 V supply."),
     (ICON_SCREEN, "Calibration &amp; Tools", "User calibration of xy, dominant wavelength and intensity, plus a free debugging tool and reference code.")],
    " cols-4", "LED color measurement instrument", [
        ("What is an LED color analyzer?",
         "An instrument that measures the color and brightness of individual LEDs and reports them as standard values such as CIE xy chromaticity, dominant wavelength and CCT. Manufacturers use it to check that every LED is fitted, lit and the right color."),
        ("Is an LED colour analyser the same as an LED color analyzer?",
         "Yes. “LED colour analyser” is the British spelling, used in the UK, Europe and India, and “LED color analyzer” the American one. Both, like “LED analyser”, describe the same kind of instrument."),
        ("What does the HKS Vision LED Color Analyzer measure?",
         "For each LED: RGB, hue, saturation and intensity (HSI), dominant wavelength, CCT, CIE 1931 xy and CIE 1976 u′v′, for LEDs from 380 to 760 nm."),
        ("How many LEDs can it test at once?",
         "There are six models, HKS-4P, HKS-6P, HKS-8P, HKS-12P, HKS-16P and HKS-20P, with 4, 6, 8, 12, 16 and 20 channels respectively, one LED per channel. All channels are measured in parallel, and a 20-channel unit tests all 20 LEDs in under 300 ms."),
        ("How accurate is it?",
         "CIE xy accuracy is ±0.01 and intensity repeatability is better than 3%. Intensity is a relative value from 0 to 99999 for comparing LEDs, not an absolute photometric unit. You can calibrate xy, dominant wavelength and intensity against your own reference LEDs."),
        ("How does it connect to a test system?",
         "Over USB-C or RS232. It can be powered over USB or from an 8–24 V external supply, and comes with a free debugging tool and reference code."),
        ("Which fibers and probes does it use?",
         "Flexible 1 mm fiber-optic cables, 1 m long, one per channel. It can be adapted to various light guide probes, which are not included."),
        ("How do I get a price or datasheet?",
         "Email info@hksvision.com or use the contact form, with your application and the number of LEDs you need to test. We respond within one business day."),
    ], extra=LED_EXTRA,
    alt_names=["LED Colour Analyser", "LED Color Analyser", "LED Analyzer", "LED Analyser"]))

write("cd12mp-cs-camera.html", detail_page(
    ("CD12MP-CS 12.3MP C/CS-Mount Industrial Camera | HKS Vision",
     "The HKS Vision CD12MP-CS: a 12.3MP industrial camera with C/CS mount and adjustable back focus, for high-precision color analysis and spectral measurement.",
     "HKS Vision CD12MP-CS, industrial camera, 12.3MP camera, C/CS mount camera, color analysis camera, spectral measurement, HKS Vision, Designed in Italy",
     "cd12mp-cs-camera.html", "images/cd12mp-cs-camera.jpg"),
    "02", "CD12MP-CS Industrial Camera", "HKS-CD12MP-CS", CAM_DESC, CAM_VISUAL.replace("\n                    ", "\n                "), CAM_SPECS,
    "Highlights",
    [(ICON_CAMERA, "12.3 MP", "High-resolution sensor for detailed inspection and color analysis."),
     (ICON_PRECISION, "C/CS Mount", "Versatile lens standard with adjustable back focus from 12.5 to 22.4 mm."),
     (ICON_CHIP, "RAW / RGB", "Multi-output: RAW12/10/8 and COMP8 formats, with RGB, HSI, wavelength, CCT and CIE xy data.")],
    "", "Industrial machine vision camera", [
        ("What resolution is the CD12MP-CS?", "It is a 12.3 megapixel industrial camera, built for detailed inspection and color analysis."),
        ("Which lenses fit the CD12MP-CS?", "It takes C-mount and CS-mount lenses, with adjustable back focus from 12.5 to 22.4 mm."),
        ("Which image formats does it output?", "RAW12, RAW10, RAW8 and COMP8, plus processed RGB, HSI, wavelength, CCT and CIE xy color data."),
        ("What is its optical range?", "The camera is tuned for the 450–650 nm range used in color and spectral measurement."),
    ]))

ICON_GAUGE = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 21a9 9 0 1 1 9-9"/><path d="M12 12l5-5"/><circle cx="12" cy="12" r="1.5"/></svg>'
ICON_BOX = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/></svg>'
ICON_CODE = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M8 7l-5 5 5 5M16 7l5 5-5 5"/></svg>'

write("high-speed-camera.html", detail_page(
    ("HS1600 High-Speed Camera, 1,600 fps 10GigE | HKS Vision",
     "The HKS Vision HS1600 high-speed camera: Sony IMX426 global shutter sensor, up to 1,594.75 fps at 816 × 624, 10GigE with GigE Vision and GenICam, C-mount.",
     "high-speed camera, 1600 fps camera, IMX426, global shutter camera, 10GigE camera, motion analysis camera, HKS Vision",
     "high-speed-camera.html", "images/high-speed-camera.jpg"),
    "04", "HS1600 High-Speed Camera", "HKS-HS1600-10G", HS_DESC, HS_VISUAL.replace("\n                    ", "\n                "), HS_SPECS,
    "Typical use cases",
    [(ICON_GAUGE, "High-Speed Motion Analysis", "Slow down fast events to debug equipment and tune automation lines."),
     (ICON_BOLT, "Pneumatics &amp; Feeders", "Test pneumatic cylinder strokes and watch vibratory bowl feeders frame by frame."),
     (ICON_BOX, "Packaging Inspection", "Inspect packaging machinery at speed, where color differentiation matters.")],
    "", "High-speed industrial camera", [
        ("How many frames per second does the HS1600 record?", "Up to 1,594.75 fps at its full 816 × 624 resolution, and up to 1,609.25 fps."),
        ("Is it a global shutter camera?", "Yes. It uses Sony's IMX426 global shutter CMOS sensor (1/1.7″, 9.0 μm pixels), so fast motion is captured without rolling-shutter skew."),
        ("What interface does it use?", "10GigE with GigE Vision and GenICam support. It also works with slower Ethernet links and uses CAT 6A cabling."),
        ("Can it be synchronized with lighting or other machines?", "Yes. It supports hardware triggering and has GPIO for trigger and flash synchronization."),
        ("What is a 1,600 fps camera used for?", "High-speed motion analysis and equipment debugging on automation lines, pneumatic cylinder stroke testing, vibratory bowl feeders and packaging machinery."),
    ]))

write("cd20mp-camera.html", detail_page(
    ("CD20MP-C 20MP USB 3.0 Industrial Camera, Sony IMX183 | HKS Vision",
     "The HKS Vision CD20MP-C: a compact 20 MP color industrial camera with Sony 1-inch IMX183 sensor, USB 3.0 bus power, 128 MB frame buffer and C-mount.",
     "20MP industrial camera, IMX183 camera, USB 3.0 camera, C-mount camera, machine vision camera, HKS Vision",
     "cd20mp-camera.html", "images/cd20mp-camera.jpg"),
    "03", "CD20MP-C Industrial Camera", "HKS-CD20MP-C", C20_DESC, C20_VISUAL.replace("\n                    ", "\n                "), C20_SPECS,
    "Highlights",
    [(ICON_CAMERA, "20 MP, 1-inch Sensor", "5488 × 3672 color images from Sony's IMX183 with 2.4 μm pixels."),
     (ICON_BOX, "Compact &amp; Bus Powered", "29 × 29 × 32.7 mm and about 75 g, powered over USB at under 3 W."),
     (ICON_CODE, "Open Software Support", "Works with Halcon, VisionPro, LabVIEW and OpenCV, in C/C++, C#, Python and Java.")],
    "", "Industrial machine vision camera", [
        ("Which sensor does the CD20MP-C use?", "Sony's IMX183, a 1-inch 20 MP CMOS sensor (5488 × 3672) with 2.4 μm pixels and a rolling shutter."),
        ("How fast is the CD20MP-C?", "About 19–19.5 fps at full 20 MP resolution over USB 3.0 (5 Gbps)."),
        ("Does it need a separate power supply?", "No. It runs on USB bus power at under 3 W and has a 128 MB onboard frame buffer."),
        ("Which software and operating systems are supported?", "Windows, Linux (x86 and ARM), macOS and Android, with Halcon, VisionPro, LabVIEW and OpenCV, and SDKs for C/C++, C#, Python and Java."),
        ("Which lens mount does it use?", "C-mount, with CS-mount available as an option. The body is 29 × 29 × 32.7 mm and weighs about 75 g."),
    ]))


# ── LED analyser model pages ────────────────────────────────────────────────
LED_COMMON_SPECS = [row for row in LED_SPECS_FULL if row[0] != "Channels"]
LED_OUTPUTS = "RGB, hue, saturation and intensity (HSI), dominant wavelength, CCT, CIE 1931 xy and CIE 1976 u′v′"
REAL_PHOTO = ("images/led-analyzer-product.jpeg", "HKS Vision multi-channel LED analyser with fiber-optic cables fitted", 1280, 882)
RENDER_4P = ("images/hks-vision-hks-4p-led-analyser.jpg", "HKS Vision HKS-4P 4-channel LED analyser with fiber-optic channel ports, RS232 terminal block and USB-C", 1400, 1050)

MODEL_COPY = {
    4: ("A compact 4-channel LED analyser for small boards, single lamps and bench work.",
        ["Indicator and status LEDs on small control boards and power supplies.",
         "Compact test fixtures where there is room for only a few fibers.",
         "R&amp;D and lab benches, comparing a few LEDs, drivers or light guides.",
         "Quality-control spot checks of single LEDs or small lamps."]),
    6: ("A 6-channel LED analyser for small panels, modules and compact test fixtures.",
        ["Small control panels and appliance displays with up to six indicator LEDs.",
         "LED modules and small lamps with several LEDs.",
         "Test fixtures that check all the status LEDs on one board in a single step.",
         "R&amp;D and quality-control comparisons of up to six LEDs side by side."]),
    8: ("An 8-channel LED analyser for control panels, keypads and multi-LED modules.",
        ["Control panels, keypads and appliance user interfaces with several indicator LEDs.",
         "Front panels of network, telecom and industrial equipment.",
         "LED modules with up to eight LEDs or color states to check.",
         "Testing two 4-LED boards side by side in one fixture."]),
    12: ("A 12-channel LED analyser for HMI panels, LED bars and interior lighting.",
         ["HMI panels and backlit membrane keypads.",
          "Automotive interior, switch and dashboard lighting.",
          "LED bars and small luminaires with a dozen LEDs.",
          "Boards that mix single-color and RGB indicator LEDs."]),
    16: ("A 16-channel LED analyser for densely populated boards, LED strips and panelised PCBs.",
         ["Densely populated boards with many indicator LEDs.",
          "LED strips and linear modules, sampled along their length.",
          "Panelised PCBs, testing several boards in one fixture.",
          "Backlit keyboards and large control panels."]),
    20: ("The 20-channel flagship: 20 LEDs tested in parallel in under 300 ms.",
         ["Large LED arrays and boards with up to 20 LEDs.",
          "Panelised PCBs on high-volume production lines, where cycle time matters most.",
          "LED luminaire and module quality control.",
          "Automated test fixtures that check every LED in a single step."]),
}


def model_page(model, n):
    slug = model_slug(n)
    url = page_url(slug)
    name = f"{n}-Channel LED Analyser"
    tagline, uses = MODEL_COPY[n]
    img, alt, w, h = RENDER_4P if n == 4 else REAL_PHOTO
    spec_rows = [("Model", model), ("Channels", f"{n} fiber-optic channels, measured in parallel")] + LED_COMMON_SPECS
    others = [(m, c) for m, c in LED_MODELS if c != n]
    bigger = next((m for m, c in LED_MODELS if c > n), None)
    faqs = [
        (f"How many LEDs can the {model} test at once?",
         f"Up to {n}, one LED per fiber-optic channel. All {n} channels are measured in parallel"
         + (", in under 300 ms." if n == 20 else ", so adding LEDs doesn't add test steps.")),
        (f"What does the {model} measure?",
         f"For each LED: {LED_OUTPUTS}, for LEDs from 380 to 760 nm. CIE xy accuracy is ±0.01 and intensity repeatability is better than 3%."),
        (f"How does the {model} connect to a test system?",
         "Over USB-C or RS232. It can be powered over USB or from an 8–24 V supply, and comes with a free debugging tool and reference code."),
        (f"How is the {model} different from the other HKS Vision LED analysers?",
         f"Only in the number of channels. All six models ({MODEL_LIST}) share the same 92 × 54 × 30 mm housing, 380–760 nm range, CIE xy ±0.01 accuracy and USB-C and RS232 interfaces."),
    ]
    product = {
        "@type": "Product", "@id": url + "#product", "name": f"HKS Vision {model} {name}", "url": url,
        "brand": {"@type": "Brand", "name": "HKS Vision"}, "model": model, "sku": model, "mpn": model,
        "category": "LED color measurement instrument", "image": SITE + img,
        "description": f"{n}-channel LED analyser (LED colour analyser) that tests {n} LEDs in parallel through 1 mm fiber optics, "
                       f"reporting {plain(LED_OUTPUTS)} over USB-C or RS232.",
        "alternateName": [f"{n}-Channel LED Colour Analyser", f"{n} Channel LED Analyzer"],
        "isRelatedTo": {"@id": page_url("led-color-analyzer.html") + "#product"},
        "additionalProperty": [{"@type": "PropertyValue", "name": plain(k), "value": plain(v)} for k, v in spec_rows],
    }
    faq_ld = {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
        {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs]}
    ld = jsonld(product, faq_ld, breadcrumb(("Home", ""), ("Products", "products.html"),
                                           ("LED Color Analyzer", "led-color-analyzer.html"), (name, slug)))
    uses_html = "\n".join(f"                        <li>{u}</li>" for u in uses)
    return head(f"{name} {model} | HKS Vision",
                f"HKS Vision {model}: {n}-channel LED analyser testing {n} LEDs in parallel via fiber optics. "
                f"CIE xy, u′v′, dominant wavelength, CCT, RGB and HSI over USB-C/RS232.",
                f"{n} channel LED analyser, {n} channel LED analyzer, {n}-channel LED colour analyser, {model}, HKS Vision {model}, "
                "multi-channel LED analyser, fiber optic LED tester, LED colour analyser",
                slug, img, og_type="product", ld=ld) + nav("Products") + f'''
    <main class="page">
        <div class="section">
            <nav class="breadcrumb" aria-label="Breadcrumb">
                <a href="index.html">Home</a><span aria-hidden="true">/</span><a href="products.html">Products</a><span aria-hidden="true">/</span><a href="led-color-analyzer.html">LED Color Analyzer</a><span aria-hidden="true">/</span><span aria-current="page">{name}</span>
            </nav>

            <article class="product-detail">
                <div class="product-visual">
                    <img src="{img}" alt="{alt}" width="{w}" height="{h}">
                    <div class="visual-leds" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
                </div>
                <div>
                    <div class="product-number">LED ANALYSER — {n} CHANNELS</div>
                    <h1 class="product-name">{name}</h1>
                    <div class="product-model">{model}</div>
                    <p class="product-desc">{tagline} The {model} measures {n} LEDs at once through flexible 1 mm fiber-optic probes and reports {LED_OUTPUTS} for each one, over USB-C or RS232.</p>
{specs(spec_rows)}
                    <div class="product-actions">
                        <a class="btn-primary" href="contact.html">Request a Quote {ARROW}</a>
                        <a class="btn-outline" href="/{DATASHEET}" download>Datasheet (PDF)</a>
                    </div>
                </div>
            </article>

            <section class="content-section" aria-labelledby="uses-title">
                <div class="label">Applications</div>
                <h2 class="content-heading" id="uses-title">What the {model} is used for</h2>
                <div class="prose">
                    <ul>
{uses_html}
                    </ul>
                    <p>Like every HKS Vision LED analyser, it supports user calibration of xy, dominant wavelength and intensity against your own reference LEDs. For tips on fiber positioning and repeatable readings, see the <a href="led-color-analyzer.html">LED Color Analyzer overview</a> and <a href="how-to-measure-led-color.html">how to measure LED color</a>.</p>
                </div>
            </section>

            <section class="content-section" aria-labelledby="choose-title">
                <div class="label">Choosing a Model</div>
                <h2 class="content-heading" id="choose-title">Is {n} channels the right size?</h2>
                <div class="prose">
                    <p>Each channel takes one fiber and measures one LED, so choose a model with at least as many channels as the LEDs you need to check in one test cycle. The {model} checks up to {n} LEDs per cycle{f"; if you need more, the {bigger} adds channels without changing anything else" if bigger else ", the most of any HKS Vision model"}.</p>
{models_table(current=n)}
                </div>
            </section>

{faq_html(faqs)}        </div>

{CTA_BAND}    </main>

''' + FOOTER


for _model, _n in LED_MODELS:
    if _n in MODEL_PAGE_CHANNELS:
        write(model_slug(_n), model_page(_model, _n))


# ── PDF datasheet (printed by headless Chrome; skipped if Chrome isn't installed) ──
def find_chrome():
    return next((c for c in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                             shutil.which("google-chrome") or "", shutil.which("chromium") or ""]
                 if c and Path(c).exists()), None)


def print_pdf(html, rel_out):
    """Print an HTML string to OUT/rel_out as a PDF with headless Chrome."""
    out = OUT / rel_out
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "print.html"
        src.write_text(html, encoding="utf-8")
        subprocess.run([find_chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profile", "--allow-file-access-from-files",
                        "--virtual-time-budget=10000", f"--print-to-pdf={out}", src.as_uri()],
                       check=True, capture_output=True, timeout=180)
    print(f"wrote {rel_out}")


def build_datasheet():
    chrome = find_chrome()
    if not chrome:
        print(f"skipped {DATASHEET}: Google Chrome not found")
        return
    img = (REPO / "images/hks-vision-hks-4p-led-analyser.jpg").resolve().as_uri()
    logo = (REPO / "images/hks-vision-logo.png").resolve().as_uri()
    spec_rows = "\n".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in
                          [("Models", "HKS-4P, HKS-6P, HKS-8P, HKS-12P, HKS-16P, HKS-20P"),
                           ("Channels", "4, 6, 8, 12, 16 or 20, measured in parallel")] + LED_COMMON_SPECS)
    model_rows = "\n".join(f"<tr><td>{m}</td><td>{c} channels</td><td>{c} LEDs</td></tr>" for m, c in LED_MODELS)
    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>HKS Vision LED Analyser Datasheet: HKS-4P, 6P, 8P, 12P, 16P, 20P</title>
<style>
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; color: #1a1a1a; font-size: 9.5pt; line-height: 1.5; }}
.page {{ width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; }}
.page:last-child {{ page-break-after: auto; }}
.band {{ background: #080808; color: #fff; padding: 9mm 16mm 7mm; display: flex; align-items: center; justify-content: space-between; }}
.band img {{ height: 15mm; filter: brightness(0) invert(1); }}
.band .doc {{ text-align: right; font-size: 8pt; letter-spacing: .14em; text-transform: uppercase; color: #9db3ff; }}
.band .doc b {{ display: block; color: #fff; font-size: 10pt; letter-spacing: .08em; margin-top: 1mm; }}
.body {{ padding: 7mm 16mm 0; }}
.eyebrow {{ font-size: 8pt; letter-spacing: .16em; text-transform: uppercase; color: #1847D4; font-weight: 600; }}
h1 {{ font-size: 27pt; line-height: 1.05; letter-spacing: -.02em; margin: 2mm 0 1.5mm; }}
.models {{ font-size: 10.5pt; color: #555; letter-spacing: .02em; }}
.hero {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 8mm; margin-top: 7mm; align-items: start; }}
.hero img {{ width: 100%; display: block; border-radius: 1.5mm; }}
.lead {{ font-size: 10.5pt; line-height: 1.55; }}
.stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 2.5mm; margin-top: 5mm; }}
.stat {{ border: 0.3mm solid #dde3f5; background: #f5f7fd; padding: 3mm 3.5mm; border-radius: 1mm; }}
.stat b {{ display: block; font-size: 15pt; color: #1847D4; letter-spacing: -.01em; }}
.stat span {{ font-size: 7.5pt; color: #555; text-transform: uppercase; letter-spacing: .08em; }}
h2 {{ font-size: 12pt; margin: 6.5mm 0 2.5mm; padding-bottom: 1.5mm; border-bottom: 0.5mm solid #1847D4; letter-spacing: -.01em; }}
ul.features {{ columns: 2; column-gap: 8mm; list-style: none; }}
ul.features li {{ break-inside: avoid; padding: 0 0 2.2mm 4.5mm; position: relative; }}
ul.features li::before {{ content: ""; position: absolute; left: 0; top: 1.9mm; width: 2mm; height: 2mm; background: #1847D4; }}
table {{ width: 100%; border-collapse: collapse; }}
th, td {{ text-align: left; vertical-align: top; padding: 1.1mm 2.5mm; border-bottom: 0.25mm solid #e2e2e2; }}
.specs th {{ width: 38%; font-weight: 600; color: #333; background: #f7f7f7; }}
.models-t thead th {{ background: #080808; color: #fff; font-size: 8pt; letter-spacing: .1em; text-transform: uppercase; font-weight: 600; }}
.two {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; }}
.small {{ font-size: 8.8pt; color: #333; }}
.small p + p, .small ul {{ margin-top: 1.4mm; }}
.small ul {{ padding-left: 4mm; }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 0; padding: 5mm 16mm; background: #f2f4fa; display: flex; justify-content: space-between; font-size: 8pt; color: #444; }}
.foot b {{ color: #1847D4; }}
</style></head>
<body>
<section class="page">
  <div class="band"><img src="{logo}" alt="HKS Vision"><div class="doc">Product Datasheet<b>LED Analyser Series</b></div></div>
  <div class="body">
    <div class="eyebrow">Multi-channel LED colour &amp; intensity analyser</div>
    <h1>HKS Vision LED Analyser</h1>
    <div class="models">HKS-4P · HKS-6P · HKS-8P · HKS-12P · HKS-16P · HKS-20P</div>
    <div class="hero">
      <div style="position:relative;border-radius:1.5mm;overflow:hidden"><img src="{img}" alt="HKS Vision HKS-4P LED analyser">{print_channel_overlay()}</div>
      <div>
        <p class="lead">The HKS Vision LED Analyser tests the color and brightness of LEDs during production testing. Flexible 1 mm fiber-optic probes guide light from up to 20 LEDs to the analyser, which measures every channel in parallel and reports RGB, hue, saturation and intensity (HSI), dominant wavelength, CCT, CIE 1931 xy and CIE 1976 u′v′ over USB-C or RS232.</p>
        <div class="stats">
          <div class="stat"><b>6 models</b><span>4, 6, 8, 12, 16 or 20 ch.</span></div>
          <div class="stat"><b>&lt; 300 ms</b><span>20 channels, parallel</span></div>
          <div class="stat"><b>xy ±0.01</b><span>Color accuracy</span></div>
          <div class="stat"><b>380–760 nm</b><span>Wavelength range</span></div>
        </div>
      </div>
    </div>
    <h2>Features</h2>
    <ul class="features">
      <li>USB-C and RS232 interfaces for any test system</li>
      <li>Measures LEDs from 380 to 760 nm</li>
      <li>Wide brightness range: LEDs from 0 to 600 lm</li>
      <li>Good consistency between channels</li>
      <li>Outputs CIE 1931 xy, CIE 1976 u′v′, dominant wavelength, RGB, saturation and intensity</li>
      <li>Correlated color temperature (CCT) output</li>
      <li>Parallel testing: all 20 channels in under 300 ms</li>
      <li>USB bus power or 8–24 V external supply</li>
      <li>User calibration of xy, dominant wavelength and intensity</li>
      <li>Free debugging tool and reference code</li>
      <li>Fits a range of light guide probes (not included)</li>
      <li>Compact 92 × 54 × 30 mm housing</li>
    </ul>
  </div>
  <div class="foot"><span><b>HKS Vision</b> · Designed in Italy</span><span>info@hksvision.com · www.hksvision.com/led-color-analyzer</span></div>
</section>
<section class="page">
  <div class="band"><img src="{logo}" alt="HKS Vision"><div class="doc">Product Datasheet<b>LED Analyser Series</b></div></div>
  <div class="body">
    <h2 style="margin-top:0">Specifications</h2>
    <table class="specs">{spec_rows}</table>
    <div class="two">
      <div>
        <h2>Models</h2>
        <table class="models-t"><thead><tr><th>Model</th><th>Channels</th><th>LEDs per test</th></tr></thead><tbody>{model_rows}</tbody></table>
        <p class="small" style="margin-top:2.5mm">All models share the specifications above; only the number of channels differs.</p>
      </div>
      <div class="small">
        <h2>Outputs</h2>
        <p><b>CIE 1931 xy / CIE 1976 u′v′:</b> the LED's color point, for color limits and binning.</p>
        <p><b>Dominant wavelength:</b> the hue of colored LEDs, in nanometres.</p>
        <p><b>CCT:</b> how warm or cool a white LED looks, in kelvin.</p>
        <p><b>Hue and saturation:</b> position on a 360° color wheel (red near 0°, green near 120°, blue near 240°) and color purity, from 0% (white) to about 95–100% (solid color).</p>
        <p><b>Intensity:</b> relative brightness from 0 to 99999 for comparing LEDs; not an absolute photometric unit.</p>
      </div>
    </div>
    <h2>For repeatable readings</h2>
    <div class="small"><p>Keep the following the same from one test to the next: fiber position relative to the LED and offset from its optical center; the gap between the fiber or light guide and the LED; the fiber end, cut square at 90° and clean; whether the LED is steady or flashing; light from neighbouring LEDs and the room; and the light guide probe in use.</p></div>
  </div>
  <div class="foot"><span><b>HKS Vision</b> · Rev. December 2026 · Specifications subject to change</span><span>info@hksvision.com · www.hksvision.com</span></div>
</section>
</body></html>
'''
    print_pdf(html, DATASHEET)


build_datasheet()


# ── Product catalogue (A4 PDF for customers; printed by headless Chrome) ────
CATALOGUE = "catalogue/hks-vision-product-catalogue.pdf"

CATALOGUE_CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
:root { --ink: #0b0b0d; --accent: #1847D4; --muted: #5b6070; --line: #e3e5ec; --soft: #f4f6fb; }
body { font-family: 'DM Sans', 'Helvetica Neue', Helvetica, Arial, sans-serif; color: var(--ink); font-size: 9.4pt; line-height: 1.5; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1, h2, h3, .display { font-family: 'Space Grotesk', 'Helvetica Neue', Helvetica, Arial, sans-serif; letter-spacing: -0.02em; }
.mono { font-family: 'DM Mono', Menlo, monospace; letter-spacing: 0.12em; text-transform: uppercase; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; background: #fff; }
.page:last-child { page-break-after: auto; }
.dark { background: #08080a; color: #fff; }

/* running header / footer on inner pages */
.head { display: flex; justify-content: space-between; align-items: center; padding: 10mm 16mm 0; }
.head img { height: 11mm; }
.head .mono { font-size: 7pt; color: var(--muted); }
.foot { position: absolute; left: 16mm; right: 16mm; bottom: 9mm; display: flex; justify-content: space-between; font-size: 7.2pt; color: var(--muted); border-top: 0.25mm solid var(--line); padding-top: 3mm; }
.foot b { color: var(--accent); font-weight: 600; }
.body { padding: 7mm 16mm 0; }

.eyebrow { font-size: 7.6pt; color: var(--accent); font-weight: 500; }
.title { font-size: 28pt; line-height: 1.02; margin: 2mm 0 1.5mm; font-weight: 600; }
.model { font-size: 8.2pt; color: var(--muted); }
.lead { font-size: 10.4pt; line-height: 1.55; color: #24262d; }
h2 { font-size: 12.5pt; font-weight: 600; margin: 6mm 0 2.6mm; padding-bottom: 1.6mm; border-bottom: 0.5mm solid var(--accent); }
h3 { font-size: 10pt; font-weight: 600; margin-bottom: 1mm; }

.hero { display: grid; grid-template-columns: 1.1fr 1fr; gap: 8mm; margin-top: 6mm; align-items: center; }
.photo { background: #fff; border: 0.3mm solid var(--line); border-radius: 2mm; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.photo img { width: 100%; height: 100%; object-fit: contain; display: block; }

.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 2.4mm; margin-top: 5mm; }
.stat { background: var(--soft); border: 0.3mm solid #dfe4f3; border-radius: 1.2mm; padding: 2.8mm 3.4mm; }
.stat b { display: block; font-family: 'Space Grotesk', sans-serif; font-size: 14.5pt; color: var(--accent); letter-spacing: -0.01em; font-weight: 600; }
.stat span { font-size: 6.8pt; color: var(--muted); }

ul.ticks { list-style: none; }
ul.ticks li { padding: 0 0 1.9mm 4.6mm; position: relative; break-inside: avoid; }
ul.ticks li::before { content: ""; position: absolute; left: 0; top: 1.75mm; width: 1.9mm; height: 1.9mm; background: var(--accent); }
.cols2 { columns: 2; column-gap: 8mm; }

table { width: 100%; border-collapse: collapse; }
th, td { text-align: left; vertical-align: top; padding: 1.2mm 2.4mm; border-bottom: 0.25mm solid var(--line); }
.specs th { width: 34%; font-weight: 600; background: #f7f7f9; color: #2b2d34; }
.grid-t thead th { background: var(--ink); color: #fff; font-family: 'DM Mono', Menlo, monospace; font-size: 6.8pt; letter-spacing: .1em; text-transform: uppercase; font-weight: 500; }
.specs.specs2 { table-layout: fixed; }
.specs.specs2 th { width: 17%; }
.specs.specs2 td { width: 33%; }
.specs.specs2 td + th { border-left: 0.6mm solid #fff; }
.models td:first-child, .models td:nth-child(2) { white-space: nowrap; }
.grid-t tbody th { font-weight: 600; background: #f7f7f9; width: 22%; }

.cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; }
.card { border: 0.3mm solid var(--line); border-top: 0.8mm solid var(--accent); padding: 3.4mm 3.6mm; border-radius: 0 0 1.2mm 1.2mm; }
.card p { font-size: 8.4pt; color: #3a3d46; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; }
.small { font-size: 8.6pt; color: #30333b; }
.small p + p { margin-top: 1.4mm; }
.cols2 p { break-inside: avoid; }
.leds { display: inline-flex; gap: 1.6mm; }
.leds i { width: 2.2mm; height: 2.2mm; border-radius: 50%; display: block; }
.leds i:nth-child(1) { background: #ff2a2a; box-shadow: 0 0 2mm #ff2a2a; }
.leds i:nth-child(2) { background: #20e060; box-shadow: 0 0 2mm #20e060; }
.leds i:nth-child(3) { background: #2a6bff; box-shadow: 0 0 2mm #2a6bff; }
.leds i:nth-child(4) { background: #fff; box-shadow: 0 0 2mm #fff; }

/* cover */
.cover { padding: 16mm; }
.cover .grid-bg { position: absolute; inset: 0; background-image: linear-gradient(rgba(255,255,255,.045) 0.3mm, transparent 0.3mm), linear-gradient(90deg, rgba(255,255,255,.045) 0.3mm, transparent 0.3mm); background-size: 15mm 15mm; }
.cover .glow { position: absolute; width: 170mm; height: 170mm; right: -60mm; top: 60mm; background: radial-gradient(circle, rgba(24,71,212,.55), rgba(24,71,212,0) 65%); }
.cover > * { position: relative; }
.cover .logo { height: 24mm; }
.cover .kicker { margin-top: 30mm; font-size: 8pt; color: #9db3ff; }
.cover h1 { font-size: 50pt; line-height: 0.98; font-weight: 600; margin-top: 4mm; }
.cover h1 em { font-style: normal; color: #4d7bff; }
.cover .sub { font-size: 12pt; color: #c9ccd6; max-width: 120mm; margin-top: 6mm; line-height: 1.5; }
.cover .shot { position: absolute; left: 16mm; right: 16mm; bottom: 30mm; height: 72mm; display: grid; grid-template-columns: 1.6fr 1fr 1fr 1fr; gap: 3mm; }
.cover .shot div { background: #fff; border-radius: 2mm; overflow: hidden; display: flex; align-items: center; justify-content: center; }
.cover .shot img { width: 100%; height: 100%; object-fit: contain; }
.cover .shot div:not(:first-child) img { padding: 1.5mm; }
.cover .bottom { position: absolute; left: 16mm; right: 16mm; bottom: 14mm; display: flex; justify-content: space-between; align-items: center; font-size: 8pt; color: #9aa0ad; }

/* LED channel configurations */
.cfgs { display: grid; grid-template-columns: repeat(6, 1fr); gap: 2.4mm; }
.cfg { border: 0.3mm solid var(--line); border-top: 0.8mm solid var(--accent); border-radius: 0 0 1.2mm 1.2mm; padding: 2.8mm 1.6mm 2.6mm; text-align: center; }
.cfg-n { font-family: 'Space Grotesk', sans-serif; font-size: 21pt; font-weight: 600; color: var(--accent); line-height: 1; }
.cfg-l { font-size: 6pt; color: var(--muted); margin-top: 0.8mm; }
.ports { display: grid; gap: 0.7mm; justify-content: center; align-content: center; height: 4mm; margin: 2.4mm 0 2.2mm; }
.ports span { display: block; width: 1.5mm; height: 1.5mm; border-radius: 50%; background: #0b0b0d; }
.cfg-m { font-size: 6.8pt; font-weight: 500; color: var(--ink); }

/* range overview */
.range { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.range .item { display: grid; grid-template-columns: 30mm 1fr; gap: 4mm; border: 0.3mm solid var(--line); border-radius: 1.5mm; padding: 3mm; align-items: center; }
.range .item .photo { height: 26mm; border: none; }
.range .item .num { font-size: 6.8pt; color: var(--accent); }
.range .item h3 { margin: 0.6mm 0 0.6mm; }
.range .item p { font-size: 8pt; color: var(--muted); line-height: 1.4; }
.creds { display: grid; grid-template-columns: repeat(4, 1fr); gap: 2.4mm; margin-top: 5mm; }
.creds div { background: var(--ink); color: #fff; border-radius: 1.2mm; padding: 3.2mm 3.4mm; }
.creds b { display: block; font-family: 'Space Grotesk', sans-serif; font-size: 12pt; font-weight: 600; }
.creds span { font-size: 6.6pt; color: #9aa0ad; }

/* product page band */
.band { display: flex; align-items: center; gap: 3mm; margin-bottom: 1mm; }
.band .n { background: var(--accent); color: #fff; font-size: 7pt; padding: 0.8mm 2mm; border-radius: 0.8mm; }

/* back page */
.contact { position: absolute; left: 0; right: 0; bottom: 0; height: 128mm; padding: 14mm 16mm; }
.contact h2 { color: #fff; border: none; font-size: 26pt; line-height: 1.05; margin: 3mm 0 4mm; padding: 0; }
.contact .lines { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; margin-top: 9mm; }
.contact .lines div { border-top: 0.4mm solid #2b2f3a; padding-top: 3mm; }
.contact .lines span { font-size: 6.8pt; color: #8a90a0; display: block; margin-bottom: 1mm; }
.contact .lines b { font-size: 11pt; font-family: 'Space Grotesk', sans-serif; font-weight: 500; }
.contact .legal { position: absolute; left: 16mm; right: 16mm; bottom: 10mm; font-size: 7pt; color: #6d7383; display: flex; justify-content: space-between; }
"""


def build_catalogue():
    chrome = find_chrome()
    if not chrome:
        print(f"skipped {CATALOGUE}: Google Chrome not found")
        return

    def uri(p):
        return (REPO / p).resolve().as_uri()

    logo, logo_white = uri("images/hks-vision-logo.png"), uri("images/hks-vision-logo-white.png")
    led_img = uri("images/hks-vision-hks-4p-led-analyser.jpg")
    c12, c20, hs = uri("images/cd12mp-cs-camera-front.jpg"), uri("images/cd20mp-camera-print.jpg"), uri("images/high-speed-camera.jpg")
    edition = "Edition December 2026"

    def head(section):
        return f'<div class="head"><img src="{logo}" alt="HKS Vision"><div class="mono">{section}</div></div>'

    def foot(page):
        return (f'<div class="foot"><span><b>HKS Vision</b> · Product Catalogue · {edition}</span>'
                f'<span>www.hksvision.com · info@hksvision.com · {page:02d}</span></div>')

    def spec_table(rows, cols=1):
        if cols == 1:
            return '<table class="specs">' + "".join(f"<tr><th>{k}</th><td>{v}</td></tr>" for k, v in rows) + "</table>"
        half = (len(rows) + 1) // 2
        pairs = zip(rows[:half], rows[half:] + [("", "")])
        return ('<table class="specs specs2">' + "".join(
            f"<tr><th>{a}</th><td>{b}</td><th>{c}</th><td>{d}</td></tr>" for (a, b), (c, d) in pairs) + "</table>")

    def cards(items):
        return '<div class="cards">' + "".join(f'<div class="card"><h3>{t}</h3><p>{d}</p></div>' for t, d in items) + "</div>"

    def product_page(page, num, section, name, model, desc, img, ratio, stats, highlights_title, highlights, specs_rows, extra="", spec_cols=1, photo_extra=""):
        stats_html = "".join(f'<div class="stat"><b>{v}</b><span class="mono">{k}</span></div>' for v, k in stats)
        return f'''
<section class="page">
  {head(section)}
  <div class="body">
    <div class="band"><span class="n mono">{num}</span><span class="eyebrow mono">{section}</span></div>
    <h1 class="title">{name}</h1>
    <div class="model mono">{model}</div>
    <div class="hero">
      <div class="photo" style="aspect-ratio:{ratio};position:relative"><img src="{img}" alt="{name}">{photo_extra}</div>
      <div><p class="lead">{desc}</p><div class="stats">{stats_html}</div></div>
    </div>
    <h2>{highlights_title}</h2>
    {cards(highlights) if isinstance(highlights, list) else highlights}
    {"<h2>Specifications</h2>" + spec_table(specs_rows, spec_cols) if specs_rows else ""}
    {extra}
  </div>
  {foot(page)}
</section>'''

    def config_tiles():
        tiles = []
        for m, n in LED_MODELS:
            cols = n if n <= 8 else n // 2
            tiles.append(f'<div class="cfg"><div class="cfg-n">{n}</div><div class="mono cfg-l">channels</div>'
                         f'<div class="ports" style="grid-template-columns:repeat({cols},1.5mm)">{"<span></span>" * n}</div>'
                         f'<div class="mono cfg-m">{m}</div></div>')
        return ('<p class="small" style="margin:-0.6mm 0 2.6mm">One fiber-optic channel per LED. Choose the model with at least as many '
                'channels as the LEDs you test at once; all six share the same specifications.</p>'
                '<div class="cfgs">' + "".join(tiles) + "</div>")

    led_features = ["USB-C and RS232 interfaces for any test system", "Measures LEDs from 380 to 760 nm",
                    "Wide brightness range: LEDs from 0 to 600 lm", "Good consistency between channels",
                    "Outputs CIE 1931 xy, CIE 1976 u′v′, dominant wavelength, RGB, hue, saturation and intensity",
                    "Correlated color temperature (CCT) output", "Parallel testing: all 20 channels in under 300 ms",
                    "USB bus power or 8–24 V external supply", "User calibration of xy, dominant wavelength and intensity",
                    "Free debugging tool and reference code", "Fits a range of light guide probes (not included)",
                    "Compact 92 × 54 × 30 mm housing"]
    model_use = {4: "Small boards, a few indicator LEDs", 6: "Small panels and modules", 8: "Control panels and keypads",
                 12: "HMI panels, LED bars, interior lighting", 16: "Dense boards, LED strips, panelised PCBs",
                 20: "Large arrays and high-volume lines"}
    model_rows = "".join(f"<tr><td><b>{m}</b></td><td>{n} channels</td><td>{model_use[n]}</td></tr>" for m, n in LED_MODELS)

    html = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<title>HKS Vision Product Catalogue</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=DM+Mono:wght@400;500&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600&display=block" rel="stylesheet">
<style>{CATALOGUE_CSS}</style></head>
<body>

<!-- 1 · Cover -->
<section class="page dark cover">
  <div class="grid-bg"></div><div class="glow"></div>
  <img class="logo" src="{logo_white}" alt="HKS Vision">
  <div class="kicker mono">Product Catalogue · {edition}</div>
  <h1>The Third Eye<br>of <em>Industry.</em></h1>
  <p class="sub">LED color analysers and industrial machine vision cameras for production testing, inspection and high-speed imaging. Designed in Italy.</p>
  <div class="shot">
    <div style="position:relative"><img src="{led_img}" alt="HKS Vision LED analyser">{print_channel_overlay(shown=False, compact=True)}</div>
    <div><img src="{c12}" alt="CD12MP-CS camera"></div>
    <div><img src="{c20}" alt="CD20MP-C camera"></div>
    <div><img src="{hs}" alt="HS1600 camera"></div>
  </div>
  <div class="bottom"><span class="mono">Designed in Italy</span><span class="mono">www.hksvision.com</span></div>
</section>

<!-- 2 · About + range -->
<section class="page">
  {head("About HKS Vision")}
  <div class="body">
    <div class="eyebrow mono">Designed in Italy · Professional Vision Systems</div>
    <h1 class="title">Instruments of precision</h1>
    <p class="lead" style="margin-top:4mm">HKS Vision builds instruments that see what human vision cannot: the exact coordinates of color, the brightness of every LED on a board and motion too fast for the eye. Our products are designed and engineered in Italy, combining precision machining with modern photonics and embedded systems engineering.</p>
    <p class="lead" style="margin-top:3mm">From LED luminaire factories to automotive paint lines, from pharmaceutical QC labs to broadcast studios, HKS Vision instruments work where color accuracy is not optional. We supply complete measurement solutions: hardware, software, calibration and support, from a single, accountable partner.</p>
    <div class="creds">
      <div><b>Designed in Italy</b><span class="mono">Engineering</span></div>
      <div><b>CIE xy ±0.01</b><span class="mono">Color accuracy</span></div>
      <div><b>IP65</b><span class="mono">Industrial grade</span></div>
      <div><b>ISO 9001</b><span class="mono">Compliant</span></div>
    </div>
    <h2>Product range</h2>
    <div class="range">
      <div class="item"><div class="photo"><img src="{led_img}" alt=""></div><div><div class="num mono">01 · Page 3</div><h3>LED Color Analyser</h3><p>Tests the color and brightness of LEDs through fiber optics. Six models with 4, 6, 8, 12, 16 or 20 channels.</p></div></div>
      <div class="item"><div class="photo"><img src="{c12}" alt=""></div><div><div class="num mono">02 · Page 5</div><h3>CD12MP-CS Camera</h3><p>12.3 MP industrial camera with C/CS mount and adjustable back focus, for color analysis and spectral measurement.</p></div></div>
      <div class="item"><div class="photo"><img src="{c20}" alt=""></div><div><div class="num mono">03 · Page 6</div><h3>CD20MP-C Camera</h3><p>Compact 20 MP color camera with Sony's 1-inch IMX183 sensor, bus powered over USB 3.0.</p></div></div>
      <div class="item"><div class="photo"><img src="{hs}" alt=""></div><div><div class="num mono">04 · Page 7</div><h3>HS1600 High-Speed Camera</h3><p>1,600 fps color camera with Sony's IMX426 global shutter sensor, over 10GigE.</p></div></div>
    </div>
    <h2>Values</h2>
    {cards([("Precision First", "Every component, every algorithm and every calibration is optimized for accuracy above all else."),
            ("Italian Craft", "Designed and engineered in Italy, with a heritage of precision engineering."),
            ("Full Spectrum", "From hardware to software to support, we provide complete measurement solutions.")])}
  </div>
  {foot(2)}
</section>

<!-- 3 · LED analyser -->
{product_page(3, "01", "LED Color Analyser", "LED Color Analyser", "HKS-4P · HKS-6P · HKS-8P · HKS-12P · HKS-16P · HKS-20P",
    "Tests the color and brightness of LEDs during production testing. Flexible 1 mm fiber-optic probes guide light from up to 20 LEDs to the analyser, which measures every channel in parallel and reports RGB, hue, saturation and intensity (HSI), dominant wavelength, CCT, CIE 1931 xy and CIE 1976 u′v′ over USB-C or RS232.",
    led_img, "4 / 3",
    [("6 models", "4, 6, 8, 12, 16 or 20 ch."), ("&lt; 300 ms", "20 channels"), ("xy ±0.01", "Color accuracy"), ("380–760 nm", "Wavelength")],
    "Choose your channel count", config_tiles(),
    [], extra=f'<h2>Features</h2><ul class="ticks cols2">{"".join(f"<li>{x}</li>" for x in led_features)}</ul>',
    photo_extra=print_channel_overlay())}

<!-- 4 · LED analyser specs -->
<section class="page">
  {head("LED Color Analyser · Specifications")}
  <div class="body">
    <h2 style="margin-top:2mm">Specifications</h2>
    {spec_table([("Models", "HKS-4P, HKS-6P, HKS-8P, HKS-12P, HKS-16P, HKS-20P"), ("Channels", "4, 6, 8, 12, 16 or 20, measured in parallel")] + LED_COMMON_SPECS)}
    <h2>Models</h2>
    <table class="grid-t models"><thead><tr><th>Model</th><th>Channels (LEDs per test)</th><th>Typical use</th></tr></thead><tbody>{model_rows}</tbody></table>
    <p class="small" style="margin-top:2mm">All models share the specifications above; only the number of channels differs. Choose at least as many channels as the LEDs you check in one test cycle.</p>
    <h2>Outputs</h2>
    <div class="small cols2">
      <p><b>CIE 1931 xy / CIE 1976 u′v′:</b> the LED's color point, for color limits and binning.</p>
      <p><b>Dominant wavelength:</b> the hue of colored LEDs, in nanometres.</p>
      <p><b>CCT:</b> how warm or cool a white LED looks, in kelvin.</p>
      <p><b>Hue and saturation:</b> position on a 360° color wheel and color purity, from 0% (white) to about 95–100% (solid color).</p>
      <p><b>Intensity:</b> relative brightness from 0 to 99999 for comparing LEDs; not an absolute photometric unit.</p>
    </div>
  </div>
  {foot(4)}
</section>

<!-- 5 · CD12MP-CS -->
{product_page(5, "02", "Industrial Camera", "CD12MP-CS Industrial Camera", "HKS-CD12MP-CS",
    CAM_DESC, c12, "625 / 665",
    [("12.3 MP", "Resolution"), ("C / CS", "Lens mount"), ("450–650 nm", "Optical range"), ("RAW12", "Up to 12-bit output")],
    "Highlights",
    [("12.3 MP", "High-resolution sensor for detailed inspection and color analysis."),
     ("C/CS Mount", "Versatile lens standard with adjustable back focus from 12.5 to 22.4 mm."),
     ("RAW / RGB", "RAW12/10/8 and COMP8 formats, with RGB, HSI, wavelength, CCT and CIE xy data.")],
    CAM_SPECS)}

<!-- 6 · CD20MP-C -->
{product_page(6, "03", "Industrial Camera", "CD20MP-C Industrial Camera", "HKS-CD20MP-C",
    C20_DESC, c20, "1000 / 1061",
    [("20 MP", "5488 × 3672"), ("1″", "Sony IMX183"), ("USB 3.0", "Bus powered, &lt; 3 W"), ("128 MB", "Frame buffer")],
    "Highlights",
    [("20 MP, 1-inch sensor", "5488 × 3672 color images from Sony's IMX183 with 2.4 μm pixels."),
     ("Compact &amp; bus powered", "29 × 29 × 32.7 mm and about 75 g, powered over USB at under 3 W."),
     ("Open software support", "Works with Halcon, VisionPro, LabVIEW and OpenCV, in C/C++, C#, Python and Java.")],
    C20_SPECS, spec_cols=2)}

<!-- 7 · HS1600 -->
{product_page(7, "04", "High-Speed Camera", "HS1600 High-Speed Camera", "HKS-HS1600-10G",
    HS_DESC, hs, "814 / 764",
    [("1,600 fps", "Full resolution"), ("Global", "Shutter, Sony IMX426"), ("10GigE", "GigE Vision / GenICam"), ("C-Mount", "Lens mount")],
    "Typical use cases",
    [("High-speed motion analysis", "Slow down fast events to debug equipment and tune automation lines."),
     ("Pneumatics &amp; feeders", "Test pneumatic cylinder strokes and watch vibratory bowl feeders frame by frame."),
     ("Packaging inspection", "Inspect packaging machinery at speed, where color differentiation matters.")],
    HS_SPECS)}

<!-- 8 · Camera guide + contact -->
<section class="page">
  {head("Camera Selection Guide")}
  <div class="body">
    <h2 style="margin-top:2mm">Which camera is right for you?</h2>
    <table class="grid-t">
      <thead><tr><th></th><th>CD12MP-CS</th><th>CD20MP-C</th><th>HS1600</th></tr></thead>
      <tbody>
        <tr><th>Best for</th><td>Color analysis and spectral measurement</td><td>High-resolution inspection in a compact body</td><td>High-speed motion analysis</td></tr>
        <tr><th>Resolution</th><td>12.3 MP</td><td>20 MP (5488 × 3672)</td><td>0.5 MP (816 × 624)</td></tr>
        <tr><th>Sensor</th><td>12.3 MP color sensor</td><td>Sony IMX183, 1″, rolling shutter</td><td>Sony IMX426, 1/1.7″, global shutter</td></tr>
        <tr><th>Frame rate</th><td>On request</td><td>~19–19.5 fps at full resolution</td><td>Up to 1,594.75 fps at full resolution</td></tr>
        <tr><th>Output / interface</th><td>RAW12/10/8, COMP8; RGB, HSI, CCT, CIE xy</td><td>USB 3.0 (5 Gbps), bus powered</td><td>10GigE, GigE Vision / GenICam</td></tr>
        <tr><th>Lens mount</th><td>C/CS, adjustable back focus</td><td>C-Mount (CS optional)</td><td>C-Mount</td></tr>
      </tbody>
    </table>
    <p class="small" style="margin-top:2.5mm">Need help choosing? Tell us what you need to inspect or measure and we will recommend a camera and lens.</p>
    <h2>For a fast quote, tell us</h2>
    <ul class="ticks cols2 small">
      <li>The product and model you are interested in</li>
      <li>The quantity you need</li>
      <li>What you need to measure or inspect, and how fast</li>
      <li>How it connects to your test or vision system</li>
      <li>Your company and delivery country</li>
      <li>Any datasheets or samples you would like</li>
    </ul>
  </div>
  <div class="contact dark">
    <div class="eyebrow mono" style="color:#9db3ff">Request a quote</div>
    <h2>Let's talk about<br>your application.</h2>
    <p style="color:#c9ccd6;font-size:10.5pt;max-width:140mm">Send us your requirements for pricing, datasheets or a recommendation. We reply within one business day.</p>
    <div class="lines">
      <div><span class="mono">Email</span><b>info@hksvision.com</b></div>
      <div><span class="mono">Web</span><b>www.hksvision.com</b></div>
      <div><span class="mono">Contact form</span><b>hksvision.com/contact</b></div>
    </div>
    <div class="legal"><span>© 2026 HKS Vision · Designed in Italy</span><span>Specifications are subject to change without notice.</span></div>
  </div>
</section>
</body></html>
'''
    print_pdf(html, CATALOGUE)


build_catalogue()


# ── LED colour measurement guides ───────────────────────────────────────────
GUIDE_PUBLISHED = "2026-12-16"

# Short, self-contained answers: shown on each guide and marked up as FAQPage for search and AI assistants.
GUIDE_FAQS = {
    "what-is-an-led-color-analyzer.html": [
        ("What does an LED color analyzer measure?",
         "The color and brightness of individual LEDs, reported as CIE 1931 xy and CIE 1976 u′v′ chromaticity, dominant wavelength, correlated color temperature (CCT), RGB, and hue, saturation and intensity (HSI)."),
        ("What is the difference between an LED color analyzer and a spectrometer?",
         "A spectrometer records the full spectrum of one light source at a time and is mainly used in the lab, for example to measure color rendering (CRI). A multi-channel LED color analyzer measures the color and brightness of many LEDs in parallel through fiber-optic probes, which makes it faster and simpler for production testing. See <a href=\"led-analyzer-vs-spectrometer-vs-colorimeter.html\">LED analyzer vs spectrometer vs colorimeter</a>."),
        ("Where are LED color analyzers used?",
         "In electronics production test fixtures, LED luminaire and module manufacturing, automotive lighting, displays and backlit panels, and quality-control and R&amp;D labs."),
        ("How many channels does an LED color analyzer need?",
         "One channel, with its own fiber probe, for each LED that has to be measured in the same test cycle. The HKS Vision LED Color Analyzer is available with 4, 6, 8, 12, 16 or 20 channels."),
    ],
    "how-to-measure-led-color.html": [
        ("How do you measure the color of an LED?",
         "Drive the LED at its normal operating current, let it reach a stable temperature, collect its light with a fiber-optic probe held at a fixed distance and angle, and convert the reading to CIE values such as xy or u′v′, dominant wavelength or CCT. Then compare the result with a limit or a golden sample."),
        ("How do you measure LED color temperature (CCT)?",
         "Measure the LED's chromaticity, convert it to correlated color temperature, and report Duv as well, because two white LEDs with the same CCT can still look greenish or pinkish. CCT only applies to white light; colored LEDs are described by dominant wavelength."),
        ("Why do LED color readings change from one measurement to the next?",
         "The usual causes are changes in drive current or LED temperature, a probe that moves or tilts, ambient light, light leaking from neighbouring LEDs, and dirty or chipped fiber ends."),
        ("What tolerance should be used for LED color?",
         "Limits are normally written as Δu′v′, as MacAdam ellipse steps (SDCM), or as ΔE against a golden sample. Tolerances of 3 MacAdam steps or tighter are common where LEDs are seen side by side."),
    ],
    "led-color-metrics-explained.html": [
        ("What is the difference between CIE xy and u′v′?",
         "Both describe a color point without its brightness. CIE 1931 xy is used on LED datasheets and bin definitions; CIE 1976 u′v′ spaces colors more evenly as people see them, so it is preferred for tolerances such as Δu′v′."),
        ("What is Duv?",
         "The distance of a white light's color point from the blackbody (Planckian) curve. Positive Duv looks greenish and negative Duv looks pinkish. It is reported together with CCT."),
        ("What is dominant wavelength?",
         "The single wavelength whose hue matches a colored LED's color. It is found by drawing a line from the white point through the LED's color point to the edge of the CIE diagram, and is used for red, amber, green and blue LEDs."),
        ("Can CRI be measured on a production line?",
         "CRI and TM-30 need the full spectrum, so they are normally measured in the lab with a spectroradiometer. Production testing usually checks chromaticity, dominant wavelength, CCT and intensity on every LED."),
    ],
    "led-analyzer-vs-spectrometer-vs-colorimeter.html": [
        ("Is an LED analyzer a spectrometer?",
         "No. A spectrometer records the full spectrum of the light. Most production LED analyzers measure each channel's red, green and blue content with color sensors and calculate the color values from that, which lets them measure many LEDs in parallel. Technically they are multi-channel colorimeters built for LED testing."),
        ("Can an LED analyzer measure CRI?",
         "No. Color rendering (CRI and TM-30) needs the full spectrum, so it is measured with a spectrometer or spectroradiometer."),
        ("Which is best for production LED testing?",
         "A multi-channel LED analyzer, because it tests many LEDs in one short cycle and fits inside test fixtures. The HKS Vision LED Color Analyzer tests up to 20 LEDs in under 300 ms."),
        ("What is the difference between a spectrometer and a spectroradiometer?",
         "A spectroradiometer is a spectrometer that is calibrated to measure absolute quantities, such as irradiance or luminance, as well as the shape of the spectrum."),
        ("Can a colorimeter measure colored LEDs accurately?",
         "Yes, with care. Filter-based colorimeters, and the color sensors in LED analyzers, can read narrow-band colored LEDs less accurately than white light, because small mismatches between their filters and the CIE color-matching functions matter more. Calibrating against reference LEDs of the same color removes most of that error."),
    ],
}


def guide_page(slug, title, mdesc, keywords, h1, intro, body):
    url = page_url(slug)
    article = {
        "@type": "TechArticle", "@id": url + "#article", "headline": plain(h1), "description": mdesc,
        "url": url, "mainEntityOfPage": url, "inLanguage": "en",
        "image": SITE + "images/hks-vision-hks-4p-led-analyser.jpg",
        "datePublished": GUIDE_PUBLISHED, "dateModified": LASTMOD,
        "author": {"@type": "Organization", "@id": ORG_ID, "name": "HKS Vision", "url": SITE},
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": "HKS Vision", "url": SITE,
                      "logo": {"@type": "ImageObject", "url": SITE + "images/hks-vision-logo.png"}},
    }
    more = "\n".join(f'                            <li><a href="{g}">{t}</a></li>'
                     for g, t, _ in GUIDES if g != slug)
    faqs = GUIDE_FAQS.get(slug, [])
    nodes = [article]
    if faqs:
        nodes.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in faqs]})
    faq_block = "\n" + faq_html(faqs) if faqs else ""
    ld = jsonld(*nodes, breadcrumb(("Home", ""), ("Guides", "guides.html"), (plain(h1), slug)))
    write(slug, head(title, mdesc, keywords, slug, og_type="article", ld=ld) + nav("Guides") + f'''
    <main class="page">
        <div class="section">
            <nav class="breadcrumb" aria-label="Breadcrumb">
                <a href="index.html">Home</a><span aria-hidden="true">/</span><a href="guides.html">Guides</a><span aria-hidden="true">/</span><span aria-current="page">{h1}</span>
            </nav>

            <header class="section-header">
                <div class="label">Guide</div>
                <h1 class="section-title">{h1}</h1>
                <p class="section-intro">{intro}</p>
                <p class="guide-meta label-dim">HKS Vision · Updated 16 December 2026</p>
            </header>

            <div class="guide-layout">
                <article class="prose">
{body}
                </article>

                <aside class="guide-aside" aria-label="Related">
                    <div class="aside-card">
                        <img src="images/hks-vision-hks-4p-led-analyser.jpg" alt="HKS Vision 4-channel LED analyser, model HKS-4P" width="1400" height="1050" loading="lazy" decoding="async">
                        <div class="aside-title">HKS Vision LED Color Analyzer</div>
                        <p class="aside-text">Multi-channel LED colour analyser: up to 20 fiber-optic channels, CIE xy, u′v′, dominant wavelength, CCT, RGB and HSI over USB-C or RS232.</p>
                        <a class="btn-primary" href="led-color-analyzer.html">View Product {ARROW}</a>
                    </div>
                    <div class="aside-card">
                        <div class="aside-title">More guides</div>
                        <ul class="aside-links">
{more}
                        </ul>
                    </div>
                </aside>
            </div>
{faq_block}        </div>

{CTA_BAND}    </main>

''' + FOOTER)


guide_page(
    "what-is-an-led-color-analyzer.html",
    "What Is an LED Color Analyzer? A Practical Guide | HKS Vision",
    "What an LED color analyzer (LED colour analyser) is, how it measures LED color, what it reports, where it is used and how to choose one.",
    "what is an LED color analyzer, LED colour analyser, LED analyser, LED analyzer, LED color tester, LED color measurement, fiber optic LED analyzer",
    "What Is an LED Color Analyzer?",
    "How LED color analyzers work, what they measure, where they are used and what to look for when choosing one.",
    '''                    <p>An <strong>LED color analyzer</strong> (spelled <em>LED colour analyser</em> in British English, and often shortened to <em>LED analyser</em>) is an instrument that measures the color, and usually the brightness, of light from individual LEDs. It reports the result as standard colorimetric values, such as CIE chromaticity coordinates and correlated color temperature, so a manufacturer can tell objectively whether each LED is the right color.</p>

                    <h2>Why LED color has to be measured</h2>
                    <p>Two LEDs with the same part number are rarely identical. Small differences in the semiconductor and, for white LEDs, in the phosphor coating mean that LEDs leave the factory with a spread of colors. LED makers sort them into <em>bins</em>, but each bin still has a tolerance, and the color also shifts with drive current and temperature.</p>
                    <p>The eye is good at noticing two LEDs that look different side by side, and poor at judging whether a single LED is within specification. A greenish white LED in a luminaire, a wrong-color indicator on a control panel or a mismatched segment in a light strip is obvious to a customer, but hard to catch reliably by eye on a production line. An LED color analyzer replaces that judgement with a number and a pass/fail limit.</p>

                    <h2>How an LED color analyzer works</h2>
                    <ol>
                        <li><strong>Light collection.</strong> A probe, usually an optical fiber, is positioned over each LED to pick up its light while excluding light from neighbouring LEDs and the room. Multi-channel analyzers have several fibers, so many LEDs on one board can be measured at once.</li>
                        <li><strong>Sensing.</strong> Production LED analyzers usually measure each channel's red, green and blue content with color sensors, which is fast and compact enough to measure many channels in parallel. Laboratory spectrometers instead spread the light into its full spectrum with a diffraction grating, which is slower but needed for metrics such as color rendering.</li>
                        <li><strong>Calculation.</strong> The readings are converted to CIE XYZ tristimulus values, and from those to chromaticity coordinates (x, y and u′, v′), dominant wavelength, correlated color temperature, and hue, saturation and intensity (HSI).</li>
                        <li><strong>Decision.</strong> Results are compared with limits or with a golden sample, and the analyzer or its software reports pass or fail to the operator or the test system.</li>
                    </ol>

                    <h2>What an LED color analyzer measures</h2>
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col">Measurement</th><th scope="col">What it describes</th><th scope="col">Typical use</th></tr></thead>
                            <tbody>
                                <tr><td>CIE 1931 x, y</td><td>The LED's color point</td><td>Datasheets, binning, color limits</td></tr>
                                <tr><td>CIE 1976 u′, v′</td><td>The color point in a more uniform color space</td><td>Color-consistency limits (Δu′v′)</td></tr>
                                <tr><td>CCT (K)</td><td>How warm or cool white light looks</td><td>White LEDs and luminaires</td></tr>
                                <tr><td>Duv</td><td>Distance above or below the blackbody curve</td><td>Green or pink tint in white LEDs</td></tr>
                                <tr><td>Dominant wavelength (nm)</td><td>The hue of a colored LED</td><td>Red, amber, green and blue LEDs</td></tr>
                                <tr><td>Hue and saturation</td><td>Position on the color wheel, and color purity</td><td>Telling LED colors apart quickly</td></tr>
                                <tr><td>Intensity</td><td>How bright the LED is</td><td>Missing, dim or wrongly driven LEDs</td></tr>
                                <tr><td>CRI, TM-30 Rf/Rg</td><td>How well white light renders colors</td><td>Lighting quality</td></tr>
                                <tr><td>ΔE</td><td>Difference from a reference color</td><td>Matching a golden sample</td></tr>
                            </tbody>
                        </table>
                    </div>
                    <p>Each of these is explained in <a href="led-color-metrics-explained.html">LED color metrics explained</a>.</p>

                    <h2>Types of LED color measurement instruments</h2>
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col">Instrument</th><th scope="col">Best for</th><th scope="col">Trade-off</th></tr></thead>
                            <tbody>
                                <tr><td>Multi-channel fiber-optic LED analyzer</td><td>Testing the color and brightness of many individual LEDs in parallel, in production</td><td>Brightness is relative, for comparing LEDs; not a lab photometer</td></tr>
                                <tr><td>Spectroradiometer or spectrometer</td><td>Laboratory characterisation at the highest accuracy</td><td>Usually one point at a time; slower and more expensive</td></tr>
                                <tr><td>Integrating sphere system</td><td>Total luminous flux and color of a whole LED or lamp</td><td>Bulky; the light source must be placed in or at the sphere</td></tr>
                                                                <tr><td>Imaging colorimeter or color camera</td><td>Uniformity across a display, or many LEDs in one image</td><td>Needs careful calibration; less spectral accuracy</td></tr>
                            </tbody>
                        </table>
                    </div>
                    <p>For a side-by-side comparison, see <a href="led-analyzer-vs-spectrometer-vs-colorimeter.html">LED analyzer vs spectrometer vs colorimeter</a>.</p>

                    <h2>Where LED color analyzers are used</h2>
                    <ul>
                        <li><strong>LED luminaire and module manufacturing</strong>, to confirm color point and CCT before products ship.</li>
                        <li><strong>Electronics assembly</strong>, where fiber probes in a test fixture check that indicator and backlight LEDs on a circuit board are fitted, working and the right color.</li>
                        <li><strong>Automotive lighting</strong>, where interior, dashboard and signal lights have to match across a vehicle.</li>
                        <li><strong>Displays and backlit panels</strong>, such as keypads, appliance controls and signage.</li>
                        <li><strong>Quality control and R&amp;D labs</strong>, for incoming inspection of LED batches and characterisation of new designs.</li>
                    </ul>

                    <h2>How to choose an LED color analyzer</h2>
                    <ul>
                        <li><strong>Production or laboratory.</strong> For pass/fail testing of many LEDs, a multi-channel analyzer is faster and simpler; for full spectra and color rendering, use a spectrometer.</li>
                        <li><strong>Number of channels.</strong> Match the number of fiber probes to the LEDs you need to test in one cycle.</li>
                        <li><strong>Accuracy and repeatability.</strong> In production, repeatability and consistency between channels matter most, because limits are usually set against known-good LEDs.</li>
                        <li><strong>Speed.</strong> Measurement time adds directly to cycle time on a production line.</li>
                        <li><strong>Outputs.</strong> Check that it reports what your specifications use: xy or u′v′, dominant wavelength, CCT, hue and saturation, intensity.</li>
                        <li><strong>Integration.</strong> Standard interfaces such as USB and RS232, plus example code, make it easier to add to an existing test system.</li>
                        <li><strong>Calibration.</strong> Being able to calibrate against your own reference LEDs keeps readings consistent between fixtures and over time.</li>
                    </ul>

                    <h2>The HKS Vision LED Color Analyzer</h2>
                    <p>The <a href="led-color-analyzer.html">HKS Vision LED Color Analyzer</a> is a multi-channel LED colour analyser available with 4, 6, 8, 12, 16 or 20 fiber-optic channels (models HKS-4P, HKS-6P, HKS-8P, HKS-12P, HKS-16P and HKS-20P). It reports CIE 1931 xy (±0.01), CIE 1976 u′v′, dominant wavelength, CCT, RGB and HSI for every LED, tests 20 channels in parallel in under 300 ms, and connects over USB-C or RS232. <a href="contact.html">Contact us</a> for a datasheet or a quotation.</p>''')


guide_page(
    "how-to-measure-led-color.html",
    "How to Measure LED Color and CCT | HKS Vision Guide",
    "How to measure LED color and color temperature (CCT) accurately: choosing an instrument, controlling test conditions, setting tolerances and avoiding common mistakes.",
    "how to measure LED color, LED color measurement, measure LED CCT, LED color temperature measurement, LED color testing, LED colour analyser, LED binning",
    "How to Measure LED Color and CCT",
    "A practical guide to repeatable LED color measurement in the lab and on the production line: instruments, test conditions, tolerances and common mistakes.",
    '''                    <p>Measuring LED color is simple in principle: collect the light, convert it to standard CIE values and compare the result with a limit. In practice the result depends as much on how the LED is driven and how its light is collected as on the instrument. These are the steps that make LED color measurements repeatable.</p>

                    <h2>1. Decide what you need to measure</h2>
                    <ul>
                        <li><strong>White LEDs:</strong> chromaticity (x, y or u′, v′), CCT and Duv, plus CRI or TM-30 Rf/Rg where light quality matters.</li>
                        <li><strong>Colored LEDs</strong> (red, amber, green, blue): chromaticity and dominant wavelength. CCT does not apply to saturated colors.</li>
                        <li><strong>Indicator and backlight LEDs on circuit boards:</strong> usually a color check plus relative intensity, to catch wrong, missing, reversed or dim parts.</li>
                    </ul>

                    <h2>2. Choose the instrument</h2>
                    <p>For one LED at a time in a lab, a spectrometer or spectroradiometer gives the most detail, including full spectra and color rendering. For many LEDs on a production line, a multi-channel fiber-optic <a href="what-is-an-led-color-analyzer.html">LED color analyzer</a> measures them all in one cycle. For the total light output of a lamp, use an integrating sphere.</p>

                    <h2>3. Control the test conditions</h2>
                    <ul>
                        <li><strong>Drive current.</strong> LED color and brightness change with current. Measure at the current the LED runs at in the finished product, from a stable supply.</li>
                        <li><strong>Temperature.</strong> As the LED junction warms up, its output drops and its color shifts. Measure at a fixed time after switch-on, or wait until readings are stable, and do the same every time.</li>
                        <li><strong>Probe position.</strong> Keep the fiber centred on the LED's optical axis, at a fixed gap and angle. Many white LEDs look slightly yellower at wide angles, and brightness drops quickly off-centre, so a probe that moves will read differently.</li>
                        <li><strong>Fiber condition.</strong> Cut fiber ends square at 90° and keep them clean; a chipped or dirty end loses light.</li>
                        <li><strong>Steady or flashing.</strong> Measure LEDs in the state they will be checked in, and make sure flashing or dimmed (PWM) LEDs are on for the whole measurement.</li>
                        <li><strong>Ambient light.</strong> Shield the probe or the fixture so room lighting doesn't add to the reading, and check the reading with the LEDs switched off.</li>
                        <li><strong>Neighbouring LEDs.</strong> On densely populated boards, make sure each probe sees only its own LED.</li>
                    </ul>

                    <h2>4. Measure CCT correctly</h2>
                    <p>Correlated color temperature is the temperature of the blackbody (Planckian) radiator whose color is closest to the LED's. It only makes sense for light close to white, so report it together with <strong>Duv</strong>, the distance from the blackbody curve: two LEDs with the same CCT can look clearly different if one is greener (positive Duv) and the other pinker (negative Duv). ANSI C78.377 defines the nominal CCT categories used for white LEDs, such as 2700K, 3000K, 3500K, 4000K, 5000K and 6500K.</p>

                    <h2>5. Set limits that match what people see</h2>
                    <p>LED color limits are usually written in one of three ways:</p>
                    <ul>
                        <li><strong>Δu′v′</strong>, the straight-line distance between two color points on the CIE 1976 diagram.</li>
                        <li><strong>MacAdam ellipse steps (SDCM)</strong>. Tolerances of 3 steps or tighter are common where LEDs are seen side by side.</li>
                        <li><strong>ΔE</strong> against a golden sample, which is convenient when matching a reference part.</li>
                    </ul>
                    <p>The <a href="led-color-metrics-explained.html">LED color metrics guide</a> explains each of these.</p>

                    <h2>6. Verify and keep records</h2>
                    <p>Calibrate the analyzer against known-good reference LEDs, check the setup with a golden sample at the start of each shift, and save every result. Trends in color point or intensity often reveal a change in LED batch, soldering or drive circuit before parts start to fail.</p>

                    <h2>Common mistakes</h2>
                    <ul>
                        <li>Measuring before the LED has reached a stable temperature.</li>
                        <li>Accepting white LEDs on CCT alone, without a Duv or Δu′v′ limit.</li>
                        <li>Quoting CCT for colored LEDs instead of dominant wavelength.</li>
                        <li>Letting the probe distance or angle vary from part to part.</li>
                        <li>Ignoring ambient light or light leaking from neighbouring LEDs.</li>
                        <li>Comparing results from instruments that use different color spaces without converting them first.</li>
                    </ul>

                    <h2>Measuring LED color with HKS Vision</h2>
                    <p>The <a href="led-color-analyzer.html">HKS Vision LED Color Analyzer</a> measures up to 20 LEDs in parallel through 1 mm fiber-optic probes, in under 300 ms, and reports CIE xy and u′v′, dominant wavelength, CCT, RGB and HSI over USB-C or RS232. It supports user calibration against your own reference LEDs.</p>''')


guide_page(
    "led-color-metrics-explained.html",
    "LED Color Metrics: CIE xy, u′v′, CCT, Duv, CRI, ΔE | HKS Vision",
    "What LED color measurements mean: CIE xy, u′v′, CCT, Duv, dominant wavelength, RGB and HSI, CRI, TM-30, ΔE and MacAdam ellipses, with formulas and when to use each.",
    "CIE 1931 xy, CIE 1976 u'v', CCT, Duv, dominant wavelength, LED hue saturation intensity, HSI, RGB, CRI, TM-30, delta E, MacAdam ellipse, SDCM, LED color metrics",
    "LED Color Metrics Explained",
    "What the numbers on an LED datasheet or analyzer report mean: chromaticity, color temperature, Duv, dominant wavelength, hue, saturation and intensity, color rendering and color difference.",
    '''                    <p>LED specifications and test reports use a handful of standard measures of color, most of them defined by the CIE (International Commission on Illumination). This guide explains what each one means and when to use it.</p>

                    <h2>CIE 1931 XYZ and xy chromaticity</h2>
                    <p>The CIE 1931 system describes any color with three <strong>tristimulus values</strong>, X, Y and Z, calculated by weighting the light's spectrum with three standard color-matching functions that model the average human eye. Y is the luminance, the brightness of the light.</p>
                    <p>Removing brightness leaves the <strong>chromaticity coordinates</strong>:</p>
                    <p class="formula">x = X / (X + Y + Z)&emsp;&emsp;y = Y / (X + Y + Z)</p>
                    <p>Every color can be plotted as a point (x, y) on the CIE 1931 chromaticity diagram. LED datasheets and bin definitions are most often given in x and y.</p>

                    <h2>CIE 1976 u′v′</h2>
                    <p>Equal distances on the xy diagram don't look equally different: the diagram is stretched in the green region. The CIE 1976 u′v′ diagram corrects much of this, so it is used for color tolerances. It is calculated from x and y:</p>
                    <p class="formula">u′ = 4x / (−2x + 12y + 3)&emsp;&emsp;v′ = 9y / (−2x + 12y + 3)</p>
                    <p>The difference between two colors is then given as <strong>Δu′v′</strong>, the straight-line distance between their two points.</p>

                    <h2>Correlated color temperature (CCT)</h2>
                    <p>A blackbody radiator changes color as it heats up, from red through orange and white to bluish white. Its colors trace a curve on the chromaticity diagram called the <strong>Planckian locus</strong>. The CCT of a white LED is the temperature, in kelvin, of the point on that curve closest to the LED's color, measured on the CIE 1960 uv diagram.</p>
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col">CCT</th><th scope="col">Appearance</th><th scope="col">Typical use</th></tr></thead>
                            <tbody>
                                <tr><td>2700–3000K</td><td>Warm white</td><td>Homes, hospitality</td></tr>
                                <tr><td>3500–4500K</td><td>Neutral white</td><td>Offices, retail</td></tr>
                                <tr><td>5000–6500K</td><td>Cool white, daylight</td><td>Industry, inspection, outdoor</td></tr>
                            </tbody>
                        </table>
                    </div>

                    <h2>Duv</h2>
                    <p>Many different colors share the same CCT, so CCT alone doesn't pin down a white LED's color. <strong>Duv</strong> is the distance from the Planckian locus: positive values lie above the curve and look greenish, negative values lie below it and look pinkish. White LEDs for general lighting are usually specified close to zero.</p>

                    <h2>Dominant wavelength and purity</h2>
                    <p>Colored LEDs are usually described by <strong>dominant wavelength</strong>. Draw a line from the white point through the LED's color point to the edge of the chromaticity diagram; the wavelength where it meets the edge is the dominant wavelength. It matches the hue the eye sees, which is why it is used for red, amber, green and blue LEDs rather than peak wavelength. <strong>Purity</strong> says how close the color is to that pure spectral color.</p>

                    <h2>RGB, hue, saturation and intensity (HSI)</h2>
                    <p>Production LED analyzers often describe color the way a color sensor sees it: as the light's <strong>red, green and blue (RGB)</strong> content. Those three values are easier to compare when converted to <strong>HSI</strong>:</p>
                    <ul>
                        <li><strong>Hue</strong> is the color's position on a 360° color wheel, in degrees: red is near 0°, green near 120° and blue near 240°. It is a quick way to tell a red LED from an amber or green one.</li>
                        <li><strong>Saturation</strong> is how pure the color is. White sits at the center of the wheel, at 0%; solid colors such as red, green and blue sit near the edge, at around 95–100%. The whiter an LED, the lower its saturation.</li>
                        <li><strong>Intensity</strong> is the LED's brightness as a relative number. It is ideal for spotting missing, dim or wrongly driven LEDs by comparison with known-good parts, but it is not an absolute photometric unit such as candela or lumen.</li>
                    </ul>
                    <p>Because HSI values are relative, limits are normally set by measuring a number of known-good LEDs of each color and recording their range.</p>

                    <h2>Color rendering: CRI and TM-30 (Rf, Rg)</h2>
                    <p>The <strong>Color Rendering Index (CRI, Ra)</strong> describes how naturally a white light shows the colors of objects compared with a reference source of the same CCT. Ra is the average score for eight pastel test colors, with 100 the maximum. None of the eight is a strong red, so specifications often also quote <strong>R9</strong>, the score for saturated red, which many LEDs render poorly.</p>
                    <p><strong>IES TM-30</strong> is a newer method based on 99 color samples. It gives a <strong>fidelity index, Rf</strong> (0–100, similar in meaning to CRI), and a <strong>gamut index, Rg</strong>: around 100 means colors look about as saturated as under the reference source, above 100 more saturated, below 100 more muted.</p>

                    <h2>Color difference: ΔE</h2>
                    <p><strong>ΔE</strong> expresses how different two colors look as a single number, usually in the CIELAB color space, where ΔE*ab is the distance between the two colors' L*, a* and b* values. Differences below about 1 are generally not visible. In LED testing, ΔE is a convenient way to compare each part with a golden sample.</p>

                    <h2>MacAdam ellipses and SDCM</h2>
                    <p>A <strong>MacAdam ellipse</strong> is the region around a color point within which people can't reliably see a difference. Its size is given in steps, also called <strong>SDCM</strong> (standard deviation of color matching). Colors within a 1-step ellipse are practically indistinguishable, and LED makers commonly quote color consistency as 2-, 3- or 5-step: the smaller the number, the more closely the LEDs match.</p>

                    <h2>Which metric to use</h2>
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col">Question</th><th scope="col">Metric</th></tr></thead>
                            <tbody>
                                <tr><td>Is this white LED the right color?</td><td>x, y or u′, v′, with a Δu′v′ or MacAdam limit</td></tr>
                                <tr><td>How warm or cool is it?</td><td>CCT, together with Duv</td></tr>
                                <tr><td>Is this colored LED the right hue?</td><td>Dominant wavelength</td></tr>
                                <tr><td>Does it render colors well?</td><td>CRI (Ra and R9) or TM-30 Rf/Rg</td></tr>
                                <tr><td>Is this LED the right color, quickly?</td><td>Hue and saturation</td></tr>
                                <tr><td>Is it fitted and bright enough?</td><td>Relative intensity</td></tr>
                                <tr><td>Does it match the reference part?</td><td>ΔE or Δu′v′</td></tr>
                            </tbody>
                        </table>
                    </div>

                    <h2>Measuring these values</h2>
                    <p>Chromaticity, dominant wavelength, CCT and HSI can be measured quickly on every LED in production. Color rendering (CRI and TM-30) needs the full spectrum and is normally measured in the lab with a spectroradiometer. The <a href="led-color-analyzer.html">HKS Vision LED Color Analyzer</a> reports CIE 1931 xy, CIE 1976 u′v′, dominant wavelength, CCT, RGB and HSI for up to 20 LEDs at once. For test setup advice, see <a href="how-to-measure-led-color.html">how to measure LED color and CCT</a>.</p>''')


guide_page(
    "led-analyzer-vs-spectrometer-vs-colorimeter.html",
    "LED Analyzer vs Spectrometer vs Colorimeter | HKS Vision Guide",
    "LED analyzer, spectrometer or colorimeter? How the three instruments measure LED color, what each reports, and which to use for production testing or lab work.",
    "LED analyzer vs spectrometer, LED analyser vs spectrometer, LED colour analyser vs colorimeter, spectrometer vs colorimeter, LED color measurement instrument, LED tester, spectroradiometer",
    "LED Analyzer vs Spectrometer vs Colorimeter",
    "Three ways to measure LED color: how each instrument works, what it can and can't measure, and which one fits production testing or lab work.",
    '''                    <p><strong>Short answer:</strong> use a <strong>multi-channel LED analyzer</strong> (LED colour analyser) to check the color and brightness of many LEDs in production, a <strong>spectrometer</strong> or spectroradiometer when you need the full spectrum, color rendering (CRI, TM-30) or the highest laboratory accuracy, and a <strong>colorimeter</strong> for quick color and luminance readings of a single light source or display. Many manufacturers use all three: a spectrometer in the lab to set reference values, and LED analyzers on the line to test every part.</p>

                    <h2>The three instruments in brief</h2>
                    <ul>
                        <li><strong>LED analyzer.</strong> A fiber-optic probe sits over each LED and carries its light to a color sensor, one per channel. All channels are measured at the same time, and each LED's color and brightness are reported as chromaticity, dominant wavelength, CCT, hue, saturation and relative intensity. It is built to sit inside a test fixture and report pass or fail to the test system.</li>
                        <li><strong>Spectrometer.</strong> A diffraction grating spreads the light into its spectrum and a detector array records the intensity at every wavelength. Every color value can be calculated from the spectrum, including color rendering, peak wavelength and spectral width. A <em>spectroradiometer</em> is a spectrometer calibrated to give absolute values.</li>
                        <li><strong>Colorimeter.</strong> Three or more detectors behind filters that imitate the CIE color-matching functions measure the tristimulus values X, Y and Z directly. Colorimeters are fast and compact, but cannot calculate color rendering, and their accuracy depends on how closely the filters match the CIE functions. <em>Imaging colorimeters</em> use a camera to measure a whole display or many LEDs in one picture.</li>
                    </ul>
                    <p>Technically, most production LED analyzers are multi-channel colorimeters: they use color sensors rather than a spectrum, and add fiber probes, parallel channels and test-system interfaces for LED testing.</p>

                    <h2>Side-by-side comparison</h2>
                    <div class="table-wrap">
                        <table>
                            <thead><tr><th scope="col"></th><th scope="col">LED analyzer</th><th scope="col">Spectrometer</th><th scope="col">Colorimeter</th></tr></thead>
                            <tbody>
                                <tr><td>How it measures</td><td>Color sensor behind a fiber probe, one per LED</td><td>Full spectrum through a diffraction grating</td><td>Filtered detectors that imitate the CIE functions</td></tr>
                                <tr><td>LEDs per measurement</td><td>Many, in parallel (one per channel)</td><td>Usually one</td><td>Usually one; a whole display for imaging types</td></tr>
                                <tr><td>Speed</td><td>Fast: all channels at once</td><td>Slower: exposure time per point</td><td>Fast</td></tr>
                                <tr><td>Main outputs</td><td>xy, u′v′, dominant wavelength, CCT, HSI, relative intensity</td><td>Spectrum and every color metric</td><td>XYZ, xy, u′v′, CCT, luminance</td></tr>
                                <tr><td>Color rendering (CRI, TM-30)</td><td>No</td><td>Yes</td><td>No</td></tr>
                                <tr><td>Absolute brightness</td><td>No: relative intensity for comparing LEDs</td><td>Yes, when calibrated as a spectroradiometer</td><td>Luminance, when calibrated</td></tr>
                                <tr><td>Typical place</td><td>Production test fixtures and end-of-line test</td><td>Laboratory, R&amp;D, reference measurements</td><td>Display calibration, spot checks</td></tr>
                            </tbody>
                        </table>
                    </div>

                    <h2>When to use an LED analyzer</h2>
                    <ul>
                        <li>You need to test several LEDs on every board or product, within a short cycle time.</li>
                        <li>The question is pass or fail: is each LED fitted, lit, bright enough and the right color?</li>
                        <li>The instrument has to fit inside a test fixture and talk to a test system over USB or RS232.</li>
                    </ul>

                    <h2>When to use a spectrometer</h2>
                    <ul>
                        <li>You need the spectrum itself, peak wavelength or spectral width.</li>
                        <li>You need color rendering (CRI Ra and R9, or TM-30 Rf and Rg).</li>
                        <li>You are characterising a new LED or luminaire, setting reference values or checking a supplier's data.</li>
                    </ul>

                    <h2>When to use a colorimeter</h2>
                    <ul>
                        <li>You need quick color and luminance readings of one light source or display at a time.</li>
                        <li>You are calibrating or checking displays, where imaging colorimeters can measure the whole screen at once.</li>
                    </ul>

                    <h2>Using them together</h2>
                    <p>A common approach is to measure a set of known-good LEDs with a spectrometer in the lab, calibrate the LED analyzer to those reference values, and then let the analyzer test every LED on the line. This combines the spectrometer's accuracy with the analyzer's speed and channel count. <a href="how-to-measure-led-color.html">How to measure LED color and CCT</a> covers the test conditions that keep both consistent.</p>

                    <h2>LED analyzers from HKS Vision</h2>
                    <p>The <a href="led-color-analyzer.html">HKS Vision LED Color Analyzer</a> is a multi-channel LED analyser for production testing, available with 4, 6, 8, 12, 16 or 20 fiber-optic channels (HKS-4P to HKS-20P, see the <a href="led-color-analyzer.html#models-title">model comparison</a>). It measures all channels in parallel, 20 LEDs in under 300 ms, and reports CIE 1931 xy (±0.01), CIE 1976 u′v′, dominant wavelength, CCT, RGB and HSI over USB-C or RS232. Users can calibrate xy, dominant wavelength and intensity against their own reference LEDs.</p>
''')


# Guides hub
write("guides.html", head(
    "LED Color Measurement Guides | HKS Vision",
    "Practical guides to LED color measurement: what an LED color analyzer is, how it compares with a spectrometer or colorimeter, how to measure LED color and CCT, and what CIE xy, u′v′, CCT, Duv, CRI and ΔE mean.",
    "LED color measurement guide, LED colour analyser, LED color analyzer, measure LED CCT, CIE chromaticity, LED testing",
    "guides.html", ld=jsonld(
        {"@type": "CollectionPage", "@id": page_url("guides.html") + "#page", "name": "LED Color Measurement Guides",
         "url": page_url("guides.html"), "publisher": {"@id": ORG_ID},
         "hasPart": [{"@type": "TechArticle", "headline": t, "url": page_url(g)} for g, t, _ in GUIDES]},
        breadcrumb(("Home", ""), ("Guides", "guides.html")))) + nav("Guides") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">Guides</div>
                <h1 class="section-title">LED Color<br>Measurement Guides</h1>
                <p class="section-intro">Practical, vendor-neutral explanations of how LED color is measured and specified, from the team behind the HKS Vision LED Color Analyzer.</p>
            </header>
{guide_cards("            ")}
            <div class="product-actions guide-hub-actions">
                <a class="btn-primary" href="led-color-analyzer.html">LED Color Analyzer {ARROW}</a>
                <a class="btn-outline" href="contact.html">Request a Datasheet</a>
            </div>
        </div>

{CTA_BAND}    </main>

''' + FOOTER)


# ── 404 (Cloudflare Pages serves this with a 404 status for unknown URLs) ──────
write("404.html", head("Page Not Found | HKS Vision", "The page you were looking for does not exist.",
                       "", "404.html", robots="noindex, follow") + nav("") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">Error 404</div>
                <h1 class="section-title">Page not<br>found</h1>
                <p class="section-intro">The page you were looking for doesn't exist or has moved.</p>
            </header>
            <div class="product-actions">
                <a class="btn-primary" href="products.html">View Products {ARROW}</a>
                <a class="btn-outline" href="index.html">Home</a>
            </div>
        </div>
    </main>

''' + FOOTER)


# ── Sitemap (with image entries) ────────────────────────────────────────────
SITEMAP = [
    ("", "1.0", "weekly", ["images/hks-vision-hks-4p-led-analyser.jpg", "images/cd12mp-cs-camera.jpg",
                           "images/cd20mp-camera.jpg", "images/high-speed-camera.jpg"]),
    ("products.html", "0.9", "weekly", ["images/hks-vision-hks-4p-led-analyser.jpg", "images/cd12mp-cs-camera.jpg",
                                         "images/cd20mp-camera.jpg", "images/high-speed-camera.jpg"]),
    ("led-color-analyzer.html", "0.9", "monthly", ["images/hks-vision-hks-4p-led-analyser.jpg"]),
    ("4-channel-led-analyser.html", "0.8", "monthly", ["images/hks-vision-hks-4p-led-analyser.jpg"]),
    ("6-channel-led-analyser.html", "0.8", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("8-channel-led-analyser.html", "0.8", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("12-channel-led-analyser.html", "0.8", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("16-channel-led-analyser.html", "0.8", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("20-channel-led-analyser.html", "0.8", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("cd12mp-cs-camera.html", "0.9", "monthly", ["images/cd12mp-cs-camera.jpg"]),
    ("cd20mp-camera.html", "0.9", "monthly", ["images/cd20mp-camera.jpg"]),
    ("high-speed-camera.html", "0.9", "monthly", ["images/high-speed-camera.jpg"]),
    ("technology.html", "0.7", "monthly", []),
    ("guides.html", "0.7", "monthly", []),
    ("what-is-an-led-color-analyzer.html", "0.8", "monthly", ["images/hks-vision-hks-4p-led-analyser.jpg"]),
    ("how-to-measure-led-color.html", "0.8", "monthly", []),
    ("led-color-metrics-explained.html", "0.8", "monthly", []),
    ("led-analyzer-vs-spectrometer-vs-colorimeter.html", "0.8", "monthly", []),
    ("about.html", "0.6", "monthly", []),
    ("contact.html", "0.6", "yearly", []),
]
entries = []
SITEMAP.append((DATASHEET, "0.6", "monthly", []))
SITEMAP.append(("catalogue/hks-vision-product-catalogue.pdf", "0.6", "monthly", []))
for path, prio, freq, imgs in SITEMAP:
    img_xml = "".join(f"\n    <image:image><image:loc>{SITE}{i}</image:loc></image:image>" for i in imgs)
    entries.append(f"""  <url>
    <loc>{page_url(path)}</loc>
    <lastmod>{LASTMOD}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>{img_xml}
  </url>""")
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                 '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
                                 '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
                                 + "\n".join(entries) + "\n</urlset>\n", encoding="utf-8")
print("wrote sitemap.xml")


# ── llms.txt / llms-full.txt: plain-text summaries for AI assistants (llmstxt.org) ──
def md(s):
    return plain(s).replace("&amp;", "&")


ABOUT_LINE = plain(ORG["description"])
llms = [f"# HKS Vision", "", f"> {ABOUT_LINE}", "",
        "HKS Vision makes the HKS Vision LED Color Analyzer (also written LED colour analyser or LED analyser), "
        f"a multi-channel fiber-optic instrument for production LED testing, in six models: {MODEL_LIST} "
        f"({CHANNEL_OPTIONS} channels). It also makes industrial machine vision cameras. "
        "Contact: info@hksvision.com. Prices and datasheets are available on request.", "",
        "## Products", ""]
for name, model, path, desc, rows, faqs in LLM_PRODUCTS:
    llms.append(f"- [{name} ({model})]({page_url(path)}): {desc}")
llms += ["", "## LED analyser models", ""]
for model, n in LED_MODELS:
    llms.append(f"- [{model}, {n}-channel LED analyser]({page_url(model_slug(n))}): {md(MODEL_COPY[n][0])}")
llms += ["", "## Guides", ""]
for g, t, d in GUIDES:
    llms.append(f"- [{t}]({page_url(g)}): {md(d)}")
llms += ["", "## Documents", "",
         f"- [LED analyser datasheet (PDF)]({SITE}{DATASHEET}): specifications for all six models",
         f"- [Product catalogue (PDF)]({SITE}{CATALOGUE}): all HKS Vision products",
         "", "## Company", "",
         f"- [About HKS Vision]({page_url('about.html')}): who we are, designed in Italy",
         f"- [Technology]({page_url('technology.html')}): how the LED analyser measures color",
         f"- [Contact]({page_url('contact.html')}): quotes, datasheets and support; replies within one business day",
         "", "## Optional", "",
         f"- [Full product details]({SITE}llms-full.txt): every specification and FAQ in one file", ""]
(OUT / "llms.txt").write_text("\n".join(llms), encoding="utf-8")

full = [f"# HKS Vision: full product details", "", f"> {ABOUT_LINE}", "",
        f"Website: {SITE}  ", "Email: info@hksvision.com  ", "Prices: on request", ""]
for name, model, path, desc, rows, faqs in LLM_PRODUCTS:
    full += [f"## {name} ({model})", "", f"URL: {page_url(path)}", "", desc, "", "### Specifications", ""]
    full += [f"- {md(k)}: {md(v)}" for k, v in rows]
    if name == "LED Color Analyzer":
        full += ["", "### Models", ""]
        full += [f"- {m}: {n} channels, {page_url(model_slug(n))}. {md(MODEL_COPY[n][0])}" for m, n in LED_MODELS]
    full += ["", "### Questions and answers", ""]
    for q, a in faqs:
        full += [f"**{md(q)}**", md(a), ""]
full += ["## Guides", ""]
for g, t, d in GUIDES:
    full.append(f"- [{t}]({page_url(g)}): {md(d)}")
    for q, a in GUIDE_FAQS.get(g, []):
        full.append(f"  - {md(q)} {md(a)}")
full.append("")
(OUT / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")
print("wrote llms.txt, llms-full.txt")
