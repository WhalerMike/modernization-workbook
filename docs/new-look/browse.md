---
title: "Browse the workbook"
subtitle: "Every learning path, implementation guide, developer workbook, book, lab set and video series, with filters"
description: "A catalog of the Federal Modernization Workbook. Filter learning paths, implementation guides, developer workbooks, books, labs and video series by type, role, topic, level and review status, search them, and share a filtered view by its address."
doc-type: section-landing
page-layout: full
toc: false
css: new-look.css
body-classes: fmw-new-look
hide-description: true
---

```{=html}
<div class="nl-page nl-browse" id="nl-browse">
  <button type="button" class="nl-filter-toggle btn btn-outline-secondary" id="nl-filter-toggle" aria-expanded="false" aria-controls="nl-rail">Filters</button>
  <div class="nl-rail" id="nl-rail" role="region" aria-labelledby="nl-rail-title">
    <div class="nl-rail-head">
      <h2 id="nl-rail-title">Filter</h2>
      <button type="button" class="nl-linkbtn" id="nl-clear">Clear all</button>
    </div>
    <div id="nl-facets"></div>
  </div>
  <div class="nl-results">
    <div class="nl-toolbar" role="search" aria-label="Search the catalog">
      <div class="nl-field nl-field-grow">
        <label for="nl-search">Search</label>
        <input type="search" id="nl-search" autocomplete="off" placeholder="Filter by keyword">
      </div>
      <div class="nl-field">
        <label for="nl-sort">Sort by</label>
        <select id="nl-sort">
          <option value="plan">The plan, as on the home page</option>
          <option value="relevance">Best match</option>
          <option value="type">Type, then title</option>
          <option value="title">Title, A to Z</option>
          <option value="short">Shortest first</option>
          <option value="long">Longest first</option>
          <option value="count">Most modules or chapters</option>
        </select>
      </div>
    </div>
    <p class="nl-stats">In the order the <a href="../../index.html#topics">home page</a> recommends: the gates first, then the work with federal deadlines running, the migration, and retiring Active Directory. Inside each topic, the book comes first, then its guides, its developer workbook, its learning path and labs. Each card is a whole book, guide, workbook, learning path, lab set or video series, and every count here counts cards; a <a href="../topics/index.html">topic page</a> lists every page on its subject.</p>
    <div class="nl-summary">
      <p class="nl-count" id="nl-count" role="status" aria-live="polite">Loading the catalog…</p>
      <ul class="nl-active" id="nl-active" aria-label="Active filters"></ul>
    </div>
    <p class="nl-sitewide" id="nl-sitewide" hidden>
      <a id="nl-sitewide-link" href="search.html"></a>
    </p>
    <ul class="nl-grid" id="nl-cards" aria-label="Results"></ul>
  </div>
</div>
<noscript><p>The catalog needs JavaScript. Every item is also listed on the existing <a href="../training/index.html">Training</a>, <a href="../books/index.html">Books</a> and <a href="../../workbook-map.html">Workbook Map</a> pages.</p></noscript>
<script src="new-look.js" defer></script>
```
