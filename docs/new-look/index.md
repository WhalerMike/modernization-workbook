---
title: "Every migration is a *governance* migration."
subtitle: "The Federal Modernization Workbook is a set of topic books for moving a federal IT estate from Active Directory, Group Policy and on-premises infrastructure to cloud identity and governed hybrid operations. Each book opens with one question, answers it in four parts, and footnotes every external claim to a primary source."
pagetitle: "Federal Modernization Workbook"
description: "The Federal Modernization Workbook's home page: search every page, start from a problem, a role or a learning path, and browse everything the workbook offers by type, role and topic."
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
     docs/new-look/index.html forwards there. The title and subtitle come from index.qmd (the
     classic home) and the included parts from the catalog and data files: run
     python scripts/newlook/build_context.py after editing either. -->

```{=html}
<div class="nl-page nl-home">
  <form class="nl-hero-search" action="search.html" method="get" role="search" aria-label="Search every page">
    <label for="nl-home-q">Search every page of the workbook</label>
    <div class="nl-search-row">
      <input id="nl-home-q" name="q" type="search" autocomplete="off" placeholder="For example: emergency access, gMSA, Intune compliance">
      <button type="submit" class="btn btn-primary">Search</button>
    </div>
  </form>
  <ul class="nl-start" aria-label="Where to start">
    <li class="nl-start-card">
      <p class="nl-start-title" role="heading" aria-level="2"><a href="#topics">I have a problem</a></p>
      <p>Search above, then open the topic it belongs to: everything on one subject, on one page.</p>
    </li>
    <li class="nl-start-card">
      <p class="nl-start-title" role="heading" aria-level="2"><a href="#roles">I have a role</a></p>
      <p>Pick your role, then follow its reading plan: a few weeks of reading and labs, in order.</p>
    </li>
    <li class="nl-start-card">
      <p class="nl-start-title" role="heading" aria-level="2"><a href="#paths">I want to learn</a></p>
      <p>Take a learning path: short modules, each with a lab on a laptop and one in a test tenant.</p>
    </li>
  </ul>
</div>
```

## Topics {#topics}

{{< include _topics.md >}}

## Roles {#roles}

{{< include _roles.md >}}

## Learning paths {#paths}

{{< include _paths.md >}}

{{< include _checked.md >}}

## More ways in {#more}

{{< include _more.md >}}
