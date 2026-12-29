# elizaolarean.com

A restoration of Eliza Olarean’s travel blog with offline reading and a static GitHub Pages edition. Start in Romanian at `/` or English at `/en/`. The original logo, photo collage, article images and text come from archived copies of the site. The layout and interactive features were rebuilt for modern browsers.

[Desktop preview](recovery/desktop.jpg) · [Phone preview](recovery/phone.jpg) · [Recovery notes](recovery/README.md) · [Source register](recovery/sources.csv)

<img src="recovery/desktop.jpg" alt="Restored Romanian homepage with the original Eliza Olarean logo and Mauritius feature" width="750">

## Read locally

From the extracted repository folder, run the following with Python 3.10 or later. The site needs no packages, account, database or network connection.

```sh
python3 build.py --serve
```

Open [the homepage](http://127.0.0.1:8000/), [all Romanian posts](http://127.0.0.1:8000/articole/) or [all English posts](http://127.0.0.1:8000/en/archive/). Use the search field to find destinations or words in the articles. Search ignores accents. The language button opens the corresponding article where one survives, otherwise it takes you to the other language’s homepage.

Press Ctrl+C to stop the local server. Use `--port 8080` if port 8000 is busy. Running `python3 build.py` alone writes static files to `dist/`. Serve this directory over HTTP so that folder links load their index pages.

## GitHub Pages

The same relative links work at the [GitHub Pages project path](https://barabasicsongor.github.io/elizaolarean.com/) and at the root of the custom domain. GitHub redirects the project URL to the domain configured by the owner in `CNAME`. Keep that file intact when rebuilding the site. [Settings → Pages](https://github.com/barabasicsongor/elizaolarean.com/settings/pages) uses **Deploy from a branch**, **main**, **/(root)**. Every push to main triggers publication.

Keep [the Jekyll exclusions](_config.yml) in place. **Never put a `.nojekyll` file in the repository root.** It would disable the exclusions that keep the source, tests and recovery files off the website. Repository visibility is independent of Pages. Anyone can read tracked files in a public repository, including files excluded from the website.

To update the site after editing the source, run these commands from the repository root.

```sh
python3 publish_pages.py --sync-main
git status --short
```

This rebuilds and checks the project export and copies only generated HTML into the working tree. Review the changes, stage the intended files and run `python3 publish_pages.py --check-main` before committing and pushing to main. This checks the staged files against the tested export and flags unexpected public paths. Review new files carefully. Keep any confidential material out of the repository.

For a local preview, run `python3 build.py --pages --serve` and open [the project homepage](http://127.0.0.1:8000/elizaolarean.com/). Use `python3 tests/check.py --pages` to validate the export and `python3 tests/browser.py --pages` for browser tests with Playwright and Chromium. Omit `--pages` on both commands to check the same pages at the domain root.

The separate `gh-pages` branch is inactive. Running `python3 publish_pages.py` prepares a standalone Git tree locally. The optional `--push` flag updates only that separate branch.

## Temporary gift

Both homepages show a gift on the first visit in a tab. Tap the box ten times or use Enter or Space. Escape skips the introduction. A refresh replays it. Once opened, the gift stays out of the way as you read and switch languages. The flag lives in session storage. Reduced motion skips the bounce, flying lid and confetti. Without JavaScript the blog opens directly.

To remove the welcome, set `GIFT_ENABLED = False` in [build.py](build.py), run `python3 publish_pages.py --sync-main` and stage the builder and both updated homepages. Check the proposed publication with `python3 publish_pages.py --check-main`, commit and push. The original blog does not require the gift files.

The temporary artwork and animation are new. The two gift layers are rendered locally from [the Blender model script](tools/gift_art.py) using Blender 4.3.2. They are already included in `static/`. To test the interaction, start the Pages preview described above and run `python3 tests/gift.py http://127.0.0.1:8000/elizaolarean.com/` in another terminal with Playwright and Chromium installed.

## What survived

| Publication year | Romanian bodies | English bodies | Additional excerpts |
| --- | ---: | ---: | ---: |
| 2016 | 0 | 2 | 0 |
| 2017 | 26 | 28 | 2 |
| 2018 | 13 | 9 | 1 |
| Total | 39 | 39 | 3 |

These counts treat each language edition as one post. Some early English pages include Romanian text too. The oldest recovered post dates to December 6, 2016 and the newest to July 14, 2018. Several photographic posts have very little writing. **Eight article images** survived at preview sizes, along with four site graphics. Most photos and videos remain missing. The site identifies incomplete posts and keeps the original media references for future recovery.

The Romanian featured stories match [January 18, 2018](https://web.archive.org/web/20180118051110/http://elizaolarean.com/). The main menus and later posts reflect [August 5, 2018](https://web.archive.org/web/20180805191254/http://elizaolarean.com/). The site has no live newsletter, contact form, tracking or social feeds. The generated pages ask search engines to skip indexing. Travel advice, prices and links are historical.

## Maintain the site

- Edit the dated records in [posts.json](content/posts.json), the menus and pages in [pages.json](content/pages.json), or the archived category links in [categories.json](content/categories.json). Article bodies contain curated HTML. Keep a record’s original source alongside any correction.
- Adjust typography and layouts in [style.css](static/style.css). Interactions live in [blog.js](static/blog.js). The [builder](build.py) renders every path, including the language variants, search pages and destination indexes.
- For additional photos, see the [media recovery instructions](recovery/README.md#restoring-more-photos). Run the build again after changes. Delete any obsolete generated route from the local output if you remove a source page.
- Check links, navigation reachability, media hashes and translation pairs with `python3 tests/check.py`. Run the optional browser tests with `python3 tests/browser.py` in an environment with the Python Playwright package and Chromium installed.

This is a personal archive. Content stays with its original rights holders. Review the photo rights, outbound links, historical contact details and third-party material before any public use.
