"""Generates the HKS Vision site pages, 404 page and sitemap.xml.

Every page shares the same <head>, nav and footer, so edit them here rather than in the
HTML files, then regenerate from the repository root:

    python3 tools/build_pages.py

Optional arguments: an output folder, then the folder holding styles.css and main.js
(both default to the repository root).
"""
import hashlib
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
LASTMOD = "2026-12-15"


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
                    "including 12 MP and 20 MP cameras and a 1,600 fps high-speed camera. Made in Italy."),
    "email": "info@hksvision.com",
    "address": {"@type": "PostalAddress", "addressCountry": "IT"},
    "contactPoint": [
        {"@type": "ContactPoint", "contactType": "sales", "email": "info@hksvision.com"},
        {"@type": "ContactPoint", "contactType": "technical support", "email": "support@hksvision.com"},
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


def head(title, desc, keywords, path, og_image="images/led-analyzer-product.jpeg", og_type="website",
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
             ("About", "about.html"), ("Contact", "contact.html")]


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
                <div class="made-in-italy">{FLAG}<span>Made in Italy</span></div>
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
                <a class="footer-link" href="contact.html">Contact</a>
            </div>
            <div>
                <div class="footer-col-title">Contact</div>
                <a class="footer-link" href="mailto:info@hksvision.com">info@hksvision.com</a>
                <a class="footer-link" href="mailto:support@hksvision.com">support@hksvision.com</a>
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

# Product data. Spec values follow the existing site's published specs.
LED_SPECS = [("Measurement", "CIE 1931/1976 chromaticity"), ("CCT Range", "1000K – 20000K"),
             ("Accuracy", "±0.1 ΔE*"), ("Wavelength", "380–780 nm"), ("Response Time", "&lt; 1 s"),
             ("Interface", "USB")]
CAM_SPECS = [("Resolution", "12.3 Megapixel"), ("Mount", "C/CS-Mount"),
             ("Lens Focus", "Adjustable back focus (12.5–22.4 mm)"), ("Optical Range", "450–650 nm"),
             ("Output Formats", "RAW12/10/8, COMP8"), ("Data Outputs", "RGB, HSI, Wavelength, CCT, CIE xy")]

LED_DESC = ("Professional spectral color measurement solution designed for LED luminaire manufacturers, "
            "quality control labs, and R&amp;D facilities. Delivers fast, accurate CIE color coordinates and photometric data.")
CAM_DESC = ("Professional 12.3 Megapixel industrial camera with adjustable back focus and versatile C/CS mount "
            "compatibility. Engineered for high-precision color analysis and spectral measurement.")

LED_VISUAL = '''<div class="product-visual">
                        <img src="images/led-analyzer-product.jpeg" alt="HKS Vision LED Color Analyzer for CIE color and CCT measurement" width="1280" height="882">
                        <div class="visual-leds" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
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
home = head("HKS Vision | Industrial Cameras & LED Color Analyzers, Made in Italy",
            "HKS Vision makes machine vision cameras and LED color analyzers in Italy: 12.3MP and 20MP industrial cameras, a 1,600 fps high-speed camera, and CIE color measurement.",
            "HKS Vision, HKSVision, industrial camera, machine vision camera, high-speed camera, 1600 fps camera, 20MP camera, LED color analyzer, color measurement, Made in Italy",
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
                    <span class="label">Made in Italy · Professional Vision Systems</span>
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
                <div class="hero-stat"><dt class="hero-stat-num">±0.1</dt><dd class="hero-stat-label">ΔE Precision</dd></div>
                <div class="hero-stat"><dt class="hero-stat-num">10GigE</dt><dd class="hero-stat-label">Connectivity</dd></div>
            </dl>

            <div class="hero-badge">
                {FLAG}
                <span class="made-in-italy">Made in Italy</span>
            </div>
        </section>

        <section class="product-strip" aria-label="Products">
            <div class="product-strip-inner">
                <a class="product-strip-item" href="led-color-analyzer.html">
                    <div>
                        <span class="label">01</span>
                        <span class="product-strip-name">LED Color Analyzer</span>
                        <span class="product-strip-tag">Spectral Measurement</span>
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
                <div class="feature-tile"><div class="feature-tile-title">Italian<br>Engineering</div><div class="feature-tile-desc">Crafted in Italy</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Precision<br>Optics</div><div class="feature-tile-desc">Sub-nanometer accuracy</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Industrial<br>Grade</div><div class="feature-tile-desc">IP65 certified</div></div>
                <div class="feature-tile"><div class="feature-tile-title">Global<br>Standards</div><div class="feature-tile-desc">ISO 9001 compliant</div></div>
            </div>
        </section>

{CTA_BAND}    </main>

''' + FOOTER
write("index.html", home)


# ── Products ────────────────────────────────────────────────────────────────
products = head("Machine Vision Cameras & LED Color Analyzers | HKS Vision",
                "HKS Vision products: the CD12MP-CS 12.3MP and CD20MP-C 20MP industrial cameras, the HS1600 1,600 fps high-speed camera, and the LED Color Analyzer.",
                "HKS Vision products, machine vision camera, industrial camera, high-speed camera, 1600 fps, 20MP camera, CD12MP-CS, LED color analyzer",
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
            </header>
            <div class="products-grid">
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
    1: '''<svg width="120" height="80" viewBox="0 0 120 80" fill="none" role="img" aria-label="Spectrum bands">
                            <rect x="0" y="20" width="16" height="40" fill="hsl(200,80%,40%)" opacity="0.8"/>
                            <rect x="22" y="20" width="16" height="40" fill="hsl(220,80%,48%)" opacity="0.8"/>
                            <rect x="44" y="20" width="16" height="40" fill="hsl(240,80%,56%)" opacity="0.8"/>
                            <rect x="66" y="20" width="16" height="40" fill="hsl(260,80%,64%)" opacity="0.8"/>
                            <rect x="88" y="20" width="16" height="40" fill="hsl(280,80%,72%)" opacity="0.8"/>
                            <line x1="0" y1="60" x2="110" y2="60" stroke="#444" stroke-width="1"/>
                            <text x="55" y="76" fill="#888" font-size="8" text-anchor="middle" font-family="monospace">SPECTRUM</text>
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
                            <text x="60" y="44" fill="var(--accent-light)" font-size="10" text-anchor="middle" font-family="monospace">ΔE ±0.1</text>
                            <rect x="10" y="30" width="16" height="20" fill="#1847D4" opacity="0.8"/>
                            <rect x="94" y="30" width="16" height="20" fill="#1847D4" opacity="0.6"/>
                            <line x1="26" y1="40" x2="30" y2="40" stroke="#444" stroke-width="1" stroke-dasharray="2,2"/>
                            <line x1="90" y1="40" x2="94" y2="40" stroke="#444" stroke-width="1" stroke-dasharray="2,2"/>
                        </svg>''',
}
STEPS = [
    ("01", "Light Capture &amp; Spectral Decomposition",
     "LED light enters the instrument through precision optics and is decomposed into its spectral components across the 380–780nm wavelength range using a diffraction grating array."),
    ("02", "Photodetector Array Measurement",
     "A high-sensitivity photodetector array simultaneously captures intensity values at each wavelength band, with sub-millisecond integration times enabling real-time measurement."),
    ("03", "Spectral Processing &amp; CIE Calculation",
     "Raw spectral data is processed through temperature-compensated algorithms to compute CIE 1931 XYZ tristimulus values, chromaticity coordinates (u&#39;v&#39;), CCT, CRI, and Rf/Rg."),
    ("04", "Output &amp; Reporting",
     "Calibrated results are output via USB in real time. The HKS Analyzer Suite provides live dashboards, pass/fail comparators, and exportable reports."),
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
PERF = [("Spectral Range", "380–780 nm", "±0.5 nm repeatability"), ("Color Accuracy", "±0.1 ΔE*", "CIE 1931 / 1976"),
        ("Response Time", "&lt; 1 s", "Real-time capable"), ("Temperature", "15°C – 35°C", "Compensated"),
        ("Calibration", "NIST Traceable", "Factory cert. included"), ("Software", "Windows 10/11", "SDK available")]
perf_html = "\n".join(f'''                    <div class="perf-cell">
                        <div class="spec-key">{k}</div>
                        <div class="perf-value">{v}</div>
                        <div class="perf-sub">{s}</div>
                    </div>''' for k, v, s in PERF)

technology = head("How LED Color Measurement Works | HKS Vision Technology",
                  "The science of seeing color: how HKS Vision instruments combine precision optics, spectral analysis and intelligent software for industrial color measurement.",
                  "spectral analysis, CIE 1931, chromaticity, CCT, CRI, LED color measurement, HKS Vision technology",
                  "technology.html", ld=jsonld(breadcrumb(("Home", ""), ("Technology", "technology.html")))) + nav("Technology") + f'''
    <main class="page">
        <div class="section">
            <header class="section-header">
                <div class="label">How It Works</div>
                <h1 class="section-title">The Science of<br>Seeing Color</h1>
                <p class="section-intro">HKS Vision instruments combine precision optics, spectral analysis, and intelligent software to deliver color measurement accuracy that industrial applications demand.</p>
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
             "HKS Vision is an Italian maker of industrial machine vision cameras, high-speed cameras and LED color analyzers: precision instruments, designed and built in Italy.",
             "HKS Vision, about, Italian engineering, color measurement company, machine vision, Made in Italy",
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
                    <div class="visual-caption">{FLAG}<span>Made in Italy</span></div>
                </div>

                <div class="about-text">
                    <p><strong>HKS Vision</strong> was founded with a single mission: to give industry the precision of a third eye. We build instruments that see what human vision cannot — the exact spectral composition of light, the precise coordinates of color, the infinitesimal differences that define quality.</p>
                    <p>Our products are designed and manufactured in Italy, drawing on a deep tradition of optical craftsmanship and engineering excellence. Each instrument combines <strong>traditional precision machining</strong> with modern photonics and embedded systems engineering.</p>
                    <p>From LED luminaire factories to automotive paint lines, from pharmaceutical QC labs to broadcast studios — HKS Vision instruments work where color accuracy is not optional. They work where <strong>precision is the product</strong>.</p>
                    <p>We are committed to giving our customers not just instruments, but complete measurement solutions: hardware, software, calibration, and support — all from a single, accountable partner.</p>
                </div>
            </div>

            <div class="values-grid">
{value_cards([
    (ICON_PRECISION, "Precision First", "Every component, every algorithm, every calibration is optimized for accuracy above all else."),
    (ICON_EYE, "Italian Craft", "Designed and built in Italy. Our heritage of precision manufacturing is embedded in our DNA."),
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
                        <div class="contact-item-label">Product Enquiries</div>
                        <div class="contact-item-value"><a href="mailto:info@hksvision.com">info@hksvision.com</a></div>
                    </div>
                    <div>
                        <div class="contact-item-label">Technical Support</div>
                        <div class="contact-item-value"><a href="mailto:support@hksvision.com">support@hksvision.com</a></div>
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


def detail_page(meta, model_no, name, model, desc, visual, spec_rows, highlights_label, highlights, cols,
                category, faqs):
    title, mdesc, keywords, path, image = meta
    url = page_url(path)
    product = {
        "@type": "Product", "@id": url + "#product", "name": f"HKS Vision {name}", "url": url,
        "brand": {"@type": "Brand", "name": "HKS Vision"}, "manufacturer": {"@id": ORG_ID},
        "model": model, "sku": model, "category": category, "image": SITE + image,
        "description": plain(desc), "countryOfOrigin": {"@type": "Country", "name": "Italy"},
        "additionalProperty": [{"@type": "PropertyValue", "name": plain(k), "value": plain(v)} for k, v in spec_rows],
    }
    ld = jsonld(product, breadcrumb(("Home", ""), ("Products", "products.html"), (name, path)))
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

{faq_html(faqs)}        </div>

{CTA_BAND}    </main>

''' + FOOTER


write("led-color-analyzer.html", detail_page(
    ("LED Color Analyzer for CIE Color & CCT Measurement | HKS Vision",
     "The HKS Vision LED Color Analyzer measures CIE 1931/1976 chromaticity, CCT from 1000K to 20000K and 380–780 nm spectra with ±0.1 ΔE* accuracy. Made in Italy.",
     "LED color analyzer, color measurement, spectral analysis, HKS Vision, color testing equipment, Made in Italy, industrial color sensor",
     "led-color-analyzer.html", "images/led-analyzer-product.jpeg"),
    "01", "LED Color Analyzer", "HKS-LCA SERIES", LED_DESC, LED_VISUAL.replace("\n                    ", "\n                "), LED_SPECS,
    "Features",
    [(ICON_CHIP, "High-Precision Sensors", "Industry-leading accuracy with advanced spectral sensors for precise color measurement across the entire visible spectrum."),
     (ICON_BOLT, "Real-Time Analysis", "Instant color analysis with sub-second response time, perfect for production environments and quality control."),
     (ICON_SCREEN, "Smart Software", "Intuitive interface with advanced analytics, data logging, and comprehensive reporting capabilities."),
     (ICON_NETWORK, "Industry Integration", "Seamless integration with existing systems through standard protocols and comprehensive API support.")],
    " cols-4", "LED color measurement instrument", [
        ("What does the HKS Vision LED Color Analyzer measure?",
         "CIE 1931 and CIE 1976 chromaticity coordinates and correlated color temperature (CCT) from 1000K to 20000K, across the 380–780 nm visible range."),
        ("How accurate is it?", "Color accuracy is ±0.1 ΔE*, with a response time under one second, so it can be used directly on production lines."),
        ("How does it connect to a PC?", "The analyzer connects over USB and outputs calibrated results in real time."),
        ("Who is it for?", "LED luminaire manufacturers, quality control labs and R&amp;D teams that need fast, repeatable color and photometric data."),
    ]))

write("cd12mp-cs-camera.html", detail_page(
    ("CD12MP-CS 12.3MP C/CS-Mount Industrial Camera | HKS Vision",
     "The HKS Vision CD12MP-CS: a 12.3MP industrial camera with C/CS mount and adjustable back focus, for high-precision color analysis and spectral measurement.",
     "HKS Vision CD12MP-CS, industrial camera, 12.3MP camera, C/CS mount camera, color analysis camera, spectral measurement, HKS Vision, Made in Italy",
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
    ("", "1.0", "weekly", ["images/led-analyzer-product.jpeg", "images/cd12mp-cs-camera.jpg",
                           "images/cd20mp-camera.jpg", "images/high-speed-camera.jpg"]),
    ("products.html", "0.9", "weekly", ["images/led-analyzer-product.jpeg", "images/cd12mp-cs-camera.jpg",
                                         "images/cd20mp-camera.jpg", "images/high-speed-camera.jpg"]),
    ("led-color-analyzer.html", "0.9", "monthly", ["images/led-analyzer-product.jpeg"]),
    ("cd12mp-cs-camera.html", "0.9", "monthly", ["images/cd12mp-cs-camera.jpg"]),
    ("cd20mp-camera.html", "0.9", "monthly", ["images/cd20mp-camera.jpg"]),
    ("high-speed-camera.html", "0.9", "monthly", ["images/high-speed-camera.jpg"]),
    ("technology.html", "0.7", "monthly", []),
    ("about.html", "0.6", "monthly", []),
    ("contact.html", "0.6", "yearly", []),
]
entries = []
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
