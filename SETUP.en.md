# Fork and deployment setup guide

[简体中文](SETUP.md) | **English**

To copy ArXiv Daily to your own GitHub account and enable daily automatic collection and the static archive site, you need to update the site settings, replace a few hardcoded repository links, and enable Pages and Actions on GitHub. No additional API key or secrets are required. See [Usage](USAGE.en.md) for topic management, fetch windows, and local development.

## Conventions

- The examples below assume the default branch `main` and the repository name `arxiv-daily`; if your default branch differs, replace every `main` with your branch.
- `<owner>` is your GitHub username or organization and `<repo>` is your repository name; replace both as needed.
- Using **Fork** is recommended. Creating the repository from a template or importing it manually works the same way.

## 1. Create your own repository

1. Open <https://github.com/wangwang-xyz/arxiv-daily> and click **Fork**.
2. Choose your own account as the owner, confirm the repository name (you may rename it), and create the fork.
3. Clone it locally:

   ```powershell
   git clone https://github.com/<owner>/<repo>.git
   cd <repo>
   ```

## 2. Update the site settings

Edit `config.yaml` at the repository root and point `site.url` and `site.repository` at your own addresses:

```yaml
site:
  title: "ArXiv Daily"
  description: "Automatically collect and showcase arXiv papers by topic."
  description_zh: "按主题自动收集、归档并展示 arXiv 论文。"
  url: "https://<owner>.github.io/<repo>/"
  repository: "https://github.com/<owner>/<repo>"
```

- `site.url`: your GitHub Pages address. If the repository name is not `<owner>.github.io`, include the repository path and end with `/`. If the repository name is `<owner>.github.io`, the address is `https://<owner>.github.io/`. With a custom domain, use that domain instead.
- `site.repository`: your repository address.
- `site.url` and `site.repository` are used for the archive, source, and topic links generated in the README files. The static site uses relative paths and does not read these values.
- The optional `site.title`, `site.description`, `site.description_zh`, `site.timezone`, and `site.readme_limit` only affect the generated README files. The static site brand and title are maintained separately in `docs/index.html` and `docs/assets/app.js`.
- Run `python -m arxiv_daily build` afterwards to regenerate `README.md` and `README.en.md` without fetching papers.

## 3. Replace hardcoded repository links in the static site

`docs/index.html` and `docs/assets/app.js` currently contain hardcoded links to the original repository and do not follow `config.yaml`. First list all references:

```powershell
git grep -n "wangwang-xyz/arxiv-daily"
```

Change the links under `docs/` to your `<owner>/<repo>` (keep the `/blob/main/...` paths; update them too if your default branch is not `main`):

- `docs/index.html`: the top "GitHub source" link and the footer "Source", "Topic configuration", and "Usage" links, 4 places in total.
- `docs/assets/app.js`: the Chinese and English footer "Usage" links, 2 places in total.

The addresses in `config.yaml` and the README files are handled in the previous step. Do not leave any links pointing at the original repository, or those entry points will open the upstream repository.

## 4. Adjust topics and initial data

- Edit `topics.yaml` as needed. See [Usage](USAGE.en.md#managing-topics) for fields, query rules, and CLI maintenance.
- A fork inherits the generated `docs/data/papers.json`, `README.md`, and `README.en.md` from upstream, so those historical papers stay visible. New fetches merge by arXiv id, and renaming a topic display name keeps history.
- To start with an empty archive, delete `docs/data/papers.json` and run `python -m arxiv_daily build` to create empty data and both README files. After you commit, the update workflow performs the first fetch using `fetch.bootstrap_days`.
- Keep `LICENSE`, `NOTICE`, and the attribution at the bottom of the README files. This project uses the Apache License 2.0.

## 5. Enable GitHub Pages

1. Open **Settings → Pages** in your repository.
2. Under **Build and deployment → Source**, choose **Deploy from a branch**.
3. Choose branch `main` and folder `/docs`, then click **Save**.
4. Wait for the first Pages deployment to finish (check `pages build and deployment` under Actions), then open `https://<owner>.github.io/<repo>/`.

`docs/.nojekyll` is included, so no extra build step is needed. GitHub Pages on free accounts requires a public repository; availability of Pages for private repositories depends on your plan.

## 6. Enable Actions and write permissions

`.github/workflows/update.yml` runs the tests, fetches papers, and commits generated files. After forking, enable it manually:

1. Open the **Actions** tab and enable workflows when prompted; if **Enable workflow** appears next to `Update papers`, click it as well.
2. Open **Settings → Actions → General → Workflow permissions** and choose **Read and write permissions** (at least allow `contents: write`). Otherwise the workflow cannot push changes to `README.md`, `README.en.md`, and `docs/` back to the repository. Organization repositories must also allow write access at the organization level.
3. Go to **Actions → Update papers → Run workflow**, choose branch `main`, leave `since` and `topics` empty, and run it once. On success, the repository should receive an `Update papers` commit; if no generated file changed, no commit is created.
4. The workflow then runs according to `cron: "0 0 * * *"` in [update.yml](.github/workflows/update.yml), every day at 00:00 UTC (08:00 Beijing time). GitHub may delay the actual trigger by a few minutes.

Notes:

- Scheduled workflows are disabled by default in forked repositories; enable them as described in step 1.
- GitHub automatically disables scheduled workflows in public repositories after 60 days without repository activity; re-enable them from the Actions tab.
- The workflow uses the automatically provided `GITHUB_TOKEN`; no additional Secret is required.

## 7. Verify

- The latest `Update papers` run under Actions succeeded, and automatic commits appear when generated files change.
- The Pages address loads, and the paper list, topic filters, date filters, and language switch work.
- The top "GitHub source" link and the footer "Source / Topic configuration / Usage" links point to your repository.
- The "Browse all papers" link at the top of the README files points to your Pages address, and the footer links point to your repository.

## 8. Sync upstream updates (optional)

- Use **Sync fork** on the GitHub repository page, or merge from an upstream remote locally.
- When merging, keep your own repository addresses in `config.yaml`, `docs/index.html`, and `docs/assets/app.js`. If upstream changed those places, resolve the conflicts by hand.
- Run the tests and fetch again after merging; if upstream changed topics or static asset versions, follow the upstream usage notes.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Workflow push fails or returns 403 | Check that Workflow permissions in step 6 is set to Read and write, and that organization policies allow writes |
| Scheduled runs never start | Scheduled workflows are disabled by default in forks; enable `Update papers` under Actions; confirm the repository has had activity within 60 days |
| Pages returns 404 | Confirm Settings → Pages publishes the `main` branch's `/docs` folder and that the first deployment finished |
| Source or Usage links still open the original repository | Finish replacing the links in `docs/index.html` and `docs/assets/app.js` from step 3 |
| README still shows the original site or repository | Check `site.url` and `site.repository` in `config.yaml`, then run `python -m arxiv_daily build` or wait for the next update |
| A topic has no new papers | Check the query terms in `topics.yaml`, the Actions log, and arXiv indexing delays; run manually with `since` to backfill |

## Related documentation

- [Usage](USAGE.en.md): local setup, topic management, fetch behavior, and data model.
- [README](README.en.md) / [README](README.md): the generated paper archive.
