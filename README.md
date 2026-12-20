# Offline Mapping Pro website

The website for Offline Mapping Pro, offline maps for iPhone and iPad.

**https://www.offlinemapspro.com**

It is plain HTML with one stylesheet and one small script. There is no framework and nothing to install. The site sets no cookies and loads nothing from other sites: fonts and images are served from the site itself.

## The two branches

| Branch | What it holds |
| --- | --- |
| `main` | The source: the pages as they are written, the build script, and the finished site in `public/`. **Work here.** |
| `master` | The finished site only. GitHub Pages serves this branch at www.offlinemapspro.com. `deploy.sh` writes it; don't edit it by hand. |

## Pages

| Address | Source | What it is |
| --- | --- | --- |
| `/` | `pages/home.html` | Home. Also shows a panel when someone arrives with a shared map style link. |
| `/maps/` | `pages/maps.html` | How the offline maps and terrain packs work, and the list of every map with its size. |
| `/styles/` | `pages/styles.html` | The eleven map styles, the style editor, sharing, the legend, 3D buildings. |
| `/tracks/` | `pages/tracks.html` | Track recording, GPX, saved places, offline search. |
| `/pricing/` | `pages/pricing.html` | Free and Pro, and subscription questions. |
| `/support/` | `pages/support.html` | Common questions and the support address. |
| `/privacy/` | `pages/privacy.html` | Privacy policy. The app links here. |
| `/terms/` | `pages/terms.html` | Terms of use. The app links here. |
| `/404.html` | `pages/404.html` | Shown for addresses that don't exist. |

## Looking at it on your Mac

    python3 build.py --serve

then open http://localhost:8017. Opening the files straight from disk won't work, because the pages link to `/css/…` and `/img/…` from the root.

## What's in the folder

    pages/            the words of each page (the inside of <main>)
    partials/         layout.html: the header, footer and <head> every page shares
    data/             regions.json: every map with its download and terrain pack size
    site.json         App Store link, support address, company name
    build.py          puts pages/ and partials/ together into public/
    deploy.sh         publishes public/ to the master branch
    public/           the finished site
      css/site.css      the stylesheet
      js/site.js        the script (shared style panel, style picker, map list filter)
      img/              screenshots, map style samples, contour drawings, icons
      fonts/            Overpass, Overpass Mono, Source Serif 4
      styles/           ridgeline.mapspro, the sample map style
      .well-known/      apple-app-site-association (see "Shared map style links")
      CNAME, .nojekyll  for GitHub Pages (see "Publishing")

The `.html` files in `public/` are written by `build.py`. Don't edit them; they are overwritten.

## Changing something

**The words on a page.** Edit the file in `pages/`. Each one starts with a comment giving its title, description and address:

    <!--
    title: Offline maps for 400+ countries and regions | Offline Mapping Pro
    description: One sentence for search results and link previews.
    path: /maps/
    nav: maps
    updated: 2026-12-20
    -->

`updated` is the date in the sitemap, which tells search engines when the page last changed. Change it when you change the words on a page. It is written by hand, not taken from the clock, so that building twice gives the same files.

**The header, footer or anything in `<head>`.** Edit `partials/layout.html`.

**The look.** Edit `public/css/site.css`. The colors and typefaces are variables at the top.

**The app's name, App Store link, support address or company name.** Edit `site.json`. The name there goes into the structured data search engines read; the name in the pages' words is written out in each page.

**A new page.** Add a file to `pages/` with the comment at the top. Add it to the navigation in `partials/layout.html` if it should be there.

A few things in a page are filled in when it is built:

| Written in the page | Becomes |
| --- | --- |
| `{{appstore}}` | The App Store button. It reads "Coming soon to the App Store" while `appStoreURL` in `site.json` is empty. |
| `{{phone: name \| alt text}}` | The screenshot `public/img/screens/name-420.webp` (and `-720`) in a phone frame. |
| `{{regions}}` | The list of maps, from `data/regions.json`. |
| `{{region_count}}` | How many maps there are. |
| `{{style_link}}` | The share link for `public/styles/ridgeline.mapspro`. |
| `{{app_schema}}` | Structured data for search engines: the site, the company, and the app with its free price and, once it is in `site.json`, its App Store link. Used on the home page. |
| `{{email}}` `{{company}}` `{{year}}` | From `site.json`, and this year. |

