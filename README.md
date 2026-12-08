# FRAME Journal

Independent editorial website and Google Sites implementation reference. A fictional portfolio concept, not an existing client or published magazine.

## Run on macOS
Requires Python 3.10+; no runtime package installation or server account. Node is optional for npm aliases.

```sh
python3 build.py
python3 tests/static.py
python3 -m http.server 8085 --bind 127.0.0.1 --directory dist
```
Open `http://127.0.0.1:8085/`. Stop with Control-C. The generated `dist/` folder alone is deployable. Do not serve the whole source directory.

## Layout
- `content/stories.json`: editable article content, category, image and metadata.
- `assets/`: seven original AI-generated photorealistic editorial illustrations, logo and icon. These depict fictional scenes, not documentary photographs. Story images are 512 × 512; the separate hero is 1100 × 432. No external image requests.
- `src/`: responsive CSS and dependency-free progressive enhancement.
- `build.py`: validated data and static page generation; outputs 17 pages.
- `dist/embeds/blog-grid.html`: embeddable grid with search and filters.
- `dist/embeds/footer.html`: embeddable footer reference. Native Google Sites footer is preferred.
- `docs/GOOGLE_SITES.md`: real editor implementation and publication steps.
- `tests/`: static validation and Playwright regression suite.
- `.github/workflows/verify.yml`: browser matrix and manual Pages deployment after successful checks.

## Browser checks
```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python -m playwright install chromium webkit firefox
BROWSER=chromium .venv/bin/python tests/browser.py
BROWSER=webkit .venv/bin/python tests/browser.py
BROWSER=firefox .venv/bin/python tests/browser.py
```
Known local macOS Firefox startup issues can be evaluated independently on Linux CI. Do not disable browser sandbox or system security. Browser tests start their own loopback server. `CHROMIUM_PATH` optionally selects an existing Chromium executable only for that engine. Static and browser suites are not WCAG certification or a complete security review.

## Deployment
Create a separate private repository, review source and commit identity, then push. Keep build artifacts and virtual environments outside commits. For a public GitHub Pages site, verify your plan supports the repository's visibility and explicitly approve publication; repo/account attribution can reveal identity. Enable GitHub Actions under Pages settings and manually run the workflow after the checks pass. A root robots file on a project subpath is not the domain-root crawl policy. Re-run live accessibility, performance and embedding checks after deployment. Do not claim a live Google Sites project until it is published and manually verified.

## Security and scope
Static assets only; no runtime database, tracking script, credentials or contact endpoint. The grid works without JS as normal article links; enhanced search is local. CSP restricts scripts/styles to the site origin, blocks third-party network requests and form submission; same-origin connections permitted for audit compatibility. Embeds intentionally need framing; host headers and Google Sites sandbox restrictions must be checked live. No external social accounts or fictitious testimonials. Do not put private information in site content or public Git metadata.
