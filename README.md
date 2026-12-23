# Dr Cobus Moolman website

A static site for GitHub Pages. `docs/` is the published site and `build.py` generates its pages (Python standard library only).

    python build.py
    python -m http.server 8000 -d docs     # preview at http://localhost:8000

## Before launch

1. Fill in `DETAILS` and `SITE_URL` at the top of `build.py`, removing each key from `PLACEHOLDERS` as it becomes real.
2. Add the real headshot to `docs/assets/` (900 x 1100 px), update `PHOTO`, and remove `"photo"` from `PLACEHOLDERS`.
3. Ask Dr Moolman to check all medical text, the list of treatments and the research entry on the About page. Check the wording against the HPCSA advertising rules, then update `REVIEWED`.
4. Set `LIVE = True` and rebuild. It refuses while placeholders remain. Going live removes the draft bar and the `noindex` tag.

## Publish

Push to a public GitHub repository. Under Settings > Pages, choose "Deploy from a branch", then `main` and `/docs`.
For a custom domain, set it on the same page and keep the `docs/CNAME` file that GitHub adds.

After launch, add the site to Google Search Console and submit `sitemap.xml`, and create a Google Business Profile with exactly the same name, address and phone number.

## Credits

- Doctor photo (placeholder): https://unsplash.com/photos/3HIroMoyre8 and Table Mountain: https://unsplash.com/photos/OoW1DMDCV1Y (Unsplash licence)
- Font: Host Grotesk, loaded from Google Fonts
- The leg is original geometry from `tools/bones.py` (needs numpy, only to change the shapes)