Then build:

    python3 build.py

## Publishing

    git add -A
    git commit -m "What changed"
    git push
    ./deploy.sh

`deploy.sh` builds, then makes a new commit on `master` holding exactly the contents of `public/` plus this README, and pushes it. GitHub Pages shows the change a minute or so later. It refuses to run while there are changes that aren't committed, and it never force-pushes. You need write access to the repository.

Three files make GitHub Pages behave:

- `public/CNAME` holds the domain. Without it the site falls off www.offlinemapspro.com.
- `public/.nojekyll` tells Pages to serve the files as they are. Without it Pages leaves out the `.well-known` folder and map style links stop opening the app.
- `public/404.html` is what Pages shows for an address that doesn't exist.

## Shared map style links

When someone shares a custom map style from the app, the link looks like this:

    https://www.offlinemapspro.com/?mapstyle=XVDNjsIgEH6VDXtVo9ZG…

The whole style is inside the link: its JSON, deflated, as base64url. Nothing is stored on a server.

- **On a device with the app,** iOS opens the app directly. That works because of `public/.well-known/apple-app-site-association`, which names the app and the links it takes. The same file is kept in the app's repository under `Config/Website/`; change it there and copy it here (there is a second copy at `public/apple-app-site-association`).
- **In a browser,** the home page shows a panel above everything else with the style's name, a button that hands the style to the app (`offlinemapspro://?mapstyle=…`) and the App Store button. `public/js/site.js` reads the name in the browser; nothing is sent anywhere.

To see what Apple has on file for the site:

    curl https://app-site-association.cdn-apple.com/a/v1/www.offlinemapspro.com

`public/styles/ridgeline.mapspro` is the sample style offered on the Map styles page.

## Still to do

- **App Store link.** Put the link in `site.json` as `appStoreURL` (`https://apps.apple.com/app/id…`) and the number as `appStoreID`, which also turns on Safari's banner for the app. Until then every button reads "Coming soon to the App Store".
- **Support address.** `site.json` says `support@offlinemapspro.com`. Make sure that mailbox exists, or change it.
- **Privacy policy and terms.** They describe what the app does today and were written from the app's code, not by a lawyer. Have them read, and keep the privacy page in step with the app.
- **Sizes.** `data/regions.json` and the sizes quoted in the pages are from December 2026. Map sizes drift a little every week.

## Hosting it somewhere else

Upload the contents of `public/` to the root of the site. The server has to do three things:

1. Serve `/.well-known/apple-app-site-association` over HTTPS with status 200 and no redirect. Apple asks for the type `application/json`; the file has no extension, so most servers need to be told.
2. Serve `.mapspro` files as `application/vnd.offlinemapspro.mapstyle+json`.
3. Return `404.html` with status 404 for unknown addresses.

`public/.htaccess` does all three on Apache. `public/_headers` does the first two on Netlify and Cloudflare Pages. For nginx:

    location = /.well-known/apple-app-site-association { default_type application/json; }
    location = /apple-app-site-association             { default_type application/json; }
    types { application/vnd.offlinemapspro.mapstyle+json mapspro; }
    error_page 404 /404.html;

GitHub Pages ignores those two files. It serves the association file as a generic type, which Apple accepts.

## Where things came from

- **Screenshots** are from the app in the iPhone simulator, with the map of Andorra and its terrain pack. The map style samples are all the same spot (Soldeu, 42.578 N 1.662 E) so they can be compared.
- **The tracks** in the screenshots follow real paths, with invented times and elevations.
- **The contour lines** behind the headings are real: Andorra, from the terrain pack.
- **Map data** © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors. Map schema © [OpenMapTiles](https://openmaptiles.org).
- **Fonts**: Overpass, Overpass Mono and Source Serif 4, under the SIL Open Font License. See `public/fonts/LICENSES.txt`.
- **The App Store button** is plain text on purpose. Apple's official badge can replace it: https://developer.apple.com/app-store/marketing/guidelines/
