# Fork 与部署配置指南

**简体中文** | [English](SETUP.en.md)

把 ArXiv Daily 复制到自己的 GitHub 账号并启用每日自动抓取与静态归档页，需要修改站点配置、替换几处仓库链接，并在 GitHub 上开启 Pages 与 Actions。整个流程不需要额外的 API Key 或 Secrets。主题管理、抓取窗口和本地运行的详细说明见 [使用说明](USAGE.md)。

## 约定

- 下文以默认分支 `main`、仓库名 `arxiv-daily` 为例；如果默认分支不同，请把所有 `main` 替换为实际分支。
- `<owner>` 指你的 GitHub 用户名或组织名，`<repo>` 指你的仓库名，请按实际情况替换。
- 推荐直接 **Fork**；用模板或手动导入到新仓库也可以，后续步骤相同。

## 1. 创建自己的仓库

1. 打开 <https://github.com/wangwang-xyz/arxiv-daily>，点击 **Fork**。
2. Owner 选择自己的账号，确认仓库名（可以改成别的名字），创建 fork。
3. 克隆到本地：

   ```powershell
   git clone https://github.com/<owner>/<repo>.git
   cd <repo>
   ```

## 2. 修改 site 配置

编辑根目录的 `config.yaml`，把 `site.url` 和 `site.repository` 改成自己的地址：

```yaml
site:
  title: "ArXiv Daily"
  description: "Automatically collect and showcase arXiv papers by topic."
  description_zh: "按主题自动收集、归档并展示 arXiv 论文。"
  url: "https://<owner>.github.io/<repo>/"
  repository: "https://github.com/<owner>/<repo>"
```

- `site.url`：你的 GitHub Pages 地址。仓库名不是 `<owner>.github.io` 时必须带仓库路径，并以 `/` 结尾；如果仓库名就是 `<owner>.github.io`，地址为 `https://<owner>.github.io/`。使用自定义域名时填自定义域名地址。
- `site.repository`：你的仓库地址。
- `site.url` 和 `site.repository` 用于生成 README 中的归档、源码和主题配置链接。静态页使用相对路径，不读取这两个值。
- 可选的 `site.title`、`site.description`、`site.description_zh`、`site.timezone`、`site.readme_limit` 只影响生成的 README；静态页的品牌名和标题在 `docs/index.html`、`docs/assets/app.js` 中单独维护。
- 修改后运行 `python -m arxiv_daily build`，无需抓取即可重新生成 `README.md` 和 `README.en.md`。

## 3. 替换静态页中的原仓库链接

`docs/index.html` 和 `docs/assets/app.js` 中当前写死了原仓库地址，不会随 `config.yaml` 更新。先用下面的命令找出所有引用：

```powershell
git grep -n "wangwang-xyz/arxiv-daily"
```

把 `docs/` 中的链接改成你的 `<owner>/<repo>`（保留 `/blob/main/...` 路径；若默认分支不是 `main` 一并调整）：

- `docs/index.html`：顶部 “GitHub 源码”、页脚 “源码”、“主题配置”、“使用说明” 共 4 处。
- `docs/assets/app.js`：页脚 “使用说明” 的中英文切换链接共 2 处。

`config.yaml` 和 README 中的地址由上一节处理。不要保留任何指向原仓库的链接，否则页面上的入口会打开上游仓库。

## 4. 调整主题与初始数据

