# 使用说明

**简体中文** | [English](USAGE.en.md)

ArXiv Daily 分为四个小部分：

1. `topics.yaml` 定义收集范围和主题，使用稳定 `id` 与 `enabled` 开关。
2. `arxiv_daily` 抓取 arXiv 元数据，按 arXiv id 去重合并，并保存为结构化 JSON。
3. `README.md`（中文）和 `README.en.md`（英文）只展示每个启用主题的最新若干篇论文，均由程序自动生成。
4. `docs/` 是静态归档页面，默认中文，可切换英文，支持主题卡片、日期范围、关键词搜索和分页。

仓库从干净的数据集开始。同一篇论文即使命中多个主题，也只保存一份。

## 本地运行

在仓库根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest
python -m arxiv_daily run --dry-run
python -m arxiv_daily run
```

`run` 会抓取论文、更新 `docs/data/papers.json`，并重新生成中英文两个 README 文件。`build` 不访问网络，只根据当前 `topics.yaml` 重建数据元信息和两个 README。

浏览器归档页需要通过本地 HTTP 服务访问；直接以 `file://` 打开 `docs/index.html` 时，大多数浏览器会阻止加载 JSON：

```powershell
python -m http.server 8000 --directory docs
```

然后打开 `http://localhost:8000/`。

## 归档页面

归档页面默认显示中文，右上角的 `中文 / EN` 可切换全部界面文案，包括标签、空状态、分页和主题显示名。语言选择会保存到 `localStorage`，也可以用 `?lang=en` 或 `?lang=zh` 为单次链接指定语言。

主题卡片可多选，论文匹配任一已选主题即可；主题选择、关键词和发表日期范围（包含起止日期）之间按 AND 组合筛选。主题区域固定展示「全部主题」和论文数最多的 4 个主题，其余主题收在「更多主题」下拉框中，同样按论文数从多到少排列并支持多选。当前筛选会在结果上方显示为可移除标签，并同步到 URL：

- `?topic=robotics`
- `?topic=robotics&topic=slam`（多个主题；也接受逗号分隔的 `?topic=robotics,slam`）
- `?q=slam`
- `?from=2026-12-01&to=2026-12-31`
- `?page=2`
- `?lang=en`

筛选面板还提供「今日 / 三天 / 七天 / 一个月」快捷时间按钮，分别覆盖最新论文日期向前 1 / 3 / 7 / 30 个自然日（包含首尾日期）。基准日取不晚于当天的最近论文发表日期，因此当天尚无新论文时「今日」会展示最近一个有论文的日期；再次点击已选按钮可清除日期范围。快捷时间与手动填写的开始、结束日期保持同步。

页面只使用本地文件，不加载外部脚本；支持暗色模式、移动端布局，以及 20/50/100 的每页条数和数字分页。

页面向下滚动超过 360px 后会显示右下角的返回顶部悬浮按钮，点击可平滑回到页面顶部，并支持键盘聚焦与回车操作。

## 管理主题

`topics.yaml` 的 `topics` 列表包含稳定 `id`、显示名 `name`、可选中文名 `name_zh`、`enabled` 开关和至少一个查询字段。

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

规则：

- `id` 是论文记录中保存的稳定键，不要把同一个 `id` 复用于不同主题。
- `name` 只用于展示，可以修改；历史始终跟随 `id`。
- `name_zh` 是可选中文显示名。默认中文页面优先使用它，英文页面始终使用 `name`。
- `enabled: false` 会停止抓取并将其从 README 移除，但历史论文仍保留在归档中。
- `any` 匹配任一短语。
- `all` 要求所有短语都匹配。
- `all_groups` 是若干 OR 组的列表；每组内任一短语匹配即可，所有组都必须匹配。
- `exclude` 排除匹配的论文。
- `categories` 可选地限定到 arXiv 分类，例如 `cs.RO`。
- `any`、`all`、`all_groups` 和 `categories` 之间按 AND 组合；至少需要其中一项。
- 短语会自动加引号，不要把 arXiv 原始布尔表达式直接写进短语。

例如，要求“强化学习组”和“运动控制组”同时命中：

```yaml
all_groups:
  - ["reinforcement learning", "RL"]
  - ["locomotion", "legged", "humanoid"]
```

`all_groups` 需要直接编辑 YAML；通过命令行修改其他字段并保存时，已有分组会被保留。

