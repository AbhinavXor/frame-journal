# Google Sites native implementation guide

The standalone site is a complete design reference and hosts optional components. Google Sites does not import this source ZIP as a native custom theme. Native theme creation and import from another Google Site occur in the Google Sites editor. The target job requires an actual Google Sites sample; publish a native version before describing it as such.

## A. Native theme (recommended)
1. Open https://sites.google.com/new and start a blank site. Name it FRAME Journal. Use a non-personal project label; sharing and account attribution are independent of visible content.
2. Themes → Custom → Create theme. Name it FRAME / Edition 01. Set background #F2EEE7, main text #27241F, secondary text #625B52, accent #7D392B, dark section #27241F with light text. Select a restrained sans-serif heading and Arial or available comparable sans-serif body. Set link, divider, and navigation colors; choose wide content layout where available. Exact font weights, masthead size and widths depend on editor options.
3. Insert the provided `assets/frame-logo.svg` (or raster `frame-logo.png`), and `favicon.svg` or raster icon if supported. Set the main header image to `feature.jpg`; use large banner or cover, depending on crop. Add visible title and deck in native text blocks. These are AI-generated fictional scenes; never present them as documentary photographs of real buildings.
4. Pages: Home, Journal, Architecture, Interiors, Design, Culture, Travel, About, Editorial policy, Privacy. Add six article pages under Journal; hide article pages from primary navigation if desired. Use `content/stories.json` as the article source. Add an image, category, title, deck, and the actual text. Use a native button linking back to Journal. Keep link targets within the site for the native variant.
5. Blog grid: on Home/Journal, use native two-column image/text content blocks. Row 1: A space to think / Beyond function. Row 2: The art of noticing / Somewhere slower. Row 3: The rhythm of repetition / The quiet side of extraordinary. Each card uses the relevant image, category, title, description and a link to the native story page. Build individual category pages with matching articles. Use native site search and category navigation. This native grid is manually curated, not an automatic CMS or true masonry grid.
6. Native footer: scroll to the bottom and choose Add footer / Edit footer. Add a headline 'See things differently.' Use the dark theme section where supported. Arrange three columns using available text blocks: FRAME Journal (short description), Discover (category links), Information (About, Editorial policy, Privacy). Add divider and project disclosure. Link all destinations to actual pages; omit social links unless there are real profiles. If your editor cannot reproduce an exact three-column layout, stack or group the blocks using its available alignment controls. Native site-wide footer is the preferred deliverable.
7. Preview desktop, tablet, mobile. Check all links and images, keyboard tab focus, navigation, contrast, text size and footer. Publish with appropriate access; check in a signed-out browser. Copy the actual published Sites URL for the client. Google Sites' own responsive behavior is not verified by standalone browser tests.
8. To transfer the theme to another site, use Themes → Custom → Import theme and select this published/accessible site and theme. This does not copy page content automatically; use site copy if the recipient has permission and wants the content scaffold too.

## B. Enhanced embedded grid (optional)
Publish `dist/` to a public HTTPS host that permits iframe embedding. In Google Sites choose Insert → Embed → By URL and enter the actual host URL ending `/embeds/blog-grid.html`. Use a full-width block where available; drag the embed height in preview. The embedded grid has client-side category filters and text search. Article links intentionally open the hosted article in a new tab; if native Sites articles are required, use option A or modify the generator to link to the verified native article URLs. The isolated iframe cannot restyle the parent site, automatically update its height, or replace native search. Validate scroll, links, keyboard access, and mobile behavior in the real Google Sites editor. If host headers prevent framing, use native blocks rather than weakening unrelated security settings.

`/embeds/footer.html` is an optional visual/component reference that can be embedded in a normal page section. Prefer a native footer for consistency across Google Sites pages. The embedded links open hosted pages, not automatically native pages.

## Client evidence checklist
- Published native Google Sites link (not a localhost or standalone GitHub-only link).
- Screenshots from the published site: desktop home, article grid, mobile, footer.
- Optional editor screenshot demonstrating the custom theme with no account information visible.
- Explain native manual cards versus the optional advanced embedded filter/search.
- State clearly this is an independent sample, not previous paid work.

Official Google references:
- Custom themes and theme import: https://support.google.com/sites/answer/6372865
- Embed content: https://support.google.com/sites/answer/90569
- Headers, footers and pages: https://support.google.com/sites/answer/98216
