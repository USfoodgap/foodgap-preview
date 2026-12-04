# The Food Gap preview (updated 2026-12-03, America/Chicago)

- Preview URL: https://usfoodgap.github.io/foodgap-preview/  (GitHub Pages, repo USfoodgap/foodgap-preview, branch main = built site; branch generator = source)
- Rebuild: `python3 generator/build.py` writes `./site`; commit/push from `./site` as chrishouseholderuser (admin on USfoodgap org); switch the gh login back to brianhouseholder after.
- Switchover build: `python3 generator/build.py --production` (canonical www.foodgapusa.com, robots index,follow, BASE="")
- Data: data-source/data.js == live foodgapusa.com data.js (sha1 87ec1d7f...)
- Life-expectancy source: Dallas County 2025 CHNA (Parkland + DCHHS), p. 63 of 241, Life Expectancy Figure 1. src-doc/chna2025.pdf
- Live site https://www.foodgapusa.com is the map-first site plus the 2026-12-03 visibility SEO pass (repo chrishouseholderuser/foodgapusa, main 058acb4; parent 0af4420; v2.7 at f692b30). Local unpushed v2.8 SPA commit c24c97e was not pushed; tagged locally as `local-v28-unpushed`. Do not force-push. Preview repo left as-is (noindex + banner). Surname remains in older preview generator-branch history until Brian OKs a scrub. IndexNow was submitted 2026-12-03; GSC and Bing Webmaster still need Brian’s sign-in.
- src-doc/ holds the research docx + extracted text (contains full surname; never publish).




## Google Search Console verification file (2026-12-03, evening America/Chicago)

Published `googleca615d53f682e1ff.html` at the live site root so the URL-prefix property `https://www.foodgapusa.com/` can be verified for the Google account brianhouseholder1@gmail.com. Contents are the exact one-line token Google issued (`google-site-verification: googleca615d53f682e1ff.html`, 53 bytes, no trailing newline). The generator copies this file to the site root on every build and does not add it to the sitemap or wrap it in the page template. Live commit: `4691b52` (`4691b52d03022538c6662fb2e829f91fa0cd4905`), parent `058acb4`. Sitemap to submit after Verify: `https://www.foodgapusa.com/sitemap.xml`.

## Visibility launch (2026-12-03, ~7:46 PM America/Chicago)

Brian approved initiating the visibility strategy (t60u).

Live SEO commit: `058acb4` (`058acb45ba88408cdf9e9aeb9d8d287958e1baf6`) on chrishouseholderuser/foodgapusa main, parent `0af4420`. Rollback of this change: 0af4420. v2.7 remains at f692b30. Normal fast-forward; CNAME unchanged; DNS unchanged. The monthly data story was excluded from production (live URL 404).

Shipped on the live site:
- Plain titles/H1s (e.g. Food deserts in Dallas County, TX), answer-first ledes, per-page FAQs from real figures only, Dataset + FAQPage + Breadcrumb JSON-LD (structural check: 0 errors).
- sitemap lastmod is the real build date (2026-12-03). llms.txt + llms-full.txt. robots.txt explicitly allows GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot, anthropic-ai, Google-Extended.
- Privacy page states the current site does not write to local storage (verified in map-src).
- IndexNow key file `0cec0a3c0c4d45636ed867961082551e.txt`. After it returned 200, all 2,147 sitemap URLs were POSTed to api.indexnow.org and bing.com/indexnow (both 200) at 7:48 PM America/Chicago.

No ZIP pages: Atlas data is tract/county-level. No Search Console or Bing property (needs Brian’s sign-in). No analytics installed (GoatCounter recommended). Outreach drafts only — nothing sent or posted.

Screenshots of the live Dallas County page:
- screens/live-dallas-1280x800.png
- screens/live-dallas-390x844.png

Visibility packet (markdown + visual HTML + screenshots):
- /workspace/foodgap-visibility/visibility-launch-2026-12-03.md
- /workspace/foodgap-visibility/visibility-launch-2026-12-03.html
- /workspace/foodgap-visibility/visibility-launch-2026-12-03-top.png (scan-first view)
- /workspace/foodgap-visibility/visibility-launch-2026-12-03-full.png
- /workspace/foodgap-visibility/data-story-widest-counties-draft.md

Still needs Brian: GSC sign-in + HTML verification file, Bing import, analytics choice, send-yes on outreach, OK to publish the data story.

## Live switchover (2026-12-03, 19:19 America/Chicago)

Brian approved switching the preview home to the live site and reviewing it there before any SEO or AI-pickup work.

- Production build: `python3 generator/build.py --production` (canonical `https://www.foodgapusa.com/`, robots `index,follow`, no preview banner, production robots.txt + sitemap of 2,147 pages). The preview `site/` tree was restored immediately after the snapshot, and the preview GitHub Pages site was not changed.
- Published with a normal fast-forward to `chrishouseholderuser/foodgapusa` `main`: `f692b30` (v2.7, rollback point) → `0af4420` (`0af442080ed599209c1ab3a93ee3f06eabf71a66`). No force-push, no history rewrite, CNAME `www.foodgapusa.com` unchanged, DNS untouched.
- GitHub Pages build 47242481021 succeeded; https://www.foodgapusa.com/ `Last-Modified` is Fri, 04 Dec 2026 01:19:56 GMT (7:19 PM America/Chicago). `https://foodgapusa.com/` 301s to www. Certificate already covered both hosts.
- Live HTML checks: stats header (`header.mast`, 2,083 counties), no preview banner, no `noindex`, canonical and robots as above on home, about, data, FAQ, privacy, states, Texas, Dallas County, and stories. No `Householder` or `Food Gap USA` strings in the published tree (LICENSE copyright is "Chris H"; the old `chrishouseholderuser` LICENSE line was not carried over).
- Link check: all 2,147 sitemap URLs returned 200 (22 handshake timeouts on the first pass succeeded on retry). Key assets (data.js, map libraries, CSV, robots, llms.txt, 404, CNAME) 200. Map `?state=` and `?region=` links 200 when spaces are URL-encoded. Preview site still serves `noindex,nofollow` and the review banner.
- Screenshots of the live homepage:
  - screens/live-975x480.png  (closest to Brian’s Chrome window; best one to show him)
  - screens/live-1280x800.png
  - screens/live-1440x900.png
  - screens/live-390x844.png
- Not done, per Brian: Search Console, Bing, IndexNow, or other SEO/outreach. Git history was not scrubbed.

## Home page (2026-12-03, width-first map under the right panel)

The national map is fitted primarily to WIDTH, not height. Washington hugs the left edge (~16px). Maine is placed at about 90% of the viewport width, under the translucent right-hand panel, so there is never an empty band of ocean between the US and the filters. The lower 48 is then vertically centered between the header bottom and the bottom of the map; on short/wide windows (e.g. 975×480) Florida or the southern Texas coast may sit slightly below the bottom and northern states may tuck slightly under the header text — the priority is a large map that runs behind the glass panel. Users can pan and zoom. Mobile (<720px) keeps the previous fitBounds behavior.

The right column is capped so Sources / Methodology / Version 2.8 · Chris H stay visible above the zoom controls and the Feedback chip; the filter card scrolls if the window is short.

Screenshots:
- screens/home-975x480.png  (closest to Brian’s Chrome window; best one to show him)
- screens/home-1024x768.png
- screens/home-1280x800.png
- screens/home-1440x900.png
- screens/home-1728x1000.png
- screens/home-390x844.png