命令行可以完成日常编辑：

```powershell
python -m arxiv_daily topics list
python -m arxiv_daily topics validate
python -m arxiv_daily topics add --id humanoid --name "Humanoid Robots" --name-zh "人形机器人" --any "humanoid robot" --any "legged locomotion" --category cs.RO
python -m arxiv_daily topics rename humanoid "Humanoid" --name-zh "人形机器人"
python -m arxiv_daily topics disable humanoid
python -m arxiv_daily topics enable humanoid
```

修改主题后，运行 `python -m arxiv_daily build` 可以在不抓取的情况下重建 README 和主题显示元信息，也可以等待下一次定时运行。

命令行会以固定格式重写 `topics.yaml`。如果需要在 YAML 中加入注释，请直接编辑文件，或统一使用命令行维护。

## 抓取行为

- 尚无历史论文的主题使用 `fetch.bootstrap_days` 和 `fetch.bootstrap_max_results_per_topic`，首次运行会得到一个实用的近期窗口。
- 已有历史论文的主题使用 `fetch.lookback_days`，允许时间重叠，并按 arXiv id 去重。重复运行和轻微重叠的抓取都是安全的。
- `python -m arxiv_daily run --since 2026-12-01` 执行指定起始日期的回填。
- `python -m arxiv_daily run --topics slam,sfm` 只抓取指定的启用主题。
- 任一选定主题最终失败时，命令会报错退出，不会写入不完整的数据。
- 代码链接是可选信息：只有当 arXiv 评论或摘要中明确出现 GitHub 地址时才会使用，不依赖第三方代码搜索接口。

## 配置

`config.yaml` 包含站点、抓取和路径配置：

- `site.url`：README 中使用的 GitHub Pages 地址。
- `site.repository`：README 中使用的仓库地址。
- `site.description`：英文描述，用于 `README.en.md`。
- `site.description_zh`：中文描述，用于 `README.md`。
- `site.timezone`：显示最近数据更新时间时使用的时区。
- `site.readme_limit`：README 中每个启用主题最多显示的论文数量。
- `fetch.*`：首次窗口、日常窗口、扫描上限、请求间隔和重试次数。
- `paths.*`：`topics.yaml`、标准数据文件和 README 的位置。

如果修改仓库名称或把项目 fork 到自己的账号，请同步更新 `site.url`、`site.repository`、`docs/index.html` 与 `docs/assets/app.js` 中的仓库链接，完整步骤见 [Fork 与部署配置指南](SETUP.md)。

## GitHub Actions 与 Pages

`.github/workflows/update.yml` 每天 UTC 00:00（北京时间 08:00）运行一次，也可以手动触发。手动运行支持可选的 ISO 日期（`since`）和逗号分隔的主题 id。工作流先运行测试，再抓取论文，并且只在生成文件发生变化时提交。`README.md` 和 `README.en.md` 会在同一次运行中一起生成和提交。

`.github/workflows/tests.yml` 在推送和 Pull Request 时运行测试。

静态站点位于 `docs/`。GitHub Pages 从 `main` 分支的 `/docs` 目录发布。`docs/.nojekyll` 禁用 Jekyll 处理，因此不需要主题或 Ruby 构建。

## 数据结构

`docs/data/papers.json` 包含：

- `meta.schema_version`
- `meta.updated_at`：最近一次新增或修改论文的时间
- `meta.topics`：归档筛选和主题卡片使用的显示名、可选 `name_zh`、启用状态
- `papers`：按 `published` 日期倒序、再按 arXiv id 倒序排列的论文列表

每篇论文保存 arXiv id、标题、作者、摘要、发布/更新时间、分类、arXiv 链接、可选代码链接、主题 id 以及首次收录时间。论文的 `topics` 列表是所有匹配主题 id 的并集。

## 测试

```powershell
python -m pytest
```

测试覆盖主题校验与查询构造、数据合并与幂等、中英文 README 输出、README 截断与转义、抓取结果规范化，以及“任一主题失败则不写部分数据”的行为。测试不会调用 arXiv API。

## 版权与来源

这是受 [cv-arxiv-daily](https://github.com/Vincentqyw/cv-arxiv-daily) 启发的全新实现。原项目与本实现均使用 Apache License 2.0，详见 `LICENSE` 和 `NOTICE`。
