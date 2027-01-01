(() => {
  "use strict";

  const state = {
    papers: [],
    topics: [],
    topicNames: new Map(),
    query: "",
    topic: "all",
    page: 1,
    pageSize: 20,
    filtered: [],
  };

  const elements = {
    updatedAt: document.getElementById("updated-at"),
    totalCount: document.getElementById("total-count"),
    search: document.getElementById("search"),
    topic: document.getElementById("topic"),
    pageSize: document.getElementById("page-size"),
    resultsCount: document.getElementById("results-count"),
    papers: document.getElementById("papers"),
    prevPage: document.getElementById("prev-page"),
    nextPage: document.getElementById("next-page"),
    pageInfo: document.getElementById("page-info"),
  };

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  function formatUpdatedAt(value) {
    if (!value) return "No data yet";
    const parsed = new Date(value);
    if (Number.isNaN(parsed.valueOf())) return value;
    return parsed.toLocaleString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  }

  function initializeTopics(data) {
    const catalog = Array.isArray(data.meta?.topics) ? data.meta.topics : [];
    const known = new Set();
    state.topics = [];
    for (const entry of catalog) {
      if (!entry || typeof entry.id !== "string" || known.has(entry.id)) continue;
      known.add(entry.id);
      state.topics.push(entry);
    }
    for (const paper of state.papers) {
      for (const topicId of paper.topics || []) {
        if (known.has(topicId)) continue;
        known.add(topicId);
        state.topics.push({ id: topicId, name: topicId, enabled: false });
      }
    }
    state.topicNames = new Map(state.topics.map((topic) => [topic.id, topic.name]));
  }

  function populateTopicSelect() {
    elements.topic.replaceChildren();
    const all = el("option", null, "All topics");
    all.value = "all";
    elements.topic.append(all);
    for (const topic of state.topics) {
      const hasPapers = state.papers.some((paper) => (paper.topics || []).includes(topic.id));
      if (!topic.enabled && !hasPapers) continue;
      const option = el("option", null, topic.name);
      option.value = topic.id;
      elements.topic.append(option);
    }
    const requested = new URLSearchParams(window.location.search).get("topic");
    if (requested && state.topics.some((topic) => topic.id === requested)) {
      state.topic = requested;
    }
    elements.topic.value = state.topic;
  }

  function matches(paper) {
    const topicMatch =
      state.topic === "all" || (paper.topics || []).includes(state.topic);
    if (!topicMatch) return false;
    if (!state.query) return true;
    const haystack = [
      paper.title,
      paper.id,
      paper.primary_category,
      ...(paper.authors || []),
      paper.summary,
    ]
      .join(" ")
      .toLocaleLowerCase();
    return haystack.includes(state.query);
  }

  function sortPapers(papers) {
    return papers.slice().sort((a, b) => {
      const byDate = String(b.published || "").localeCompare(String(a.published || ""));
      if (byDate !== 0) return byDate;
      return String(b.id || "").localeCompare(String(a.id || ""));
    });
  }

  function applyFilters() {
    state.filtered = sortPapers(state.papers.filter(matches));
    state.page = 1;
    render();
  }

  function authorsLabel(authors) {
    const list = Array.isArray(authors) ? authors : [];
    if (!list.length) return "Unknown authors";
    const shown = list.slice(0, 4).join(", ");
    return list.length > 4 ? `${shown} et al.` : shown;
  }

  function paperCard(paper) {
    const article = el("article", "paper");
    const top = el("div", "paper-top");
    top.append(el("span", null, paper.published || "Unknown date"));
    if (paper.primary_category) {
      top.append(el("span", "dot", "·"));
      top.append(el("span", null, paper.primary_category));
    }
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
      details.append(el("summary", null, "Abstract"));
      details.append(el("p", null, paper.summary));
      article.append(details);
    }

    const footer = el("div", "paper-footer");
    const badges = el("div", "topic-badges");
    for (const topicId of paper.topics || []) {
      const badge = el("button", "topic-badge", state.topicNames.get(topicId) || topicId);
      badge.type = "button";
      badge.addEventListener("click", () => {
        state.topic = topicId;
        elements.topic.value = topicId;
        setTopicInUrl(topicId);
        applyFilters();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
      badges.append(badge);
    }
    footer.append(badges);

    const links = el("div", "paper-links");
    for (const [label, href] of [
      ["Abstract", paper.abs_url],
      ["PDF", paper.pdf_url],
      ["Code", paper.code_url],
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

  function render() {
    const total = state.filtered.length;
    const totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    state.page = Math.min(Math.max(1, state.page), totalPages);
    const start = (state.page - 1) * state.pageSize;
    const visible = state.filtered.slice(start, start + state.pageSize);

    elements.papers.replaceChildren();
    if (!visible.length) {
      elements.papers.append(
        el("p", "empty-state", total ? "No papers on this page." : "No papers match these filters.")
      );
    } else {
      const fragment = document.createDocumentFragment();
      for (const paper of visible) fragment.append(paperCard(paper));
      elements.papers.append(fragment);
    }

    const first = total ? start + 1 : 0;
    const last = Math.min(start + state.pageSize, total);
    elements.resultsCount.textContent = total
      ? `Showing ${first}–${last} of ${total} matching papers`
      : "0 matching papers";
    elements.pageInfo.textContent = `Page ${state.page} of ${totalPages}`;
    elements.prevPage.disabled = state.page <= 1;
    elements.nextPage.disabled = state.page >= totalPages;
  }

  function setTopicInUrl(topicId) {
    const url = new URL(window.location.href);
    if (topicId === "all") url.searchParams.delete("topic");
    else url.searchParams.set("topic", topicId);
    window.history.replaceState({}, "", url);
  }

  async function load() {
    try {
      const response = await fetch("./data/papers.json", { cache: "no-cache" });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      state.papers = Array.isArray(data.papers) ? data.papers : [];
      state.topic = "all";
      initializeTopics(data);
      populateTopicSelect();
      elements.updatedAt.textContent = formatUpdatedAt(data.meta?.updated_at);
      const total = state.papers.length;
      elements.totalCount.textContent = `${total} ${total === 1 ? "paper" : "papers"}`;
      state.filtered = sortPapers(state.papers.filter(matches));
      render();
    } catch (error) {
      elements.updatedAt.textContent = "Load failed";
      elements.totalCount.textContent = "—";
      elements.resultsCount.textContent = "";
      elements.papers.replaceChildren(
        el(
          "p",
          "error-state",
          `Could not load the archive data. ${error && error.message ? error.message : ""}`
        )
      );
      elements.pageInfo.textContent = "";
      elements.prevPage.disabled = true;
      elements.nextPage.disabled = true;
    }
  }

  let searchTimer;
  elements.search.addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(() => {
      state.query = elements.search.value.trim().toLocaleLowerCase();
      applyFilters();
    }, 140);
  });

  elements.topic.addEventListener("change", () => {
    state.topic = elements.topic.value;
    setTopicInUrl(state.topic);
    applyFilters();
  });

  elements.pageSize.addEventListener("change", () => {
    state.pageSize = Number(elements.pageSize.value) || 20;
    state.page = 1;
    render();
  });

  elements.prevPage.addEventListener("click", () => {
    if (state.page <= 1) return;
    state.page -= 1;
    render();
    elements.resultsCount.scrollIntoView({ block: "start" });
  });

  elements.nextPage.addEventListener("click", () => {
    if (state.page >= Math.ceil(state.filtered.length / state.pageSize)) return;
    state.page += 1;
    render();
    elements.resultsCount.scrollIntoView({ block: "start" });
  });

  load();
})();
