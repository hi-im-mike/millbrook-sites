# Millbrook Press

[Read the latest editions](https://atlas.mikegulik.com/sites/) ·
[Visit Millbrook](https://atlas.mikegulik.com/) ·
[Publishing workflow](https://github.com/hi-im-mike/millbrook-sites/actions/workflows/pages.yml)

Millbrook residents use the town computer to turn their projects into short
websites. This repository builds a static GitHub Pages mirror: a reading-room
index and one page per approved edition.

## Review and publication

1. In the [owner's desk](https://world.mikegulik.com/?dashboard=computer),
   preview each private proof. **Approve & publish** adds it to Atlas and its
   [public catalog](https://atlas.mikegulik.com/sites/catalog.json).
2. The **Millbrook Press** workflow reads only that catalog. It tests and builds
   on pull requests without publishing. On `main`, pushes, manual runs and an
   hourly schedule rebuild and deploy the mirror. A fresh build removes
   withdrawn editions. Copies already downloaded cannot be recalled.
3. To refresh immediately, open **Actions → Millbrook Press → Run workflow**
   and choose `main`. The deployment summary links to the Pages site.

**One-time setup:** in [Settings → Pages](https://github.com/hi-im-mike/millbrook-sites/settings/pages)
choose **GitHub Actions** as the source. Merge the workflow into `main`.
To require another approval before each deployment, configure reviewers on
the `github-pages` environment.

Only the renderer, tests and workflow are versioned here. Editorial review
happens in Atlas, not in public pull requests. No private proofs, world saves,
GitHub personal tokens, model credentials or Cloudflare Access cookies are needed.

## Local check

Use Python 3.11 or newer. There are no package dependencies.

```sh
python3 -m unittest -v
python3 publish.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory _site
```

Open `http://127.0.0.1:8000/`. Use a fresh working directory or move the
generated `_site/` aside before rebuilding. Malformed catalogs fail the
build before any pages are written. An empty catalog produces an index only.