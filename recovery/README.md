# Recovery record

## What the evidence supports

The [Wayback domain index](https://web.archive.org/web/timemap/json?url=elizaolarean.com&matchType=domain) included bare and www hosts, query strings, repeated captures, redirects, missing pages and later parked pages. The [successful-response CDX listing](https://web.archive.org/cdx/search/cdx?url=elizaolarean.com%2F%2A&output=json&filter=statuscode:200) returned 1,079 rows. A successful status alone was insufficient to identify a blog post. We checked page structure and article text, excluding WordPress administration, attachments masquerading as articles, template demos and the parked domain.

The site changed during 2017. The [March 2017 feed](https://web.archive.org/web/20170303054905id_/http://elizaolarean.com/feed/) preserved early work under undated slugs. Dated URLs appeared in March. The site later switched from an English default to Romanian. Some language parameters and URL dates changed. Slugs are preserved, with explicit redirects for a few earlier spellings. WordPress query variants on the homepage, About and Contact pages open the corresponding local language. Old aliases are reconstructions where two paths clearly refer to the same title or topic.

We selected the intact 2017–18 copies and followed Wayback redirects to the actual replay timestamps. We compared early English and bilingual pages, later Romanian pages, translation links, category entries, 13 site-feed captures and the Brazil feed. **63 bodies came from individual pages and 15 more came from RSS**. We checked all 78 against their source text after removing whitespace, sharing controls, embedded players and feed promotion. The wording, accents and original spelling remain as recovered. HTML was simplified for readability. The original WordPress database, comment threads, account data, executable plugins, forms and tracking code are outside this restoration.

| Evidence | Contents |
| --- | --- |
| [Source register](sources.csv) | Main record for each article, excerpt, page, menu or image, with its publication date where applicable, original URL, UTC capture and exact replay URL |
| [Capture register](captures.csv) | 175 distinct archive responses checked during the recovery, with UTC timestamps and SHA-256 hashes. Includes comparison copies and stylesheets |
| [Media inventory](media.csv) | Original paths and observed file URLs for 926 media placements, including repeats across editions. A reference means the file itself was unavailable |
| [Image manifest](../content/images.json) | The 12 recovered files, each with its source and hash |
| [Article data](../content/posts.json) | Full text or labeled excerpt, translation pairs and supplemental sources for excerpts, feed bodies and categories |

Wayback URLs use `id_` to request the original response without the archive toolbar. One photo used `im_` after a failed raw replay. The capture register records hashes of the bytes retrieved, so a future replay may differ. Raw historic HTML and scripts are excluded. Old external references remain in the texts and registers, and the local site does not load those services automatically.

## Three excerpts

| Article | Surviving evidence |
| --- | --- |
| Ghid vizual – Veneția, March 25, 2017 | [Italian destination archive](https://web.archive.org/web/20180820060023id_/http://elizaolarean.com/italia/). The [indexed post capture](https://web.archive.org/web/20170427205938id_/http://elizaolarean.com/2017/03/25/un-ghid-vizual-venetia/?lang=ro) returned a missing-page response even after alternate replay attempts. The older bilingual Venice entry remains separate. |
| Activități și recomandări – Rio de Janeiro, March 27, 2017 | [Romanian recommendations](https://web.archive.org/web/20170703175545id_/http://elizaolarean.com/recomandate/?lang=ro). The English article and the earlier bilingual guide survive. |
| Maldives, tropical paradise, July 14, 2018 | [English homepage](https://web.archive.org/web/20180820054834id_/http://elizaolarean.com/?lang=en). The Romanian post survives. The latest recovered English feed predates this article. |

Each excerpt has its own path and links to the surviving edition in the other language. No missing writing was translated or recreated. Other unlinked or uncrawled posts could have existed.

## Images and alternate sources

We looked for the site’s WordPress uploads under the domain and on all three Jetpack image hosts. The [i0](https://web.archive.org/cdx/search/cdx?url=i0.wp.com%2Felizaolarean.com%2F%2A&output=json&filter=statuscode:200), [i1](https://web.archive.org/cdx/search/cdx?url=i1.wp.com%2Felizaolarean.com%2F%2A&output=json&filter=statuscode:200) and [i2](https://web.archive.org/cdx/search/cdx?url=i2.wp.com%2Felizaolarean.com%2F%2A&output=json&filter=statuscode:200) indexes yielded only a few usable images. We kept one copy per original upload, including the 3000 × 800 banner, 290 × 63 logo, category background and square site icon. Of the eight article images, one is 640 × 480 and seven are 480 × 345. These are previews. We did not substitute stock or generated images.

The inventory has **493 distinct unrecovered image paths**, three local MP4 paths and one external video URL. Several variants can represent the same original photograph. The inventory covers the extracted article, destination and page media and is not a complete list of files that once existed on the server.

The [WordPress.com subdomain](https://web.archive.org/web/timemap/json?url=elizaolarean.wordpress.com&matchType=domain) exposed redirects and gone responses. The matching files host and the [.ro domain](https://web.archive.org/web/timemap/json?url=elizaolarean.ro&matchType=domain) provided no further content. Public Jetpack API calls were disabled. Sampled live image requests returned errors. [Arquivo.pt](https://arquivo.pt/textsearch?versionHistory=elizaolarean.com&maxItems=50) returned zero results. We checked all 24 [Common Crawl indexes](https://index.commoncrawl.org/collinfo.json) for 2017 and 2018 plus January 2019. When the API timed out we checked the corresponding public cluster index and compressed CDX block for the domain. No additional matches surfaced.

## Design decisions

- The [January 2018 homepage](https://web.archive.org/web/20180118051110/http://elizaolarean.com/) provided all three split-grid covers in their original order. The [August Romanian homepage](https://web.archive.org/web/20180805191254/http://elizaolarean.com/) and [August English homepage](https://web.archive.org/web/20180820054834/http://elizaolarean.com/?lang=en) supplied the later menus, popular and recommended lists, titles and footer copy. The English feature grid is a selection with surviving covers. Inspiration is a labeled collection drawn from article covers. The original gallery was generated dynamically and its image list was unavailable.
- The original [Wild Blog stylesheet](https://web.archive.org/web/20180820043252id_/http://elizaolarean.com/wp-content/themes/wild-blog/css/main.css?ver=4.9.8), [child theme](https://web.archive.org/web/20180820061813id_/http://elizaolarean.com/wp-content/themes/wild-blog-child/style.css?ver=4.9.8), page settings and inline CSS informed a new implementation. The white overlaid panel, pink accents, 57.65/42.17 grid, sticky navigation, Times article text and Playfair headings follow those sources. Spacing, mobile layout, menu controls and missing-photo fallbacks were rebuilt. A local search replaces email signup. Text-only lists preserve article access even where covers are missing.
- The [visited places](https://web.archive.org/web/20180820044050/http://elizaolarean.com/locuri-vizitate/) list and homepage map were separate in WordPress. We extracted the 70 color records from the homepage, merged two entries for Austria using the later color and kept 69 unique areas. The destination directory also retains places mentioned only in the tile lists. A local SVG replaces Google’s map widget. It uses simplified [Natural Earth map units](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_map_units.geojson) under [public-domain terms](https://www.naturalearthdata.com/about/terms-of-use/). Shapes, projection, small-island markers and map links are reconstructed. Category pages combine surviving menu and archive links with matches from named destinations in article slugs.
- Fonts were retrieved through [Google Fonts](https://fonts.googleapis.com/css2?family=Playfair+Display&family=Raleway:wght@400;500;600;700&display=swap) in current versions of the original families. See the [Playfair Display](../static/OFL-playfairdisplay.txt) and [Raleway](../static/OFL-raleway.txt) licenses. The original commercial theme and plugins are not bundled.

## Restoring more photos

1. Compare an original backup’s `wp-content/uploads/` paths with the `upload` column in [media.csv](media.csv). Check that the photograph really matches the post.
2. Save an authorized copy in `static/` under a unique filename. Add its exact upload key to [images.json](../content/images.json) with `file`, `source` and `sha256`. Keep any original recovered preview and source in the recovery record.
3. The builder resolves `data-photo` markers in the preserved order and the `cover` key of each post. Rebuild and check with `python3 tests/check.py`. The historical inventory itself records the original recovery pass. Destination tiles, video players and gallery order need separate editorial review.

## Verification

The local start command, both language homepages, WPML query support, translation links, menus, gallery, accent-insensitive search, year filtering and map navigation were exercised in Chromium. All 150 generated paths were checked at 320, 768 and 1360 pixels wide. The offline integrity test also verifies local links and fragments, page reachability, image hashes and reciprocal translations. The [desktop](desktop.jpg) and [phone](phone.jpg) screenshots show the rebuilt site. External links, inactive integrations, full-size images and pixel parity with a live 2018 browser remain unverified.
