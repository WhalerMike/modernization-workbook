---
title: "Every modernization is a *governance* modernization."
subtitle: "The Federal Modernization Workbook is a set of topic books for modernizing a federal IT estate as one governed system: its identities, devices, networks, applications and data, across every cloud provider and what stays on premises. It works toward Zero Trust and a secure access edge (SASE), ties every step to federal requirements, and keeps the evidence an authorizing official needs. Where the estate starts from Active Directory and Microsoft 365, it shows the move step by step. Each book opens with one question, answers it in four parts, and footnotes every external claim to a primary source."
pagetitle: "Federal Modernization Workbook"
description: "The Federal Modernization Workbook's home page: browse everything the workbook offers in the order it recommends, filtered by topic, role, type and level, or start from a role or a learning path."
doc-type: section-landing
fmw-eyebrow: "Federal Modernization Workbook"
nl-keep-eyebrow: true
page-layout: full
toc: false
css: new-look.css
body-classes: fmw-new-look nl-home-body
hide-description: true
---

<!-- The site's home page. scripts/newlook/postrender.py publishes it at the site root (index.html);
     docs/new-look/index.html and docs/new-look/browse.html (the catalog's old page) forward there.
     The catalog below is filled by new-look.js from catalog.json (scripts/build_catalog.py); its
     filters live in the address (?type=…&role=…), so a filtered view can be shared.
     The title and subtitle come from index.qmd (the
     classic home) and the included parts from the catalog and data files: run
     python scripts/newlook/build_context.py after editing either. -->

```{=html}
<div class="nl-page nl-why-governance">
```

**Why governance.** For twenty years Active Directory did governance that nobody wrote down. Where a user or a computer sat in the forest decided what it could reach, which settings it received and who could change it. Moving to Microsoft Entra ID, Intune and hybrid operations removes that machinery piece by piece, so each rule it carried has to be rebuilt on purpose: which system is authoritative for each identity, who approves access, and how every change is recorded and checked for drift. [Book 01](../books/b01-transformation-arc/index.md) makes the case, [Book 02, Chapter 02](../books/b02-identity/02-the-structural-problem.md#the-migration-is-a-governance-event) shows what moves, and [Book 13](../books/b13-governance/index.md) keeps it from decaying.

**Federal requirements are the other half.** FISMA, the NIST SP 800-53 controls in the FedRAMP Moderate baseline, OMB memoranda and CISA directives already require an agency to know what it runs, control change and keep evidence. The workbook ties each step to those requirements, and its scripts produce the evidence that supports each control. [Book 14](../books/b14-compliance/index.md) covers the controls and the authorization package.

**Every provider, one posture.** The network, every cloud provider and on-premises virtualization are one system to govern. Each provider's own tool sees only its own platform, so no single product or tenant score can certify Zero Trust; only the agency can hold one posture across all of them. [Book 10](../books/b10-cloud-boundary/index.md) sets the authorization boundary, [Book 09](../books/b09-network/index.md) the network and SASE, and [Book 11](../books/b11-zero-trust/index.md) assesses Zero Trust across the whole estate.

```{=html}
</div>
```

```{=html}
<span id="topics" class="nl-anchor" aria-hidden="true"></span>
```

## Browse the workbook {#browse}

```{=html}
<div class="nl-page nl-browse" id="nl-browse">
  <button type="button" class="nl-filter-toggle btn btn-outline-secondary" id="nl-filter-toggle" aria-expanded="false" aria-controls="nl-rail">Filters</button>
  <div class="nl-rail" id="nl-rail" role="region" aria-labelledby="nl-rail-title">
    <div class="nl-rail-head">
      <h3 id="nl-rail-title">Filter</h3>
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
          <option value="plan">The plan: the recommended order</option>
          <option value="relevance">Best match</option>
          <option value="type">Type, then title</option>
          <option value="title">Title, A to Z</option>
          <option value="short">Shortest first</option>
          <option value="long">Longest first</option>
          <option value="count">Most modules or chapters</option>
        </select>
      </div>
    </div>
    <p class="nl-stats">In the order the workbook recommends an agency take the work, set by what gates later work and by the dates federal rules and product support put on it: the gates first, then the work with federal deadlines already running, the migration itself, and retiring Active Directory and what depended on it. An agency sets its own order; the dates are from <a href="../books/b14-compliance/02-the-federal-clock.html">the federal clock</a> and <a href="../books/b01-transformation-arc/12-migration-roadmap.html">the migration roadmap</a>. Inside each topic, the book comes first, then its guides, its developer workbook, its learning path and labs. Each card is a whole book, guide, workbook or learning path, and every count here counts cards; a <a href="../topics/index.html">topic page</a> lists every page on its subject.</p>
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

## Start with these {#start}

{{< include _start.md >}}

## Roles {#roles}

{{< include _roles.md >}}

## Learning paths {#paths}

{{< include _paths.md >}}

{{< include _checked.md >}}

## More ways in {#more}

{{< include _more.md >}}
