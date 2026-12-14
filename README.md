# HKS Vision Website

The official website of HKS Vision: industrial cameras and LED color analyzers, made in Italy. Plain HTML, CSS and a little JavaScript, hosted on Cloudflare Pages.

## Project Structure

```
hksvision/
├── images/
│   ├── hks-vision-logo.png        (transparent logo, shown white on the dark theme)
│   ├── hks-vision-icon.png        (original icon artwork)
│   ├── favicon-48.png, icon-192.png, apple-touch-icon.png
│   ├── led-analyzer-product.jpeg
│   ├── cd12mp-cs-camera.jpg       (web-sized; cd12mp-cs-camera.png is the 5.5 MB original)
│   ├── cd20mp-camera.jpg
│   └── high-speed-camera.jpg      (high-speed-camera.png is the original)
├── index.html                     (home)
├── products.html
├── led-color-analyzer.html        (product detail)
├── cd12mp-cs-camera.html          (product detail)
├── cd20mp-camera.html             (product detail)
├── high-speed-camera.html         (product detail)
├── technology.html
├── about.html
├── contact.html                   (Formspree contact form)
├── 404.html                       (served for unknown URLs)
├── styles.css                     (shared dark theme)
├── main.js                        (mobile menu + contact form)
├── favicon.ico
├── sitemap.xml, robots.txt
├── _headers                       (Cloudflare Pages: caching and security headers)
└── README.md
```

Every page repeats the same nav and footer markup; when you change one, change it on all pages.

## Hosting and SEO

- Hosted on **Cloudflare Pages** (project `hksvision`), deployed automatically from `main`. DNS is on Cloudflare; the domain is registered at GoDaddy.
- Cloudflare serves pages without `.html` (`/products`), so internal links, canonical tags and the sitemap use those URLs. Assets use root-relative paths (`/images/...`).
- `styles.css` and `main.js` are linked with a `?v=<hash>` and cached for a year; change the hash in every page's `<head>` when you edit them.
- Each page has JSON-LD structured data: Organization and WebSite on the home page, Product and BreadcrumbList on product pages.

## Setup Instructions

1. Clone this repository:
```bash
git clone https://github.com/yourusername/hksvision.git
cd hksvision
```

2. Add the following images to the `images` directory:
- `hks-vision-logo-horizontal.png` - The horizontal logo
- `hks-vision-icon.png` - The favicon/icon
- `led-analyzer-product.jpg` - The product image

3. Deploy to GitHub Pages:
- Go to your repository settings
- Navigate to the "Pages" section
- Select the branch you want to deploy (usually `main`)
- Save the settings

The website will be available at `https://yourusername.github.io/hksvision/`

## Development

To run the website locally:
1. Open the project in your preferred code editor
2. Use a local development server (e.g., Live Server in VS Code)
3. Make your changes and test them locally
4. Commit and push changes to deploy to GitHub Pages

## Design

Dark "precision instrument" theme. Colors and fonts are CSS custom properties at the top of `styles.css`:
- Accent blue: `#1847D4`
- Fonts (Google Fonts): Space Grotesk (headings), DM Sans (body), DM Mono (labels and specs) 