# offlinemapspro.com

The website for Offline Mapper Pro. Plain HTML, one stylesheet, one small script. No framework, no packages, no cookies, nothing loaded from other sites.

## Looking at it

    python3 build.py --serve

then open http://localhost:8017. Opening the files straight from disk won't work, because the pages link to `/css/…` and `/img/…` from the root.

## Changing it

- `pages/` has the words of each page. Edit these.
- `partials/layout.html` is the header, footer and `<head>` that every page shares.
- `public/css/site.css` and `public/js/site.js` are the stylesheet and the script.
- `site.json` holds the App Store link, the support address and the company name.
- `data/regions.json` is the list of maps with their download sizes.

After changing a page, the layout, `site.json` or the list of maps, run `python3 build.py`. It writes the finished pages into `public/`. Don't edit the `.html` files in `public/`; they are overwritten.

## Putting it online

    ./deploy.sh

publishes the site: it builds, then puts the contents of `public/`, as committed on `main`, onto the `master` branch, which is the branch GitHub Pages serves at www.offlinemapspro.com. Commit and push your changes to `main` first. The site is live a minute or so later.

The domain is on GitHub Pages (repository `nnhubbard/offlinemapspro-website`). `public/CNAME` keeps the domain attached and `public/.nojekyll` tells Pages to serve the files as they are; without it Pages skips the `.well-known` folder. Pages has to publish the contents of `public/`, not the repository root. The notes below are for any other host.

Upload the contents of `public/` to the root of `www.offlinemapspro.com`. The bare domain `offlinemapspro.com` should serve the same files or redirect to `www`, except for the association file (see below), which must not redirect.

Three things the server has to get right:

1. **`/.well-known/apple-app-site-association`** (and the copy at `/apple-app-site-association`) must be served over HTTPS as `application/json`, with status 200 and no redirect, on both `www.offlinemapspro.com` and `offlinemapspro.com`. This is what lets a shared map style link open the app. The file has no extension, so most servers need to be told its type.
2. **`.mapspro`** files should be served as `application/vnd.offlinemapspro.mapstyle+json`.
3. **Unknown addresses** should return `404.html` with status 404.

`public/.htaccess` does all three on Apache. `public/_headers` does the first two on Netlify and Cloudflare Pages, which use `404.html` on their own. For nginx:

    location = /.well-known/apple-app-site-association { default_type application/json; }
    location = /apple-app-site-association             { default_type application/json; }
    types { application/vnd.offlinemapspro.mapstyle+json mapspro; }
    error_page 404 /404.html;

To check the first one after going live:

    curl -sI https://www.offlinemapspro.com/.well-known/apple-app-site-association
    curl -sI https://offlinemapspro.com/.well-known/apple-app-site-association

Both should say `200` and `content-type: application/json`.

## Before launch

- **App Store link.** `site.json` has an empty `appStoreURL`, so every button reads "Coming soon to the App Store". Put the link in (`https://apps.apple.com/app/id…`) and the number in `appStoreID` (that adds Safari's banner for the app), then build.
- **Support address.** `site.json` says `support@offlinemapspro.com`. Make sure that mailbox exists, or change it.
- **Privacy policy and terms.** `pages/privacy.html` and `pages/terms.html` describe what the app does today. They were written from the app's code, not by a lawyer. Read them before they go live, and keep the privacy page in step with the app.
- **Sizes.** The list of maps and the sizes quoted on the pages are from December 2026.

## Shared map style links

`https://www.offlinemapspro.com/?mapstyle=…` is the link the app makes when someone shares a custom map style. With the association file in place, iOS opens the app directly. If the link lands in a browser instead (no app, or the link was pasted into the address bar), the home page shows a panel above everything else with the style's name, a button that hands the style to the app (`offlinemapspro://?mapstyle=…`) and the App Store button. The style is read in the browser by `public/js/site.js`; nothing is sent anywhere.

`public/styles/ridgeline.mapspro` is the sample style offered on the Map styles page. The link to it on that page is worked out from the file at build time.

## Where things came from

- **Screenshots** (`public/img/screens`, `public/img/styles`) are from the iPhone 17 simulator with the Andorra map and its terrain pack. The eleven style samples are the same spot (Soldeu, 42.578, 1.662, zoom 13.3) so they can be compared. The app repo's CLAUDE.md lists the launch arguments that open each screen.
- **The tracks** in the screenshots are made up: real paths from the map with invented times and elevations.
- **The contour lines** behind the headings (`public/img/contours-*.svg`) are real, taken from Andorra's terrain pack.
- **Fonts** are Overpass, Overpass Mono and Source Serif 4, all under the SIL Open Font License, served from `public/fonts`.
- **The app icon** in the header is the app's own.
- The App Store button is plain text on purpose. Apple's official badge can replace it: https://developer.apple.com/app-store/marketing/guidelines/
