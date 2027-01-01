# Usage

[简体中文](USAGE.md) | **English**

ArXiv Daily is split into four small parts:

1. `topics.yaml` defines what to collect, with stable ids and `enabled` flags.
2. `arxiv_daily` fetches arXiv metadata, merges it by arXiv id, and stores structured JSON.
3. `README.md` (Chinese) and `README.en.md` (English) show only a compact recent slice, generated from that JSON.
4. `docs/` is a bilingual static archive page with search, topic cards, date filtering, and pagination.

The repository starts with a clean data set. Papers are stored once, even when they match several topics.

## Local setup

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
python -m arxiv_daily run --dry-run
python -m arxiv_daily run
```

`run` fetches papers, updates `docs/data/papers.json`, and regenerates `README.md`. `build` rewrites the data metadata and README from the current `topics.yaml` without making network requests.

The browser archive needs a local web server; opening `docs/index.html` directly through `file://` will not load JSON in most browsers:

```powershell
python -m http.server 8000 --directory docs
```

Then open `http://localhost:8000/`.

## Archive page

The page in `docs/` defaults to Chinese. The `中文 / EN` control switches all interface copy, including labels, empty states, pagination, and configured topic names. The choice is stored in `localStorage`; `?lang=en` or `?lang=zh` can override it for a link.

Topic cards support multi-select: a paper matches when it belongs to any selected topic. The topic selection, search query, and inclusive publication-date range combine with AND. The card row always shows All topics plus the four topics with the most papers; the rest live in the More topics dropdown, ordered by paper count and multi-selectable too. The active filters appear as removable chips above the results. Filters are also reflected in the URL:

- `?topic=robotics`
- `?topic=robotics&topic=slam` (multiple topics; comma-separated `?topic=robotics,slam` is accepted as well)
- `?q=slam`
- `?from=2026-12-01&to=2026-12-31`
- `?page=2`
- `?lang=en`

The filter panel also provides Today / 3 days / 7 days / 1 month quick-range buttons, covering the latest 1 / 3 / 7 / 30 calendar days up to the most recent paper date that is not later than today (inclusive). When no papers have been published today yet, Today selects the latest available day. Clicking the active quick range again clears the date range; the quick ranges and the manual From/To inputs stay in sync.

The page uses only local files, has no external scripts, supports a dark color scheme, and renders numbers of pages after the 20/50/100 per-page selector.

After scrolling down more than 360px, a floating back-to-top button appears at the bottom right; clicking it smoothly returns the page to the top, and it supports keyboard focus and Enter.

## Managing topics

`topics.yaml` contains a list under `topics`. Each entry has a stable `id`, a display `name`, an optional Chinese display name `name_zh`, an `enabled` flag, and at least one query field.

```yaml
topics:
  - id: slam
    name: SLAM
    name_zh: SLAM
    enabled: true
    any:
      - SLAM
      - Visual Odometry
    categories:
      - cs.CV
      - cs.RO
```

Rules:

- `id` is the stable key stored on papers. Do not reuse it for a different topic.
- `name` is presentation only. Rename it freely; history stays attached to the id.
- `name_zh` is optional. The default Chinese page uses it when present; the English page always uses `name`.
- `enabled: false` stops fetching and removes the topic from the README. Existing papers remain available in the archive.
- `any` matches any listed phrase.
- `all` requires every listed phrase.
- `all_groups` is a list of OR groups; any phrase in each group may match, and every group must match.
- `exclude` removes matching papers.
- `categories` optionally limits results to arXiv categories such as `cs.RO`.
- `any`, `all`, `all_groups`, and `categories` are combined with AND. At least one is required.
- Phrases are quoted automatically. Do not write raw arXiv boolean expressions into a phrase.

For example, require both the reinforcement-learning group and the motion-control group to match:

```yaml
all_groups:
  - ["reinforcement learning", "RL"]
  - ["locomotion", "legged", "humanoid"]
```

