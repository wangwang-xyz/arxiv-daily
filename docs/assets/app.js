(() => {
  "use strict";

  const LANG_STORAGE_KEY = "arxiv-daily-language";
  const VISIBLE_TOPIC_LIMIT = 4;
  const CHECK_ICON =
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12.5 4.5 4.5L19 7.5"></path></svg>';

  const I18N = {
    zh: {
      pageTitle: "ArXiv Daily · 论文归档",
      metaDescription: "按主题收录 arXiv 论文，支持中英文、关键词、日期范围和主题多选筛选。",
      skipToContent: "跳到主要内容",
      siteNavLabel: "站点导航",
      brandTagline: "论文日报",
      browseLink: "浏览论文",
      sourceLink: "GitHub 源码",
      languageLabel: "界面语言",
      eyebrow: "ARXIV 论文日报",
      heroTitle: "按主题追踪 arXiv 新论文",
      heroSubtitle: "自动收录、去重并归档。用主题卡片和日期范围，快速找到值得读的论文。",
      statsLabel: "归档统计",
      statUpdated: "数据更新",
      statUpdatedHint: "最近一次数据写入",
      statPapers: "收录论文",
      statPapersHint: "去重后的总量",
      statPaperUnit: "篇",
      statTopics: "覆盖主题",
      statTopicsHint: "当前启用",
      statTopicUnit: "个",
      loading: "加载中…",
      unavailable: "—",
      noDataYet: "暂无数据",
      topicKicker: "主题导航",
      topicsTitle: "从感兴趣的主题开始",
      topicsNote: "点击卡片可多选主题，论文匹配任一已选主题即可。",
      topicFilterLabel: "按主题筛选论文",
      allTopics: "全部主题",
      allTopicsHint: "查看完整归档",
      topicDisabled: "已停用",
      moreTopics: "更多主题",
      moreTopicsPanelLabel: "其余主题",
      moreTopicsAria: (selected, total) =>
        `更多主题，共 ${total} 个，已选 ${selected} 个`,
      topicPaperCount: (count) => `${count} 篇论文`,
      allTopicsCardAria: (count) => `全部主题，共 ${count} 篇论文`,
      topicCardAria: (name, count) => `${name}，${count} 篇论文`,
      filterKicker: "聚焦检索",
      filtersTitle: "筛选论文",
      resetAll: "重置全部",
      searchLabel: "搜索",
      searchPlaceholder: "标题、作者、摘要或 arXiv ID",
      dateFromLabel: "开始日期",
      dateToLabel: "结束日期",
      pageSizeLabel: "每页",
      dateHint: (min, max) => `发表日期范围：${min} 至 ${max}`,
      dateHintEmpty: "暂无收录日期",
      dateError: "开始日期不能晚于结束日期。",
      quickRangesLabel: "快捷时间范围",
      quickRanges: "快捷时间",
      quickToday: "今日",
      quick3d: "三天",
      quick7d: "七天",
      quick30d: "一个月",
      resultsKicker: "检索结果",
      resultsTitle: "论文列表",
      resultsCount: (first, last, total) =>
        total ? `显示 ${first}–${last}，共 ${total} 篇` : "共 0 篇匹配论文",
      emptyTitle: "没有匹配的论文",
      emptyBody: "试试调整关键词、日期范围，或切换到其他主题。",
      noPapersTitle: "尚未收录论文",
      noPapersBody: "数据更新后会自动出现在这里。",
      loadingTitle: "加载中…",
      loadingBody: "正在读取论文归档。",
      loadErrorTitle: "数据加载失败",
      loadErrorBody: (message) =>
        `无法加载归档数据。${message ? `（${message}）` : ""}`,
      activeFiltersLabel: "当前筛选",
      removeFilter: (label) => `移除筛选：${label}`,
      filterKeyword: "关键词",
      filterTopic: "主题",
      filterDate: "日期",
      filterDateFrom: "起始日期",
      filterDateTo: "截止日期",
      dateRange: (from, to) => `${from} 至 ${to}`,
      previousPage: "上一页",
      nextPage: "下一页",
      paginationLabel: "论文分页",
      pageNumberAria: (page) => `第 ${page} 页`,
      pageInfo: (page, total) => `第 ${page} / ${total} 页`,
      abstractLabel: "摘要",
      paperLink: "论文页",
      pdfLink: "PDF",
      codeLink: "代码",
      authorsUnknown: "作者未知",
      dateUnknown: "日期未知",
      etAl: "等",
      footerNote: "由结构化 arXiv 元数据生成，无跟踪脚本、无外部依赖。",
      footerSource: "源码",
      footerTopics: "主题配置",
      footerUsage: "使用说明",
      backToTop: "返回顶部",
    },
    en: {
      pageTitle: "ArXiv Daily · Paper Archive",
      metaDescription: "A topic-based arXiv paper archive with a bilingual UI, date ranges, and multi-select topic cards.",
      skipToContent: "Skip to main content",
      siteNavLabel: "Site navigation",
      brandTagline: "Paper digest",
      browseLink: "Browse papers",
      sourceLink: "GitHub source",
      languageLabel: "Interface language",
      eyebrow: "ARXIV DIGEST",
      heroTitle: "Follow new arXiv papers by topic",
      heroSubtitle: "Automatically collected, deduplicated, and archived. Use topic cards and date ranges to find the papers worth reading.",
      statsLabel: "Archive statistics",
      statUpdated: "Data updated",
      statUpdatedHint: "Latest data write",
      statPapers: "Papers",
      statPapersHint: "Deduplicated total",
      statPaperUnit: "",
      statTopics: "Topics",
      statTopicsHint: "Currently enabled",
      statTopicUnit: "",
      loading: "Loading…",
      unavailable: "—",
      noDataYet: "No data yet",
      topicKicker: "Topic navigation",
      topicsTitle: "Start with a topic",
      topicsNote: "Select multiple cards to filter. A paper needs to match any selected topic.",
      topicFilterLabel: "Filter papers by topic",
      allTopics: "All topics",
      allTopicsHint: "View the full archive",
      topicDisabled: "Disabled",
      moreTopics: "More topics",
      moreTopicsPanelLabel: "More topics",
      moreTopicsAria: (selected, total) =>
        `More topics, ${total} total, ${selected} selected`,
      topicPaperCount: (count) => `${count} ${count === 1 ? "paper" : "papers"}`,
      allTopicsCardAria: (count) => `All topics, ${count} papers`,
      topicCardAria: (name, count) => `${name}, ${count} papers`,
      filterKicker: "Refine",
      filtersTitle: "Filter papers",
      resetAll: "Reset all",
      searchLabel: "Search",
      searchPlaceholder: "Title, author, abstract, or arXiv ID",
      dateFromLabel: "From",
      dateToLabel: "To",
      pageSizeLabel: "Per page",
      dateHint: (min, max) => `Publication dates: ${min} – ${max}`,
      dateHintEmpty: "No paper dates available",
      dateError: "The start date must not be later than the end date.",
      quickRangesLabel: "Quick date ranges",
      quickRanges: "Quick range",
      quickToday: "Today",
      quick3d: "3 days",
      quick7d: "7 days",
      quick30d: "1 month",
      resultsKicker: "Results",
      resultsTitle: "Papers",
      resultsCount: (first, last, total) =>
        total ? `Showing ${first}–${last} of ${total}` : "0 matching papers",
      emptyTitle: "No matching papers",
      emptyBody: "Try another keyword, date range, or topic.",
      noPapersTitle: "No papers yet",
      noPapersBody: "Papers will appear here after the next update.",
      loadingTitle: "Loading…",
      loadingBody: "Reading the paper archive.",
      loadErrorTitle: "Could not load data",
      loadErrorBody: (message) =>
        `The archive data could not be loaded.${message ? ` (${message})` : ""}`,
      activeFiltersLabel: "Active filters",
      removeFilter: (label) => `Remove filter: ${label}`,
      filterKeyword: "Keyword",
      filterTopic: "Topic",
      filterDate: "Date",
      filterDateFrom: "From",
      filterDateTo: "To",
      dateRange: (from, to) => `${from} to ${to}`,
      previousPage: "Previous",
      nextPage: "Next",
      paginationLabel: "Pagination",
      pageNumberAria: (page) => `Page ${page}`,
      pageInfo: (page, total) => `Page ${page} of ${total}`,
      abstractLabel: "Abstract",
      paperLink: "Paper",
      pdfLink: "PDF",
      codeLink: "Code",
      authorsUnknown: "Authors unavailable",
      dateUnknown: "Date unavailable",
      etAl: "et al.",
      footerNote: "Generated from structured arXiv metadata. No tracking and no external scripts.",
      footerSource: "Source",
      footerTopics: "Topics",
      footerUsage: "Usage",
      backToTop: "Back to top",
    },
  };

  const state = {
    papers: [],
    topics: [],
    topicById: new Map(),
    updatedAt: null,
    query: "",
    selectedTopics: new Set(),
    hiddenTopicIds: [],
    moreExpanded: false,
    dateFrom: "",
    dateTo: "",
    page: 1,
    pageSize: 20,
    filtered: [],
    lang: "zh",
    status: "loading",
    loadError: "",
    requestedTopics: [],
  };

  const elements = {
    metaDescription: document.getElementById("meta-description"),
    updatedAt: document.getElementById("updated-at"),
    totalCount: document.getElementById("total-count"),
    topicCount: document.getElementById("topic-count"),
    totalUnit: document.getElementById("total-unit"),
    topicUnit: document.getElementById("topic-unit"),
    topicCards: document.getElementById("topic-cards"),
    topicMore: document.getElementById("topic-more"),
    topicMoreToggle: document.getElementById("topic-more-toggle"),
    topicMoreCount: document.getElementById("topic-more-count"),
    topicMorePanel: document.getElementById("topic-more-panel"),
    search: document.getElementById("search"),
    dateFrom: document.getElementById("date-from"),
    dateTo: document.getElementById("date-to"),
    pageSize: document.getElementById("page-size"),
    resetFilters: document.getElementById("reset-filters"),
    dateHint: document.getElementById("date-hint"),
    quickRanges: Array.from(document.querySelectorAll(".quick-range")),
    dateError: document.getElementById("date-error"),
    activeFilters: document.getElementById("active-filters"),
    resultsCount: document.getElementById("results-count"),
    papers: document.getElementById("papers"),
    pagination: document.getElementById("pagination"),
    prevPage: document.getElementById("prev-page"),
    nextPage: document.getElementById("next-page"),
    paginationPages: document.getElementById("pagination-pages"),
    pageInfo: document.getElementById("page-info"),
    resultsSection: document.getElementById("results"),
    footerUsage: document.getElementById("footer-usage-link"),
    backToTop: document.getElementById("back-to-top"),
    langButtons: Array.from(document.querySelectorAll(".lang-switch button")),
  };

  const prefersReducedMotion = Boolean(
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function t(key) {
    const language = I18N[state.lang] ? state.lang : "zh";
    return I18N[language][key] ?? I18N.zh[key] ?? key;
  }

  function tf(key, ...args) {
    const value = t(key);
    return typeof value === "function" ? value(...args) : value;
  }

  function isValidIsoDate(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value || "")) return false;
    const parsed = new Date(`${value}T00:00:00Z`);
    return !Number.isNaN(parsed.valueOf()) && parsed.toISOString().slice(0, 10) === value;
  }

  function readLanguage(params) {
    const requested = params.get("lang");
    if (requested === "zh" || requested === "en") return requested;
    try {
      const stored = window.localStorage.getItem(LANG_STORAGE_KEY);
      if (stored === "zh" || stored === "en") return stored;
    } catch (error) {
      // Storage can be unavailable in private or embedded contexts.
    }
    return "zh";
  }

  function readInitialState() {
    const params = new URLSearchParams(window.location.search);
    state.lang = readLanguage(params);
    state.query = (params.get("q") || "").trim();
    const from = params.get("from") || "";
    const to = params.get("to") || "";
    state.dateFrom = isValidIsoDate(from) ? from : "";
    state.dateTo = isValidIsoDate(to) ? to : "";
    const requestedPage = Number.parseInt(params.get("page") || "1", 10);
    state.page = Number.isFinite(requestedPage) && requestedPage > 0 ? requestedPage : 1;
    state.requestedTopics = params
      .getAll("topic")
      .flatMap((value) => value.split(","))
      .map((value) => value.trim())
      .filter(Boolean);
    elements.search.value = state.query;
    elements.dateFrom.value = state.dateFrom;
    elements.dateTo.value = state.dateTo;
  }

  function applyStaticTranslations() {
    document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
    document.title = t("pageTitle");
    if (elements.metaDescription) elements.metaDescription.content = t("metaDescription");

    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const value = t(node.dataset.i18n);
      if (typeof value === "string") node.textContent = value;
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((node) => {
      const value = t(node.dataset.i18nPlaceholder);
      if (typeof value === "string") node.setAttribute("placeholder", value);
    });
    document.querySelectorAll("[data-i18n-aria-label]").forEach((node) => {
      const value = t(node.dataset.i18nAriaLabel);
      if (typeof value === "string") node.setAttribute("aria-label", value);
    });
    document.querySelectorAll("[data-i18n-title]").forEach((node) => {
      const value = t(node.dataset.i18nTitle);
      if (typeof value === "string") node.setAttribute("title", value);
    });
    elements.langButtons.forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.lang === state.lang));
    });
    if (elements.footerUsage) {
      elements.footerUsage.href =
        state.lang === "en"
          ? "https://github.com/wangwang-xyz/arxiv-daily/blob/main/USAGE.en.md"
          : "https://github.com/wangwang-xyz/arxiv-daily/blob/main/USAGE.md";
    }
  }

  function formatUpdatedAt(value) {
    if (!value) return t("noDataYet");
    const parsed = new Date(value);
    if (Number.isNaN(parsed.valueOf())) return value;
    return parsed.toLocaleString(state.lang === "zh" ? "zh-CN" : "en-US", {
      year: "numeric",
      month: state.lang === "zh" ? "long" : "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    });
  }

  function renderHeader() {
    const paperUnit = t("statPaperUnit");
    const topicUnit = t("statTopicUnit");
    elements.totalUnit.textContent = paperUnit;
    elements.totalUnit.hidden = !paperUnit;
    elements.topicUnit.textContent = topicUnit;
    elements.topicUnit.hidden = !topicUnit;
    updateQuickRanges();

    if (state.status !== "ready") {
      elements.updatedAt.textContent =
        state.status === "loading" ? t("loading") : t("unavailable");
      elements.totalCount.textContent = t("unavailable");
      elements.topicCount.textContent = t("unavailable");
      elements.resetFilters.disabled = true;
      return;
    }

    const enabledTopics = state.topics.filter((topic) => topic.enabled).length;
    elements.updatedAt.textContent = formatUpdatedAt(state.updatedAt);
    elements.totalCount.textContent = String(state.papers.length);
    elements.topicCount.textContent = String(enabledTopics);
  }

  function initTopics(data) {
    const catalog = Array.isArray(data.meta?.topics) ? data.meta.topics : [];
    const known = new Set();
    state.topics = [];
    for (const entry of catalog) {
      if (!entry || typeof entry.id !== "string" || known.has(entry.id)) continue;
      known.add(entry.id);
      const name =
        typeof entry.name === "string" && entry.name.trim() ? entry.name.trim() : entry.id;
      const nameZh =
        typeof entry.name_zh === "string" && entry.name_zh.trim()
          ? entry.name_zh.trim()
          : "";
      state.topics.push({
        id: entry.id,
        name,
        name_zh: nameZh,
        enabled: entry.enabled !== false,
      });
    }
    for (const paper of state.papers) {
      for (const topicId of paper.topics || []) {
        if (known.has(topicId)) continue;
        known.add(topicId);
        state.topics.push({ id: topicId, name: topicId, name_zh: "", enabled: false });
      }
    }
    state.topicById = new Map(state.topics.map((topic) => [topic.id, topic]));
    state.selectedTopics = new Set(
      state.requestedTopics.filter((topicId) => state.topicById.has(topicId))
    );
    state.requestedTopics = [];
  }

  function topicName(topic) {
    if (!topic) return "";
    if (state.lang === "zh" && topic.name_zh) return topic.name_zh;
    return topic.name || topic.id;
  }

  function topicSecondary(topic) {
    if (
      state.lang === "zh" &&
      topic.name_zh &&
      topic.name_zh.toLocaleLowerCase() !== topic.name.toLocaleLowerCase()
    ) {
      return topic.name;
    }
    return "";
  }

  function topicCount(topicId) {
    if (topicId === "all") return state.papers.length;
    return state.papers.reduce(
      (count, paper) =>
        count + ((paper.topics || []).includes(topicId) ? 1 : 0),
      0
    );
  }

  function hueFor(value) {
    let hash = 0;
    for (const character of value) {
      hash = (hash * 31 + character.codePointAt(0)) | 0;
    }
    return Math.abs(hash) % 360;
  }

  function isAllTopics() {
    return state.selectedTopics.size === 0;
  }

  function topicIsSelected(topicId) {
    return state.selectedTopics.has(topicId);
  }

  function topicCard(topic, count, active) {
    const isAll = topic.id === "all";
    const button = el("button", `topic-card${isAll ? " topic-card-all" : ""}`);
    button.type = "button";
    button.dataset.topic = topic.id;
    button.setAttribute("aria-pressed", String(active));
    if (active) button.classList.add("is-active");
    if (!isAll) button.style.setProperty("--topic-hue", String(hueFor(topic.id)));

    const top = el("span", "topic-card-top");
    top.append(el("span", "topic-dot"));
    top.append(el("span", "topic-name", isAll ? t("allTopics") : topicName(topic)));
    const check = el("span", "topic-check");
    check.setAttribute("aria-hidden", "true");
    check.innerHTML = CHECK_ICON;
    top.append(check);
    button.append(top);

    const meta = el("span", "topic-card-meta");
    meta.append(el("span", "topic-count", tf("topicPaperCount", count)));
    let secondary = "";
    if (isAll) secondary = t("allTopicsHint");
    else if (!topic.enabled) secondary = t("topicDisabled");
    else secondary = topicSecondary(topic);
    if (secondary) meta.append(el("span", "topic-name-secondary", secondary));
    button.append(meta);

    button.setAttribute(
      "aria-label",
      isAll ? tf("allTopicsCardAria", count) : tf("topicCardAria", topicName(topic), count)
    );
    button.addEventListener("click", () => toggleTopic(topic.id));
    return button;
  }

  function topicOption(topic, count) {
    const button = el("button", "topic-option");
    button.type = "button";
    button.dataset.topic = topic.id;
    const active = topicIsSelected(topic.id);
    button.setAttribute("aria-pressed", String(active));
    if (active) button.classList.add("is-active");

    const mark = el("span", "topic-option-mark");
    mark.setAttribute("aria-hidden", "true");
    mark.innerHTML = CHECK_ICON;
    button.append(mark);

    const body = el("span", "topic-option-body");
    body.append(el("span", "topic-option-name", topicName(topic)));
    const secondary = !topic.enabled ? t("topicDisabled") : topicSecondary(topic);
    const countText = tf("topicPaperCount", count);
    body.append(
      el("span", "topic-option-meta", secondary ? `${secondary} · ${countText}` : countText)
    );
    button.append(body);
    button.setAttribute("aria-label", tf("topicCardAria", topicName(topic), count));
    button.addEventListener("click", () => toggleTopic(topic.id));
    return button;
  }

  function rankedTopics() {
    return state.topics
      .map((topic, index) => ({ topic, count: topicCount(topic.id), index }))
      .filter(({ topic, count }) => topic.enabled || count > 0)
      .sort((a, b) => b.count - a.count || a.index - b.index);
  }

  function renderTopicCards() {
    elements.topicCards.replaceChildren();
    const ranked = rankedTopics();
    const visible = ranked.slice(0, VISIBLE_TOPIC_LIMIT);
    const hidden = ranked.slice(VISIBLE_TOPIC_LIMIT);
    state.hiddenTopicIds = hidden.map(({ topic }) => topic.id);

    const fragment = document.createDocumentFragment();
    fragment.append(
      topicCard({ id: "all", name: "", enabled: true }, topicCount("all"), isAllTopics())
    );
    for (const { topic, count } of visible) {
      fragment.append(topicCard(topic, count, topicIsSelected(topic.id)));
    }
    elements.topicCards.append(fragment);

    const panelFragment = document.createDocumentFragment();
    for (const { topic, count } of hidden) {
      panelFragment.append(topicOption(topic, count));
    }
    elements.topicMorePanel.replaceChildren(panelFragment);
    elements.topicMoreToggle.disabled = hidden.length === 0;
    if (!hidden.length) state.moreExpanded = false;
    setMorePanelExpanded(state.moreExpanded);
    updateMoreTopicsButton();
  }

  function hiddenSelectedCount() {
    return state.hiddenTopicIds.reduce(
      (count, topicId) => count + (state.selectedTopics.has(topicId) ? 1 : 0),
      0
    );
  }

  function updateMoreTopicsButton() {
    const total = state.hiddenTopicIds.length;
    elements.topicMore.hidden = total === 0;
    elements.topicMoreCount.classList.toggle("has-selection", hiddenSelectedCount() > 0);
    if (!total) return;
    const selected = hiddenSelectedCount();
    elements.topicMoreCount.textContent = selected
      ? `${selected}/${total}`
      : String(total);
    elements.topicMoreToggle.setAttribute(
      "aria-label",
      tf("moreTopicsAria", selected, total)
    );
  }

  function updateTopicSelection() {
    elements.topicCards.querySelectorAll(".topic-card").forEach((button) => {
      const active =
        button.dataset.topic === "all"
          ? isAllTopics()
          : topicIsSelected(button.dataset.topic);
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    });
    elements.topicMorePanel.querySelectorAll(".topic-option").forEach((button) => {
      const active = topicIsSelected(button.dataset.topic);
      button.classList.toggle("is-active", active);
      button.setAttribute("aria-pressed", String(active));
    });
    updateMoreTopicsButton();
  }

  function setMorePanelExpanded(expanded) {
    state.moreExpanded = Boolean(expanded) && state.hiddenTopicIds.length > 0;
    elements.topicMoreToggle.setAttribute("aria-expanded", String(state.moreExpanded));
    elements.topicMorePanel.hidden = !state.moreExpanded;
  }

  function toggleTopic(topicId) {
    if (topicId === "all") {
      state.selectedTopics.clear();
    } else if (state.topicById.has(topicId)) {
      if (state.selectedTopics.has(topicId)) state.selectedTopics.delete(topicId);
      else state.selectedTopics.add(topicId);
    } else {
      return;
    }
    updateTopicSelection();
    applyFilters();
  }

  function filterByTopic(topicId) {
    if (!state.topicById.has(topicId)) return;
    state.selectedTopics = new Set([topicId]);
    updateTopicSelection();
    applyFilters();
    scrollToResults();
  }

  function dateRangeInvalid() {
    return Boolean(state.dateFrom && state.dateTo && state.dateFrom > state.dateTo);
  }

  function updateDateValidation() {
    const invalid = dateRangeInvalid();
    elements.dateError.hidden = !invalid;
    elements.dateError.textContent = invalid ? t("dateError") : "";
    elements.dateFrom.setAttribute("aria-invalid", String(invalid));
    elements.dateTo.setAttribute("aria-invalid", String(invalid));
  }

  function updateDateHint() {
    if (state.status !== "ready" || !state.papers.length) {
      elements.dateHint.textContent = "";
      return;
    }
    const dates = state.papers
      .map((paper) => paper.published)
      .filter((value) => isValidIsoDate(value))
      .sort();
    elements.dateHint.textContent = dates.length
      ? tf("dateHint", dates[0], dates[dates.length - 1])
      : t("dateHintEmpty");
  }

  const QUICK_RANGE_DAYS = { today: 1, "3d": 3, "7d": 7, "30d": 30 };

  function shiftIsoDate(value, offsetDays) {
    const parsed = new Date(`${value}T00:00:00Z`);
    parsed.setUTCDate(parsed.getUTCDate() + offsetDays);
    return parsed.toISOString().slice(0, 10);
  }

  function localTodayIso() {
    const now = new Date();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${now.getFullYear()}-${month}-${day}`;
  }

  function latestPaperDate() {
    let latest = "";
    for (const paper of state.papers) {
      const value = String(paper.published || "");
      if (isValidIsoDate(value) && value > latest) latest = value;
    }
    return latest;
  }

  function quickRangeAnchor() {
    const today = localTodayIso();
    const latest = latestPaperDate();
    return latest && latest <= today ? latest : today;
  }

  function quickRange(key) {
    const days = QUICK_RANGE_DAYS[key];
    if (!days) return null;
    const anchor = quickRangeAnchor();
    return { from: shiftIsoDate(anchor, -(days - 1)), to: anchor };
  }

  function activeQuickRange() {
    for (const key of Object.keys(QUICK_RANGE_DAYS)) {
      const range = quickRange(key);
      if (range && state.dateFrom === range.from && state.dateTo === range.to) {
        return key;
      }
    }
    return "";
  }

  function updateQuickRanges() {
    const active = activeQuickRange();
    const disabled = state.status !== "ready" || !state.papers.length;
    for (const button of elements.quickRanges) {
      const key = button.dataset.range;
      const range = quickRange(key);
      const isActive = active === key;
      button.disabled = disabled;
      button.setAttribute("aria-pressed", String(isActive));
      button.classList.toggle("is-active", isActive);
      button.title = range
        ? range.from === range.to
          ? range.from
          : `${range.from} – ${range.to}`
        : "";
    }
  }

  function matches(paper) {
    if (
      state.selectedTopics.size &&
      !(paper.topics || []).some((topicId) => state.selectedTopics.has(topicId))
    ) {
      return false;
    }
    if (state.query) {
      const haystack = [
        paper.title,
        paper.id,
        paper.primary_category,
        ...(paper.authors || []),
        paper.summary,
      ]
        .join(" ")
        .toLocaleLowerCase();
      if (!haystack.includes(state.query.toLocaleLowerCase())) return false;
    }
    const published = String(paper.published || "");
    if (state.dateFrom && (!published || published < state.dateFrom)) return false;
    if (state.dateTo && (!published || published > state.dateTo)) return false;
    return true;
  }

  function sortPapers(papers) {
    return papers.slice().sort((a, b) => {
      const byDate = String(b.published || "").localeCompare(String(a.published || ""));
      if (byDate !== 0) return byDate;
      return String(b.id || "").localeCompare(String(a.id || ""));
    });
  }

  function computeFiltered() {
    if (state.status !== "ready" || dateRangeInvalid()) return [];
    return sortPapers(state.papers.filter(matches));
  }

  function renderActiveFilters() {
    elements.activeFilters.replaceChildren();
    const chips = [];

    if (state.query) {
      chips.push({
        label: t("filterKeyword"),
        value: state.query,
        remove: () => {
          state.query = "";
          elements.search.value = "";
          applyFilters();
        },
      });
    }

    for (const topicId of state.selectedTopics) {
      const topic = state.topicById.get(topicId);
      if (!topic) continue;
      chips.push({
        label: t("filterTopic"),
        value: topicName(topic),
        remove: () => toggleTopic(topicId),
      });
    }

    if (state.dateFrom || state.dateTo) {
      let label = t("filterDate");
      let value = "";
      if (state.dateFrom && state.dateTo) {
        value = tf("dateRange", state.dateFrom, state.dateTo);
      } else if (state.dateFrom) {
        label = t("filterDateFrom");
        value = state.dateFrom;
      } else {
        label = t("filterDateTo");
        value = state.dateTo;
      }
      chips.push({
        label,
        value,
        remove: () => {
          state.dateFrom = "";
          state.dateTo = "";
          elements.dateFrom.value = "";
          elements.dateTo.value = "";
          applyFilters();
        },
      });
    }

    elements.resetFilters.disabled = chips.length === 0;
    if (!chips.length) {
      elements.activeFilters.hidden = true;
      return;
    }

    elements.activeFilters.hidden = false;
    elements.activeFilters.append(el("span", "active-filters-label", t("activeFiltersLabel")));
    for (const chip of chips) {
      const wrapper = el("span", "filter-chip");
      wrapper.append(el("span", "chip-label", `${chip.label}:`));
      wrapper.append(el("span", "chip-value", chip.value));
      const remove = el("button", "chip-remove", "×");
      remove.type = "button";
      remove.setAttribute("aria-label", tf("removeFilter", `${chip.label}: ${chip.value}`));
      remove.addEventListener("click", chip.remove);
      wrapper.append(remove);
      elements.activeFilters.append(wrapper);
    }
  }

  function authorsLabel(authors) {
    const list = Array.isArray(authors) ? authors : [];
    if (!list.length) return t("authorsUnknown");
    const shown = list.slice(0, 4).join(", ");
    return list.length > 4 ? `${shown} ${t("etAl")}` : shown;
  }

  function paperCard(paper) {
    const article = el("article", "paper");
    const top = el("div", "paper-top");
    top.append(el("span", "paper-date", paper.published || t("dateUnknown")));
    if (paper.primary_category) {
      top.append(el("span", "paper-category", paper.primary_category));
    }
    if (paper.id) top.append(el("span", "paper-id", `arXiv:${paper.id}`));
    article.append(top);

    const title = el("h2", "paper-title");
    if (paper.abs_url) {
      const link = el("a", null, paper.title || paper.id);
      link.href = paper.abs_url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      title.append(link);
    } else {
      title.textContent = paper.title || paper.id;
    }
    article.append(title);

    const authors = el("p", "paper-authors", authorsLabel(paper.authors));
    if (Array.isArray(paper.authors) && paper.authors.length) {
      authors.title = paper.authors.join(", ");
    }
    article.append(authors);

    if (paper.summary) {
      const details = el("details", "abstract");
      details.append(el("summary", null, t("abstractLabel")));
      details.append(el("p", null, paper.summary));
      article.append(details);
    }

    const footer = el("div", "paper-footer");
    const badges = el("div", "topic-badges");
    for (const topicId of paper.topics || []) {
      const topic = state.topicById.get(topicId);
      const badge = el("button", "topic-badge", topicName(topic) || topicId);
      badge.type = "button";
      badge.style.setProperty("--topic-hue", String(hueFor(topicId)));
      badge.addEventListener("click", () => {
        filterByTopic(topicId);
      });
      badges.append(badge);
    }
    footer.append(badges);

    const links = el("div", "paper-links");
    for (const [label, href] of [
      [t("paperLink"), paper.abs_url],
      [t("pdfLink"), paper.pdf_url],
      [t("codeLink"), paper.code_url],
    ]) {
      if (!href) continue;
      const link = el("a", null, label);
      link.href = href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      links.append(link);
    }
    footer.append(links);
    article.append(footer);
    return article;
  }

  function stateMessage(title, body, className) {
    const wrapper = el("div", className);
    wrapper.append(el("h3", "state-title", title));
    if (body) wrapper.append(el("p", "state-body", body));
    return wrapper;
  }

  function paginationItems(current, totalPages) {
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, index) => index + 1);
    }
    if (current <= 4) {
      return [1, 2, 3, 4, 5, "ellipsis", totalPages];
    }
    if (current >= totalPages - 3) {
      return [
        1,
        "ellipsis",
        totalPages - 4,
        totalPages - 3,
        totalPages - 2,
        totalPages - 1,
        totalPages,
      ];
    }
    return [1, "ellipsis", current - 1, current, current + 1, "ellipsis", totalPages];
  }

  function renderPagination(totalPages) {
    elements.paginationPages.replaceChildren();
    for (const item of paginationItems(state.page, totalPages)) {
      if (item === "ellipsis") {
        const dots = el("span", "pagination-ellipsis", "…");
        dots.setAttribute("aria-hidden", "true");
        elements.paginationPages.append(dots);
        continue;
      }
      const button = el("button", "page-button", String(item));
      button.type = "button";
      button.setAttribute("aria-label", tf("pageNumberAria", item));
      if (item === state.page) {
        button.classList.add("is-current");
        button.setAttribute("aria-current", "page");
      }
      button.addEventListener("click", () => goToPage(item));
      elements.paginationPages.append(button);
    }
    elements.pageInfo.textContent = tf("pageInfo", state.page, totalPages);
    elements.prevPage.disabled = state.page <= 1;
    elements.nextPage.disabled = state.page >= totalPages;
  }

  function render() {
    const total = state.filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    state.page = Math.min(Math.max(1, state.page), totalPages);
    const start = (state.page - 1) * state.pageSize;
    const visible = state.filtered.slice(start, start + state.pageSize);

    elements.papers.replaceChildren();
    elements.pagination.hidden = true;
    elements.pageInfo.textContent = "";
    elements.prevPage.disabled = true;
    elements.nextPage.disabled = true;

    if (state.status === "loading") {
      elements.resultsCount.textContent = "";
      elements.papers.append(stateMessage(t("loadingTitle"), t("loadingBody"), "empty-state"));
      return;
    }
    if (state.status === "error") {
      elements.resultsCount.textContent = "";
      elements.papers.append(
        stateMessage(
          t("loadErrorTitle"),
          tf("loadErrorBody", state.loadError),
          "error-state"
        )
      );
      return;
    }
    if (!state.papers.length) {
      elements.resultsCount.textContent = tf("resultsCount", 0, 0, 0);
      elements.papers.append(
        stateMessage(t("noPapersTitle"), t("noPapersBody"), "empty-state")
      );
      return;
    }
    if (!visible.length) {
      elements.resultsCount.textContent = tf("resultsCount", 0, 0, 0);
      elements.papers.append(
        stateMessage(t("emptyTitle"), t("emptyBody"), "empty-state")
      );
      return;
    }

    const fragment = document.createDocumentFragment();
    for (const paper of visible) fragment.append(paperCard(paper));
    elements.papers.append(fragment);
    elements.resultsCount.textContent = tf(
      "resultsCount",
      start + 1,
      Math.min(start + state.pageSize, total),
      total
    );
    if (totalPages > 1) {
      elements.pagination.hidden = false;
      renderPagination(totalPages);
    }
  }

  function refresh(options = {}) {
    if (state.status !== "ready") {
      render();
      return;
    }
    if (options.resetPage) state.page = 1;
    state.filtered = computeFiltered();
    updateDateValidation();
    updateQuickRanges();
    renderActiveFilters();
    render();
    syncUrl();
  }

  function applyFilters(options = {}) {
    refresh({ resetPage: options.resetPage !== false });
  }

  function syncUrl() {
    try {
      const url = new URL(window.location.href);
      const set = (key, value) => {
        if (value) url.searchParams.set(key, value);
        else url.searchParams.delete(key);
      };
      url.searchParams.delete("topic");
      for (const topicId of state.selectedTopics) {
        url.searchParams.append("topic", topicId);
      }
      set("q", state.query);
      set("from", state.dateFrom);
      set("to", state.dateTo);
      set("lang", state.lang === "en" ? "en" : "");
      set("page", state.page > 1 ? String(state.page) : "");
      window.history.replaceState({}, "", url);
    } catch (error) {
      // History updates are a convenience; filtering still works without them.
    }
  }

  function scrollToResults() {
    if (!elements.resultsSection) return;
    elements.resultsSection.scrollIntoView({
      behavior: prefersReducedMotion ? "auto" : "smooth",
      block: "start",
    });
  }

  const BACK_TO_TOP_THRESHOLD = 360;
  let backToTopFrame = 0;

  function updateBackToTop() {
    if (!elements.backToTop) return;
    elements.backToTop.hidden = window.scrollY <= BACK_TO_TOP_THRESHOLD;
  }

  function handleScroll() {
    if (backToTopFrame) return;
    backToTopFrame = window.requestAnimationFrame(() => {
      backToTopFrame = 0;
      updateBackToTop();
    });
  }

  function scrollToTop() {
    window.scrollTo({
      top: 0,
      behavior: prefersReducedMotion ? "auto" : "smooth",
    });
    const brand = document.querySelector(".brand");
    if (brand && typeof brand.focus === "function") {
      brand.focus({ preventScroll: true });
    }
  }

  function goToPage(page) {
    const totalPages = Math.max(1, Math.ceil(state.filtered.length / state.pageSize));
    const target = Math.min(Math.max(1, page), totalPages);
    if (target === state.page) return;
    state.page = target;
    render();
    syncUrl();
    scrollToResults();
  }

  function resetFilters() {
    state.query = "";
    state.selectedTopics.clear();
    state.dateFrom = "";
    state.dateTo = "";
    state.page = 1;
    elements.search.value = "";
    elements.dateFrom.value = "";
    elements.dateTo.value = "";
    updateTopicSelection();
    applyFilters();
  }

  function setLanguage(language) {
    if (!["zh", "en"].includes(language) || language === state.lang) return;
    state.lang = language;
    try {
      window.localStorage.setItem(LANG_STORAGE_KEY, language);
    } catch (error) {
      // Preference persistence is optional.
    }
    applyLanguage();
  }

  function applyLanguage() {
    applyStaticTranslations();
    renderHeader();
    if (state.status === "ready") {
      renderTopicCards();
      updateTopicSelection();
      updateDateHint();
      refresh({ resetPage: false });
    } else {
      updateDateHint();
      render();
    }
  }

  async function load() {
    try {
      const response = await fetch("./data/papers.json", { cache: "no-cache" });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      state.papers = Array.isArray(data.papers) ? data.papers : [];
      state.updatedAt = data.meta?.updated_at || null;
      initTopics(data);
      state.status = "ready";
      renderHeader();
      renderTopicCards();
      updateTopicSelection();
      updateDateHint();
      refresh({ resetPage: false });
    } catch (error) {
      state.status = "error";
      state.loadError = error && error.message ? error.message : "";
      renderHeader();
      updateDateHint();
      render();
    }
  }

  let searchTimer;
  elements.search.addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      state.query = elements.search.value.trim();
      applyFilters();
    }, 160);
  });

  elements.dateFrom.addEventListener("change", () => {
    state.dateFrom = elements.dateFrom.value;
    applyFilters();
  });

  elements.dateTo.addEventListener("change", () => {
    state.dateTo = elements.dateTo.value;
    applyFilters();
  });

  elements.quickRanges.forEach((button) => {
    button.addEventListener("click", () => {
      if (state.status !== "ready") return;
      const key = button.dataset.range;
      if (activeQuickRange() === key) {
        state.dateFrom = "";
        state.dateTo = "";
      } else {
        const range = quickRange(key);
        if (!range) return;
        state.dateFrom = range.from;
        state.dateTo = range.to;
      }
      elements.dateFrom.value = state.dateFrom;
      elements.dateTo.value = state.dateTo;
      applyFilters();
    });
  });

  elements.pageSize.addEventListener("change", () => {
    state.pageSize = Number(elements.pageSize.value) || 20;
    refresh({ resetPage: true });
  });

  elements.resetFilters.addEventListener("click", resetFilters);
  elements.prevPage.addEventListener("click", () => goToPage(state.page - 1));
  elements.nextPage.addEventListener("click", () => goToPage(state.page + 1));
  elements.langButtons.forEach((button) => {
    button.addEventListener("click", () => setLanguage(button.dataset.lang));
  });

  elements.topicMoreToggle.addEventListener("click", () => {
    setMorePanelExpanded(!state.moreExpanded);
  });

  document.addEventListener("click", (event) => {
    if (!state.moreExpanded || elements.topicMore.contains(event.target)) return;
    setMorePanelExpanded(false);
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !state.moreExpanded) return;
    setMorePanelExpanded(false);
    elements.topicMoreToggle.focus();
  });

  if (elements.backToTop) {
    window.addEventListener("scroll", handleScroll, { passive: true });
    window.addEventListener("resize", handleScroll, { passive: true });
    elements.backToTop.addEventListener("click", scrollToTop);
    updateBackToTop();
  }

  readInitialState();
  applyLanguage();
  load();
})();
