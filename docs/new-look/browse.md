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
    <p class="nl-stats">In the order the <a href="../../index.html#topics">home page</a> recommends: the gates first, then the work with federal deadlines running, the migration, and retiring Active Directory. Inside each topic, the book comes first, then its guides, its developer workbook, its learning path and labs. Each card is a whole book, guide, workbook or learning path, and every count here counts cards; a <a href="../topics/index.html">topic page</a> lists every page on its subject.</p>
    <details class="nl-types-note">
      <summary>Books, guides, workbooks and paths: what's the difference?</summary>
      <dl>
        <dt>Book</dt><dd>The reference on a subject. Each book opens with one question, answers it in four parts (why, what, who and how), and footnotes every external claim to a primary source.</dd>
        <dt>Implementation guide</dt><dd>The work in order: numbered gates or steps, each with the checks that show it is done.</dd>
        <dt>Developer workbook</dt><dd>For the people who write the project's software: the middleware between systems, the checks that prove each gate, the rules and policies kept as code, and the pipelines that hand evidence to the ISSO.</dd>
        <dt>Companion guide</dt><dd>A focused page beside a book: a decision guide, a briefing for one leader, or a working aid such as a charter sheet.</dd>
        <dt>Learning path</dt><dd>Not a type of its own but a sequence through the others: a short series of modules, in order, with a lab you run on a laptop and one you can repeat in a test tenant.</dd>
        <dt>Tier</dt><dd><em>Foundational</em>: where everyone starts. <em>Recommended</em>: a topic's main line, its implementation guide and learning path. <em>Reference</em>: the books. <em>Specialized</em>: developer workbooks, product-specific guides, briefings and working aids.</dd>
        <dt>Includes</dt><dd>What comes with a resource: a learning path, hands-on labs, narrated video, or a code kit to download.</dd>
        <dt>Hands-on steps for</dt><dd>The clouds and products a resource gives steps, configuration, code or a product-specific design for. A product it only mentions or compares doesn't count, so a cross-cloud book can still appear under one product because of one script. <em>Vendor-neutral</em>: no product-specific steps at all.</dd>
      </dl>
    </details>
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
