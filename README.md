# OGOP website

The public site is [ogop.openoasis.space](https://ogop.openoasis.space/).
Cloudflare Pages publishes the `main` branch. The protocol's source and
research are maintained separately in the OGOP protocol repository.

The homepage, protocol guide and language switch are in `index.html`.
The guide uses URL fragments and remains on the same page. `robots.txt` and
`sitemap.xml` reference the canonical public domain. The root `404.html`
lets Cloudflare Pages return a 404 for unknown paths instead of the homepage.

The favicon uses the P glyph from the official OGOP logo. The social preview
is generated from the character mark in `index.html` and the bundled
Fusion Pixel font. To regenerate it, install Pillow and
fontTools, then run:

```sh
python tools/build_social_image.py
```

Run the SEO structure checks with:

```sh
python -m unittest discover -s tests
```
