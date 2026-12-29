# elizaolarean.com

A restoration of Eliza Olarean’s travel blog with a private source repository, offline reading and a static GitHub Pages export. Start in Romanian at `/` or English at `/en/`. The original logo, photo collage, article images and text come from archived copies of the site. The layout and interactive features were rebuilt for modern browsers.

[Desktop preview](recovery/desktop.jpg) · [Phone preview](recovery/phone.jpg) · [Recovery notes](recovery/README.md) · [Source register](recovery/sources.csv)

<img src="recovery/desktop.jpg" alt="Restored Romanian homepage with the original Eliza Olarean logo and Mauritius feature" width="750">

## Read locally

From the extracted repository folder, run the following with Python 3.10 or later. The site needs no packages, account, database or network connection.

```sh
python3 build.py --serve
```

Open [the homepage](http://127.0.0.1:8000/), [all Romanian posts](http://127.0.0.1:8000/articole/) or [all English posts](http://127.0.0.1:8000/en/archive/). Use the search field to find destinations or words in the articles. Search ignores accents. The language button opens the corresponding article where one survives, otherwise it takes you to the other language’s homepage.

Press Ctrl+C to stop the local server. Use `--port 8080` if port 8000 is busy. Running `python3 build.py` alone writes static files to `dist/`. Use a web server rooted there because the restored links start at the site root.

## GitHub Pages

The separate [gh-pages branch](https://github.com/barabasicsongor/elizaolarean.com/tree/gh-pages) contains only generated HTML, site assets, font licenses and a blank `.nojekyll` file. Keep the repository private and publish only that branch. Never select `main` as the Pages source. It contains the private archive records.

To enable the site on an eligible plan, open [Settings → Pages](https://github.com/barabasicsongor/elizaolarean.com/settings/pages). Under **Build and deployment**, select **Deploy from a branch**, choose **gh-pages** and **/(root)**, then click **Save**. The expected project URL is [barabasicsongor.github.io/elizaolarean.com/](https://barabasicsongor.github.io/elizaolarean.com/). Confirm the deployment in GitHub’s Pages panel before sharing it. [GitHub’s documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site) lists which plans support private source repositories.

For a local preview of the project URL, run `python3 build.py --pages --serve` and open [the project homepage](http://127.0.0.1:8000/elizaolarean.com/). This keeps the normal offline build at `/` available separately.

- `python3 publish_pages.py` builds the Pages export, validates its file list, links, redirects, media and navigation, and prepares a Git tree locally without pushing.
- `python3 tests/browser.py --pages` checks the prefixed site with Playwright and Chromium.
- `python3 publish_pages.py --push` updates only `origin/gh-pages` from the local build. Use it from the desired version of the private source. It never force-pushes or enables Pages. After Pages is enabled, pushes to that branch trigger publication. Changes on `main` alone do not publish.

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