`all_groups` requires editing YAML directly; existing groups are preserved when other fields are changed and saved through the CLI.

The CLI can make routine edits:

```powershell
python -m arxiv_daily topics list
python -m arxiv_daily topics validate
python -m arxiv_daily topics add --id humanoid --name "Humanoid Robots" --name-zh "人形机器人" --any "humanoid robot" --any "legged locomotion" --category cs.RO
python -m arxiv_daily topics rename humanoid "Humanoid" --name-zh "人形机器人"
python -m arxiv_daily topics disable humanoid
python -m arxiv_daily topics enable humanoid
```

After editing topics, run `python -m arxiv_daily build` to regenerate both README files and topic labels without fetching, or let the next scheduled run do it.

The CLI rewrites `topics.yaml` in a canonical layout. If you add YAML comments, edit the file directly or use the CLI consistently.

## Fetch behavior

- A topic that has no stored papers yet uses `fetch.bootstrap_days` and `fetch.bootstrap_max_results_per_topic`, so the archive starts with a useful recent slice.
- An existing topic uses `fetch.lookback_days` with an overlap and deduplicates by arXiv id. This makes repeated and slightly overlapping runs safe.
- `python -m arxiv_daily run --since 2026-12-01` performs an explicit backfill window.
- `python -m arxiv_daily run --topics slam,sfm` limits a run to selected enabled topics.
- If any selected topic fails, the run exits with an error and writes no partial data.
- Code links are optional. A GitHub link explicitly present in the arXiv comment or abstract is used when available; no third-party code search API is required.

## Configuration

`config.yaml` contains site, fetch, and path settings:

- `site.url`: GitHub Pages URL used by README links.
- `site.repository`: repository URL used by README links.
- `site.description`: English description used by writer.
- `site.description_zh`: Chinese description used by writer.
- `site.timezone`: timezone used to display the last data update.
- `site.readme_limit`: maximum number of newest papers per enabled topic in the README.
- `fetch.*`: initial window, daily window, scan caps, request delay, and retry count.
- `paths.*`: locations of `topics.yaml`, the canonical data file, and the README.

If you rename the repository or fork the project into your own account, update `site.url`, `site.repository`, and the repository links in `docs/index.html` and `docs/assets/app.js`. See the [Fork and deployment setup guide](SETUP.en.md) for the full steps.

## GitHub Actions and Pages

`.github/workflows/update.yml` runs once a day at 00:00 UTC and can be triggered manually. Manual runs accept an optional ISO date (`since`) and optional comma-separated topic ids. The workflow runs the tests first, fetches papers, and commits only when generated files change. Both `README.md` and `README.en.md` are generated and committed together.

`.github/workflows/tests.yml` runs the test suite on pushes and pull requests.

The static site lives in `docs/`. GitHub Pages can publish from the `main` branch's `/docs` folder. `docs/.nojekyll` disables Jekyll processing, so no theme or Ruby build is involved.

## Data model

`docs/data/papers.json` contains:

- `meta.schema_version`
- `meta.updated_at`: last time a paper was added or changed
- `meta.topics`: display names, optional `name_zh`, and enabled flags used by the archive filter and topic cards
- `papers`: a list sorted by `published` date, then arXiv id

Each paper stores its arXiv id, title, authors, abstract, published/updated dates, categories, arXiv links, optional code link, topic ids, and the first time it was added. A paper's `topics` list is the union of matching topic ids.

## Tests

```powershell
python -m pytest
```

Tests cover topic validation and query construction, merging and idempotency, bilingual README output, README limits and escaping, result normalization, and all-or-nothing update behavior. They do not call the arXiv API.

## Attribution

This is a clean rewrite inspired by [cv-arxiv-daily](https://github.com/Vincentqyw/cv-arxiv-daily). The original project and this rewrite use the Apache License 2.0; see `LICENSE` and `NOTICE`.
