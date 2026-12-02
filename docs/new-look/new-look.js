// The catalog on the home page ("Browse the workbook", docs/new-look/index.md, published at the
// site root). Reads catalog.json, built by scripts/build_catalog.py. Vanilla JavaScript, no
// libraries. The page keeps its filters in the address (?type=…&role=…&q=…) so a filtered view
// can be shared; docs/new-look/browse.html, the catalog's old page, forwards there with them.
// (The home page's other parts are static HTML: scripts/newlook/build_context.py.)
(function () {
  "use strict";

  // The site root, from where this script is loaded (docs/new-look/new-look.js), so it works
  // from the home page at the root as well as from a page under docs/new-look/.
  var SELF = document.currentScript ? document.currentScript.src : window.location.href;
  var HERE = new URL(".", SELF).href;
  var ROOT = new URL("../../", HERE).href;
  // Topic leads, grouped in the plan's order (catalog.json topic_groups); then who the reader
  // is (Role), then how primary a resource is (Tier), then its form (Type, Includes).
  var GROUPS = [
    { key: "topic", label: "Topic", field: "topics", grouped: true },
    { key: "role", label: "Role", field: "roles" },
    { key: "platform", label: "Hands-on steps for", field: "platforms" },
    { key: "tier", label: "Tier" },
    { key: "type", label: "Type" },
    { key: "includes", label: "Includes", field: "includes" },
    { key: "level", label: "Level" },
    { key: "status", label: "Status" }
  ];
  // Inside a topic, "The plan" order reads the way a topic hub does: understand (the book),
  // plan (the guides), build (the workbook), learn (the path and its labs), then watch.
  var PLAN_TYPES = ["Book", "Implementation guide", "Companion guide", "Developer workbook", "Learning path", "Lab set", "Video series"];
  var UNIT_ONE = { modules: "module", chapters: "chapter", labs: "lab", videos: "video", gates: "gate", steps: "step" };

  function el(tag, attrs, text) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      if (k === "class") e.className = attrs[k]; else e.setAttribute(k, attrs[k]);
    });
    if (text != null) e.textContent = text;
    return e;
  }

  function duration(min) {
    if (!min) return "";
    var h = Math.floor(min / 60), m = min % 60;
    if (!h) return m + " min";
    return h + " hr" + (m ? " " + m + " min" : "");
  }

  function values(item, g) {
    var v = item[g.field || g.key];
    return Array.isArray(v) ? v : [v];
  }

  function shortTitle(item) {
    return item.type === "Learning path" ? item.title.replace(/^Learning path:\s*/, "") : item.title;
  }

  function slug(s) { return s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""); }

  // Level and status show on a card only when they differ among the cards shown:
  // a label every card carries tells the reader nothing.
  // (An unrated level and an untracked status show nothing, so they don't count.)
  function varies(list, key) {
    var seen = {};
    list.forEach(function (i) { if (i[key] && i[key] !== "Unrated" && i[key] !== "Not tracked") seen[i[key]] = true; });
    return Object.keys(seen).length > 1;
  }

  function card(item, show) {
    show = show || { level: true, status: true };
    var li = el("li", { "class": "nl-card nl-type-" + slug(item.type) });
    li.appendChild(el("p", { "class": "nl-card-type" }, item.type));
    var h = el("h3", { "class": "nl-card-title" });
    var a = el("a", { href: ROOT + item.url }, shortTitle(item));
    h.appendChild(a);
    li.appendChild(h);
    if (item.description) li.appendChild(el("p", { "class": "nl-card-desc" }, item.description));
    var meta = el("ul", { "class": "nl-card-meta", "aria-label": "Details" });
    if (item.count) meta.appendChild(el("li", null, item.count + " " + (item.count === 1 ? (UNIT_ONE[item.unit] || item.unit) : item.unit)));
    if (item.reading_minutes) meta.appendChild(el("li", null, (item.reading_source === "estimate" ? "About " : "") + duration(item.reading_minutes) + " reading"));
    if (item.video_minutes) meta.appendChild(el("li", null, duration(item.video_minutes) + " of video"));
    if (meta.children.length) li.appendChild(meta);
    var tags = el("p", { "class": "nl-card-tags" });
    if (show.level && item.level && item.level !== "Unrated") tags.appendChild(el("span", { "class": "nl-level" }, item.level));
    if (show.status && (item.status === "Approved" || item.status === "Draft")) {
      tags.appendChild(el("span", { "class": "nl-badge nl-badge-" + item.status.toLowerCase() }, item.status));
    }
    if (item.tier === "Foundational" || item.tier === "Recommended") {
      tags.insertBefore(el("span", { "class": "nl-tier nl-tier-" + item.tier.toLowerCase() }, item.tier), tags.firstChild);
    }
    if (tags.children.length) li.appendChild(tags);
    var extra = (item.includes || []).filter(function (x) { return !(x === "Learning path" && item.type === "Learning path"); });
    if (extra.length) li.appendChild(el("p", { "class": "nl-card-includes" }, "Includes: " + extra.map(function (x) { return x.toLowerCase(); }).join(" · ")));
    var plats = item.platforms || [];
    if (plats.length) {
      li.appendChild(el("p", { "class": "nl-card-includes nl-card-platforms" },
        plats[0] === "Vendor-neutral" ? "No product-specific steps" : "Hands-on steps for: " + plats.join(" · ")));
    }
    return li;
  }

  function load() {
    return fetch(new URL("catalog.json", HERE).href).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      return r.json();
    });
  }

  // ---------------------------------------------------------------- the catalog

  function browse(cat) {
    // Lab sets and video series are features of a resource, not cards of their own.
    var items = cat.items.filter(function (i) { return i.card !== false; });
    var DEFAULT_SORT = "plan";
    var state = { q: "", sort: DEFAULT_SORT };
    var topicOrder = cat.facets.topic;
    var groupOf = {};
    (cat.topic_groups || []).forEach(function (g, gi) { g.topics.forEach(function (t) { groupOf[t] = gi; }); });
    // An item sits under the first of its topics in the plan's order.
    function firstTopic(i) {
      var best = null;
      i.topics.forEach(function (t) { if (best === null || topicOrder.indexOf(t) < topicOrder.indexOf(best)) best = t; });
      return best;
    }
    GROUPS.forEach(function (g) { state[g.key] = []; });

    var params = new URLSearchParams(window.location.search);
    // Links from before learning paths, lab sets and video series stopped being types.
    var OLD_TYPES = { "Learning path": "Learning path", "Lab set": "Labs", "Video series": "Video" };
    params.getAll("type").forEach(function (v) {
      v.split(",").forEach(function (x) { if (OLD_TYPES[x.trim()]) params.append("includes", OLD_TYPES[x.trim()]); });
    });
    GROUPS.forEach(function (g) {
      params.getAll(g.key).forEach(function (v) {
        v.split(",").forEach(function (x) { x = x.trim(); if (x && cat.facets[g.key].indexOf(x) >= 0) state[g.key].push(x); });
      });
    });
    state.q = params.get("q") || "";
    state.sort = params.get("sort") || (state.q ? "relevance" : DEFAULT_SORT);

    var search = document.getElementById("nl-search");
    var sort = document.getElementById("nl-sort");
    var count = document.getElementById("nl-count");
    var cards = document.getElementById("nl-cards");
    var active = document.getElementById("nl-active");
    var facets = document.getElementById("nl-facets");
    search.value = state.q;
    sort.value = state.sort;

    function terms() { return state.q.toLowerCase().split(/\s+/).filter(Boolean); }

    function text(i) {
      return [i.title, i.description, i.type, i.level, i.status].concat(i.topics, i.subjects || [], i.roles).join(" ").toLowerCase();
    }
    items.forEach(function (i) {
      i._text = text(i); i._title = i.title.toLowerCase();
      i._topic = firstTopic(i);
      i._rank = topicOrder.indexOf(i._topic);
    });

    function score(i) {
      var t = terms();
      if (!t.length) return 1;
      var s = 0;
      for (var k = 0; k < t.length; k++) {
        if (i._text.indexOf(t[k]) < 0) return 0;
        s += i._title.indexOf(t[k]) >= 0 ? 3 : 1;
      }
      return s;
    }

    function passes(i, skip) {
      for (var k = 0; k < GROUPS.length; k++) {
        var g = GROUPS[k];
        if (g.key === skip || !state[g.key].length) continue;
        var vals = values(i, g);
        if (!state[g.key].some(function (v) { return vals.indexOf(v) >= 0; })) return false;
      }
      return true;
    }

    // The filter rail: one collapsible group per facet, checkboxes with counts.
    var boxes = {};
    GROUPS.forEach(function (g) {
      var details = el("details", { "class": "nl-facet", open: "" });
      var summary = el("summary", null, g.label);
      details.appendChild(summary);
      var fs = el("fieldset");
      fs.appendChild(el("legend", { "class": "visually-hidden" }, g.label));
      var list = el("ul", { "class": "nl-facet-list" });
      boxes[g.key] = {};
      var lastGroup = null;
      cat.facets[g.key].forEach(function (v, idx) {
        if (g.grouped && cat.topic_groups && groupOf[v] !== lastGroup) {
          lastGroup = groupOf[v];
          list.appendChild(el("li", { "class": "nl-facet-group", "aria-hidden": "true" }, cat.topic_groups[lastGroup].title));
        }
        var id = "nl-f-" + g.key + "-" + slug(v);
        var li = el("li", { "class": "nl-facet-item" });
        if (g.fold && idx >= g.fold) li.setAttribute("data-fold", "");
        var cb = el("input", { type: "checkbox", id: id, value: v });
        cb.checked = state[g.key].indexOf(v) >= 0;
        cb.addEventListener("change", function () {
          var arr = state[g.key];
          var at = arr.indexOf(v);
          if (cb.checked && at < 0) arr.push(v);
          if (!cb.checked && at >= 0) arr.splice(at, 1);
          update(true);
        });
        var lab = el("label", { "for": id });
        lab.appendChild(el("span", { "class": "nl-facet-name" }, v));
        var c = el("span", { "class": "nl-facet-count" });
        lab.appendChild(c);
        li.appendChild(cb);
        li.appendChild(lab);
        list.appendChild(li);
        boxes[g.key][v] = { box: cb, count: c, li: li };
      });
      fs.appendChild(list);
      if (g.fold && cat.facets[g.key].length > g.fold) {
        list.classList.add("nl-folded");
        var more = el("button", { type: "button", "class": "nl-linkbtn nl-more-btn", "aria-expanded": "false" }, "Show more");
        more.addEventListener("click", function () {
          var open = list.classList.toggle("nl-folded") === false;
          more.setAttribute("aria-expanded", String(open));
          more.textContent = open ? "Show fewer" : "Show more";
        });
        fs.appendChild(more);
      }
      details.appendChild(fs);
      facets.appendChild(details);
    });

    function writeUrl() {
      var p = new URLSearchParams();
      GROUPS.forEach(function (g) { state[g.key].forEach(function (v) { p.append(g.key, v); }); });
      if (state.q) p.set("q", state.q);
      if (state.sort !== (state.q ? "relevance" : DEFAULT_SORT)) p.set("sort", state.sort);
      var qs = p.toString();
      window.history.replaceState(null, "", window.location.pathname + (qs ? "?" + qs : "") + window.location.hash);
    }

    function total(i) { return (i.reading_minutes || 0) + (i.video_minutes || 0); }

    function sorted(list) {
      var by = state.sort;
      var typeOrder = cat.facets.type;
      return list.slice().sort(function (a, b) {
        if (by === "relevance") return (b._score - a._score) || typeOrder.indexOf(a.type) - typeOrder.indexOf(b.type) || a._title.localeCompare(b._title);
        if (by === "title") return shortTitle(a).localeCompare(shortTitle(b));
        if (by === "short") return (total(a) || 1e9) - (total(b) || 1e9) || a._title.localeCompare(b._title);
        if (by === "long") return total(b) - total(a) || a._title.localeCompare(b._title);
        if (by === "count") return (b.count || 0) - (a.count || 0) || a._title.localeCompare(b._title);
        if (by === "type") return typeOrder.indexOf(a.type) - typeOrder.indexOf(b.type) || a._title.localeCompare(b._title);
        return a._rank - b._rank || PLAN_TYPES.indexOf(a.type) - PLAN_TYPES.indexOf(b.type) || a._title.localeCompare(b._title);
      });
    }

    function chip(label, onRemove) {
      var li = el("li");
      var b = el("button", { type: "button", "class": "nl-chip nl-chip-remove", "aria-label": "Remove filter: " + label }, label + " ");
      b.appendChild(el("span", { "aria-hidden": "true" }, "×"));
      b.addEventListener("click", onRemove);
      li.appendChild(b);
      return li;
    }

    function update(push) {
      items.forEach(function (i) { i._score = score(i); });
      var matchQ = items.filter(function (i) { return i._score > 0; });
      var shown = sorted(matchQ.filter(function (i) { return passes(i, null); }));

      // Counts: how many results each option would give with the other groups' filters.
      GROUPS.forEach(function (g) {
        var base = matchQ.filter(function (i) { return passes(i, g.key); });
        cat.facets[g.key].forEach(function (v) {
          var n = base.filter(function (i) { return values(i, g).indexOf(v) >= 0; }).length;
          var b = boxes[g.key][v];
          b.count.textContent = String(n);
          b.box.checked = state[g.key].indexOf(v) >= 0;
          b.li.classList.toggle("nl-zero", n === 0 && !b.box.checked);
        });
      });

      cards.textContent = "";
      var show = { level: varies(shown, "level"), status: varies(shown, "status") };
      // In the plan's order, each step of the plan and each topic gets a heading.
      var heads = state.sort === "plan" && cat.topic_groups;
      var lastG = null, lastT = null;
      shown.forEach(function (i) {
        if (heads && groupOf[i._topic] !== lastG) {
          lastG = groupOf[i._topic];
          var g = cat.topic_groups[lastG];
          var gh = el("li", { "class": "nl-plan-step" });
          gh.appendChild(el("h3", { "class": "nl-plan-step-title" }, g.title));
          if (g.reason) gh.appendChild(el("p", { "class": "nl-plan-step-reason" }, g.reason));
          cards.appendChild(gh);
        }
        if (heads && i._topic !== lastT) {
          lastT = i._topic;
          if (cat.topic_groups[lastG].topics.length > 1) cards.appendChild(el("li", { "class": "nl-plan-topic" }, i._topic));
          // What this topic gates, and the page that says so (topic-order.yml gates).
          var gate = (cat.topic_groups[lastG].gates || {})[i._topic];
          if (gate) {
            var gl = el("li", { "class": "nl-plan-gate" }, gate.text + " ");
            gl.appendChild(el("a", { href: ROOT + gate.url }, "Why"));
            cards.appendChild(gl);
          }
        }
        cards.appendChild(card(i, show));
      });

      var n = shown.length;
      var filtered = state.q || GROUPS.some(function (g) { return state[g.key].length; });
      count.textContent = n + (n === 1 ? " result" : " results") + (filtered ? " of " + items.length : "");
      if (!n) cards.appendChild(el("li", { "class": "nl-empty" }, "Nothing matches. Remove a filter or try other words."));

      active.textContent = "";
      GROUPS.forEach(function (g) {
        state[g.key].forEach(function (v) {
          active.appendChild(chip(g.label + ": " + v, function () {
            state[g.key].splice(state[g.key].indexOf(v), 1);
            update(true);
          }));
        });
      });
      if (state.q) active.appendChild(chip("Search: " + state.q, function () { state.q = ""; search.value = ""; update(true); }));

      sitewide();
      if (push) writeUrl();
    }

    // Hand the words to the New Look's full-text search page (Pagefind).
    var swWrap = document.getElementById("nl-sitewide");
    var swLink = document.getElementById("nl-sitewide-link");
    function sitewide() {
      swWrap.hidden = !state.q;
      if (state.q) {
        swLink.textContent = "Search the full text of every page for “" + state.q + "”";
        swLink.href = new URL("search.html", HERE).href + "?q=" + encodeURIComponent(state.q);
      }
    }

    var timer;
    search.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        var had = !!state.q;
        state.q = search.value.trim();
        if (!had && state.q && state.sort === DEFAULT_SORT) { state.sort = "relevance"; sort.value = "relevance"; }
        if (had && !state.q && state.sort === "relevance") { state.sort = DEFAULT_SORT; sort.value = DEFAULT_SORT; }
        update(true);
      }, 150);
    });
    sort.addEventListener("change", function () { state.sort = sort.value; update(true); });
    document.getElementById("nl-clear").addEventListener("click", function () {
      GROUPS.forEach(function (g) { state[g.key] = []; });
      state.q = ""; search.value = "";
      state.sort = DEFAULT_SORT; sort.value = DEFAULT_SORT;
      update(true);
    });

    // Phones: the filter rail opens and closes from a button above the results.
    var toggle = document.getElementById("nl-filter-toggle");
    var rail = document.getElementById("nl-rail");
    toggle.addEventListener("click", function () {
      var open = rail.classList.toggle("nl-rail-open");
      toggle.setAttribute("aria-expanded", String(open));
    });

    update(false);
  }

  function start() {
    if (!document.getElementById("nl-browse")) return;
    load().then(browse).catch(function () {
      var target = document.getElementById("nl-count");
      if (target) target.textContent = "The catalog couldn't load. Every item is also listed on the Training, Books and Workbook Map pages.";
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