- 按需编辑 `topics.yaml`。字段、查询规则和命令行维护方式见 [使用说明](USAGE.md#管理主题)。
- Fork 会继承上游已经生成的 `docs/data/papers.json`、`README.md` 和 `README.en.md`，页面会显示这些历史论文；新抓取按 arXiv id 合并，改主题显示名不会丢历史。
- 如果希望从空归档开始：删除 `docs/data/papers.json`，运行 `python -m arxiv_daily build` 生成空数据和两份 README，提交后由更新工作流按 `fetch.bootstrap_days` 首次抓取。
- 保留 `LICENSE`、`NOTICE` 和 README 底部的来源说明。本项目使用 Apache License 2.0。

## 5. 开启 GitHub Pages

1. 打开仓库的 **Settings → Pages**。
2. **Build and deployment → Source** 选择 **Deploy from a branch**。
3. **Branch** 选择 `main`，目录选择 `/docs`，点击 **Save**。
4. 等待首次 Pages 部署完成（可在 Actions 中查看 `pages build and deployment`），然后打开 `https://<owner>.github.io/<repo>/`。

`docs/.nojekyll` 已随仓库提供，不需要额外的构建步骤。免费账号的 Pages 需要仓库为公开仓库，私有仓库能否使用 Pages 取决于你的套餐。

## 6. 开启 Actions 与写入权限

`.github/workflows/update.yml` 先运行测试，再抓取论文并提交生成文件。Fork 后需要手动开启：

1. 打开 **Actions** 标签页，按提示启用工作流；如果 `Update papers` 旁有 **Enable workflow**，一并点击。
2. 打开 **Settings → Actions → General → Workflow permissions**，选择 **Read and write permissions**（至少允许 `contents: write`）。否则工作流无法把 `README.md`、`README.en.md` 和 `docs/` 的改动推回仓库。组织仓库还需确认上级策略没有限制写权限。
3. 到 **Actions → Update papers → Run workflow** 手动运行一次，分支选 `main`，`since`、`topics` 留空即可。完成后仓库应出现一次 `Update papers` 提交；如果没有生成文件变化，则不会提交。
4. 之后工作流按 [update.yml](.github/workflows/update.yml) 中的 `cron: "0 0 * * *"` 每天 UTC 00:00（北京时间 08:00）运行。GitHub 的实际触发可能延迟几分钟。

注意：

- Fork 仓库的定时工作流默认关闭，需要按上面第 1 步启用。
- 公开仓库连续 60 天无活动时，GitHub 会自动禁用定时工作流，需要在 Actions 中重新启用。
- 工作流使用平台自动提供的 `GITHUB_TOKEN`，不需要额外配置 Secret。

## 7. 验证

- Actions 中最新一次 `Update papers` 成功；需要更新时能看到自动提交。
- Pages 地址能打开，论文列表、主题筛选、日期筛选和语言切换正常。
- 页面顶部 “GitHub 源码” 与页脚 “源码 / 主题配置 / 使用说明” 指向你的仓库。
- README 顶部 “浏览全部论文” 指向你的 Pages 地址，底部链接指向你的仓库。

## 8. 同步上游更新（可选）

- 可在 GitHub 仓库页使用 **Sync fork**，也可以在本地添加上游仓库后合并。
- 合并时保留自己的 `config.yaml`、`docs/index.html`、`docs/assets/app.js` 中的仓库地址；上游如果改动了这些位置可能产生冲突，需手工合并。
- 合并后重新运行测试与抓取；若上游修改了主题或静态资源版本，按上游用法执行即可。

## 常见问题

| 现象 | 处理 |
| --- | --- |
| Actions 中 push 失败或 403 | 检查第 6 步的 Workflow permissions 是否为 Read and write，以及组织策略是否禁止写入 |
| 到点没有自动运行 | Fork 后定时工作流默认关闭；到 Actions 启用 `Update papers`；确认仓库 60 天内有过活动 |
| Pages 显示 404 | 确认 Settings → Pages 已选择 `main` 分支的 `/docs` 目录，且首次部署已完成 |
| 页面的源码或使用说明仍跳到原仓库 | 第 3 步的 `docs/index.html`、`docs/assets/app.js` 链接未替换完 |
| README 仍显示原站地址或原仓库 | 检查 `config.yaml` 的 `site.url`、`site.repository`，并运行 `python -m arxiv_daily build` 或等待下一次更新 |
| 主题没有新论文 | 检查 `topics.yaml` 查询词、Actions 日志，以及 arXiv 收录延迟；可手动运行并填写 `since` 回填 |

## 相关文档

- [使用说明](USAGE.md)：本地运行、主题管理、抓取行为、数据结构。
- [README](README.md) / [README.en.md](README.en.md)：自动生成的论文归档。
