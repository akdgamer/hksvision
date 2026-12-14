# HKS Vision Website

This is the official website for HKS Vision's LED Color Analyzer product. The website is built using HTML and CSS, designed to be hosted on GitHub Pages.

## Project Structure

```
hksvision/
├── images/
│   ├── hks-vision-logo.png        (transparent logo, shown white on the dark theme)
│   ├── hks-vision-icon.png        (favicon)
│   ├── led-analyzer-product.jpeg
│   ├── cd12mp-cs-camera.png
│   ├── cd20mp-camera.jpg
│   └── high-speed-camera.png
├── index.html                     (home)
├── products.html
├── led-color-analyzer.html        (product detail)
├── cd12mp-cs-camera.html          (product detail)
├── cd20mp-camera.html             (product detail)
├── high-speed-camera.html         (product detail)
├── technology.html
├── about.html
├── contact.html                   (Formspree contact form)
├── styles.css                     (shared dark theme)
├── main.js                        (mobile menu + contact form)
└── README.md
```

Every page repeats the same nav and footer markup; when you change one, change it on all pages.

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