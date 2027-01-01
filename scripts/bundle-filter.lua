-- Pandoc Lua filter for the site's Word bundles (scripts/build_bundles.py).
--
-- Bundles are built by passing the source Markdown straight to pandoc. The
-- pages are written for the website, so web-only pieces are dropped or
-- flattened for a single Word document:
--   * Quarto listing placeholders render empty outside Quarto, so they are
--     removed together with the heading that introduces them. Their ids come
--     from the pages' front matter (BUNDLE_LISTING_IDS).
--   * "Continue the series" and "Continue the book" callouts are removed. In "Download ..." callouts
--     the heading and the paragraph with the download link are removed; the
--     callout is kept only if other text remains.
--   * Quarto conditional content: `.content-visible when-format="docx"` is
--     kept, content meant only for other formats is dropped.
--   * A callout's `title` attribute becomes a bold first line. So does a heading that
--     titles a callout, which keeps it out of the contents list; its anchor stays, so links
--     to it work. A chapter's closing section (CLOSING) keeps its heading.
--   * Links to other site pages or files cannot resolve inside a downloaded
--     .docx, so relative links become plain text. External links and links
--     to headings (#...) are kept.
--   * Images are pointed at Word-ready copies (BUNDLE_IMAGE_MAP).
--   * Footnotes become chapter endnotes: each chapter (a level-1 heading)
--     ends with a "Notes" section, numbered from 1 per chapter, and each
--     reference is a superscript number linked to its note. A note cited
--     more than once in a chapter is listed once.
--   * With BUNDLE_NOTES=book, the notes of every chapter go into one "Notes"
--     section at the end of the file instead, under a heading for each
--     chapter. The numbers stay the same, so a citation such as "Chapter 04,
--     note 12" is right in either layout, and each note links back to the text.
--   * With BUNDLE_REVISIONS=appendix, the "Version and revision history"
--     section moves from the front of the book to its last appendix, and the
--     version goes on the cover.
--   * With BUNDLE_OPENERS=page, each chapter and appendix opens on a page of
--     its own: a large number or letter, the title, the one-line summary and
--     "In this chapter". build_bundles.py (book_layout) turns the marker after
--     it into the page break and defines the styles.

local listing_ids = {}
for id in (os.getenv("BUNDLE_LISTING_IDS") or "chapters,book-chapters"):gmatch("[^,]+") do
  listing_ids[id] = true
end

local function has_class(el, pattern)
  for _, c in ipairs(el.classes) do
    if c:match(pattern) then return true end
  end
  return false
end

local function is_listing(block)
  return block.t == "Div" and listing_ids[block.identifier] == true
end

local function callout_title(block)
  local title = block.attributes["title"]
  if title then return title end
  local first = block.content[1]
  if first and first.t == "Header" then return pandoc.utils.stringify(first) end
  return ""
end

local function is_external(target)
  return target:match("^%a[%w+.-]*:") ~= nil
end

local function mentions_download(block)
  local found = false
  block:walk({
    Link = function(l)
      if l.target:match("downloads/") or l.target:match("%.docx$") or l.target:match("%.zip$") then
        found = true
      end
    end,
    Str = function(s)
      if s.text:match("[Bb]undle%.docx") then found = true end
    end,
  })
  return found
end

local function format_matches(value)
  if not value then return nil end
  for f in value:gmatch("[^%s,]+") do
    if f == "docx" or f == "word" then return true end
  end
  return false
end

-- Returns nil to drop the block, or the (possibly changed) block.
local function transform(block)
  if block.t ~= "Div" then return block end
  if is_listing(block) then return nil end
  -- Quarto conditional content
  if has_class(block, "^content%-visible$") then
    local when, unless = format_matches(block.attributes["when-format"]), format_matches(block.attributes["unless-format"])
    if when == false or unless == true then return nil end
  elseif has_class(block, "^content%-hidden$") then
    local when, unless = format_matches(block.attributes["when-format"]), format_matches(block.attributes["unless-format"])
    if when == true or (when == nil and unless == nil) or unless == false then return nil end
  end
  if has_class(block, "^callout") then
    local title = callout_title(block)
    if title:match("^Continue the series") or title:match("^Continue the book") then return nil end
    if title:match("^Download") then
      local kept = pandoc.List()
      for i, b in ipairs(block.content) do
        if not (i == 1 and b.t == "Header") and not mentions_download(b) then kept:insert(b) end
      end
      if #kept == 0 then return nil end
      block.content = kept
      block.attributes["title"] = nil
      return block
    end
    if block.attributes["title"] then
      block.content:insert(1, pandoc.Para({ pandoc.Strong(pandoc.Inlines(block.attributes["title"])) }))
      block.attributes["title"] = nil
    end
  end
  return block
end

local function filter_blocks(blocks)
  local out = pandoc.List()
  local i = 1
  while i <= #blocks do
    local b = blocks[i]
    local nextb = blocks[i + 1]
    if b.t == "Header" and nextb and is_listing(nextb) then
      i = i + 2                       -- heading + empty listing
    else
      local t = transform(b)
      if t then out:insert(t) end
      i = i + 1
    end
  end
  return out
end

local image_map = {}
local map_path = os.getenv("BUNDLE_IMAGE_MAP")
if map_path then
  local fh = io.open(map_path, "r")
  if fh then
    image_map = pandoc.json.decode(fh:read("a")) or {}
    fh:close()
  end
end

-- Absolute path with "." and ".." collapsed and "/" as the separator, the
-- form build_bundles.py writes its map keys in. On Windows pandoc hands over
-- "C:\...\page-dir/../img.png", so backslashes are converted and a drive
-- letter counts as absolute.
local function absolute(path)
  path = path:gsub("\\", "/")
  local function is_abs(p) return p:sub(1, 1) == "/" or p:match("^%a:/") ~= nil end
  if not is_abs(path) then
    path = pandoc.system.get_working_directory():gsub("\\", "/") .. "/" .. path
  end
  local drive = path:match("^(%a:)/")
  local parts = {}
  for seg in path:sub(drive and 3 or 1):gmatch("[^/]+") do
    if seg == ".." then
      table.remove(parts)
    elseif seg ~= "." then
      table.insert(parts, seg)
    end
  end
  return (drive or "") .. "/" .. table.concat(parts, "/")
end

local function unescape(s)
  return (s:gsub("%%(%x%x)", function(h) return string.char(tonumber(h, 16)) end))
end

local function Image(el)
  if el.src:match("^data:") then return el end
  local mapped = image_map[absolute(unescape(el.src))]
  if mapped then el.src = mapped end
  return el
end

local function Link(el)
  local target = el.target or ""
  if target:sub(1, 1) == "#" or is_external(target) then return nil end
  return el.content
end

local function Pandoc(doc)
  -- Inner divs first, so nested listings and callouts are handled too.
  doc = doc:walk({ Div = function(d) d.content = filter_blocks(d.content); return d end })
  doc.blocks = filter_blocks(doc.blocks)
  return doc
end

-- The version history as the book's last appendix, with the version on the cover.
local function Revisions(doc)
  if os.getenv("BUNDLE_REVISIONS") ~= "appendix" then return nil end
  local kept, moved, taking, last = pandoc.Blocks({}), pandoc.Blocks({}), false, nil
  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" then
      if block.level == 2 and block.identifier == "version-history" then
        taking = true
      elseif taking and block.level <= 2 then
        taking = false
      end
      if block.level == 1 then
        last = pandoc.utils.stringify(block.content):match("^Appendix (%u)%f[%W]") or last
      end
    end
    (taking and moved or kept):insert(block)
  end
  if #moved == 0 then return nil end
  local letter = last and string.char(last:byte() + 1) or "A"
  local title = "Appendix " .. letter .. " — " .. pandoc.utils.stringify(moved[1].content)
  moved[1] = pandoc.Header(1, { pandoc.Str(title) }, moved[1].attr)
  local version = pandoc.utils.stringify(moved[2] or "")
  local number, edition, day = version:match("^Version ([%d.]+), in edition ([%d.]+) %((.-)%)")
  if number then
    doc.meta.date = pandoc.Inlines("Version " .. number .. " · Edition " .. edition .. " · " .. day)
  end
  kept:extend(moved)
  doc.blocks = kept
  return doc
end

local OPENER_END = "<!--fmw-opener-end-->"

local function styled(name, blocks)
  return pandoc.Div(blocks, pandoc.Attr("", {}, { ["custom-style"] = name }))
end

-- The opening page of each chapter and appendix. It runs from the title through the
-- "In this chapter" callout, plus a dependency-chain line right after it. A chapter
-- without that callout only starts on a new page.
local LEAD_WORDS, OPENER_WORDS, RUN_ON_WORDS = 150, 260, 350

local function word_count(block)
  local n = 0
  -- a note's text prints with the notes, not here
  block:walk({ Note = function() return {} end }):walk({ Str = function() n = n + 1 end })
  return n
end

local function has_image(block)
  local found = false
  block:walk({ Image = function() found = true end })
  return found
end

local function Openers(doc)
  if os.getenv("BUNDLE_OPENERS") ~= "page" then return nil end
  local function is_in_this(b)
    return b.t == "Header" and pandoc.utils.stringify(b.content):match("^In this %a+$") ~= nil
  end
  local out, blocks, i = pandoc.Blocks({}), doc.blocks, 1
  while i <= #blocks do
    local b = blocks[i]
    local text = b.t == "Header" and b.level == 1 and pandoc.utils.stringify(b.content) or ""
    local mark = text:match("^Chapter (%d+) ") or text:match("^Appendix (%u) ")
    if not mark then
      out:insert(b)
      i = i + 1
    else
      -- find the callout before the chapter's first section
      local at
      for j = i + 1, math.min(i + 6, #blocks) do
        local c = blocks[j]
        if c.t == "Header" then break end
        if c.t == "Div" and c.content[1] and is_in_this(c.content[1]) then at = j break end
      end
      out:insert(styled("Chapter Number", { pandoc.Para({ pandoc.Str(mark) }) }))
      out:insert(b)
      i = i + 1
      if at then
        while i < at do
          out:insert(blocks[i].t == "Para" and styled("Chapter Summary", { blocks[i] }) or blocks[i])
          i = i + 1
        end
        local inside = pandoc.Blocks({})
        for k, c in ipairs(blocks[at].content) do
          if k == 1 then
            inside:insert(styled("Chapter Label", { pandoc.Para(c.content) }))
          else
            inside:insert(c)
          end
        end
        out:extend(inside)
        i = at + 1
        while blocks[i] and blocks[i].t == "BlockQuote" do
          out:insert(blocks[i])
          i = i + 1
        end
        -- A short lead before the first section or figure stays on the opening page: on a page of
        -- its own it would stand alone above whatever moves to the page after.
        local j, words = i, 0
        while blocks[j] and (blocks[j].t == "Para" or blocks[j].t == "BulletList") and not has_image(blocks[j]) do
          words = words + word_count(blocks[j])
          j = j + 1
        end
        -- A longer lead that ends at a figure starts on the opening page and runs on, with no page
        -- break, so its last lines share the figure's page.
        local short = words <= LEAD_WORDS and words + word_count(pandoc.Div(inside)) <= OPENER_WORDS
        local runs_on = not short and words <= RUN_ON_WORDS and blocks[j] and has_image(blocks[j])
        if blocks[j] and (short or runs_on) then
          while i < j do
            out:insert(blocks[i])
            i = i + 1
          end
        end
        if not runs_on then out:insert(pandoc.RawBlock("openxml", OPENER_END)) end
      end
    end
  end
  doc.blocks = out
  return doc
end

-- Callout titles. Runs after Openers, which looks for the "In this chapter" heading.
local CLOSING = { ["What this chapter establishes"] = true, ["Key takeaways"] = true }

local function CalloutTitles(block)
  if not has_class(block, "^callout") then return nil end
  local first = block.content[1]
  if not first or first.t ~= "Header" or CLOSING[pandoc.utils.stringify(first.content)] then return nil end
  block.content[1] = pandoc.Para({ pandoc.Span({ pandoc.Strong(first.content) }, pandoc.Attr(first.identifier)) })
  return block
end

-- Chapter endnotes. Runs last, after links are flattened, so the links to
-- the notes survive.
local function Endnotes(doc)
  local out = pandoc.Blocks({})
  local at_end = os.getenv("BUNDLE_NOTES") == "book"
  local book = pandoc.Blocks({})
  local chapter, notes, seen, title = 0, {}, {}, "Front matter"

  local function anchor(n) return "note-" .. chapter .. "-" .. n end

  local function flush()
    if #notes == 0 then return end
    local where, heading = out, "Notes"
    if at_end then where, heading = book, title end
    -- Level 3 at the end of a book, so the contents list doesn't name every chapter twice.
    where:insert(pandoc.Header(at_end and 3 or 2, { pandoc.Str(heading) }, pandoc.Attr("", { "unnumbered" })))
    local items = {}
    for n, blocks in ipairs(notes) do
      if at_end and #blocks > 0 and blocks[#blocks].content then
        blocks[#blocks].content:extend({ pandoc.Space(),
          pandoc.Link({ pandoc.Str("Back") }, "#" .. anchor(n) .. "-ref") })
      end
      items[n] = { pandoc.Div(blocks, pandoc.Attr(anchor(n))) }
    end
    where:insert(pandoc.OrderedList(items))
    notes, seen = {}, {}
  end

  for _, block in ipairs(doc.blocks) do
    if block.t == "Header" and block.level == 1 then
      flush()
      chapter = chapter + 1
      title = pandoc.utils.stringify(block.content)
    end
    out:insert(block:walk({
      Note = function(note)
        local key = pandoc.utils.stringify(note.content)
        local n = seen[key]
        local first = not n
        if not n then
          table.insert(notes, note.content)
          n = #notes
          seen[key] = n
        end
        local link = pandoc.Link({ pandoc.Str(tostring(n)) }, "#" .. anchor(n))
        if at_end and first then
          return pandoc.Superscript({ pandoc.Span({ link }, pandoc.Attr(anchor(n) .. "-ref")) })
        end
        return pandoc.Superscript({ link })
      end,
    }))
  end
  flush()
  if #book > 0 then
    out:insert(pandoc.Header(1, { pandoc.Str("Notes") }, pandoc.Attr("book-notes", { "unnumbered" })))
    out:extend(book)
  end
  doc.blocks = out
  return doc
end

-- Passes, in order. Block removal runs first so that download callouts are
-- still recognised by their links; links are flattened to text afterwards.
-- (In a single filter pandoc visits inlines before Pandoc, so the links were
-- already gone and link-only paragraphs such as "One chapter at a time: 00 ·
-- 01 · ..." survived as bare numbers.)
return {
  { Pandoc = Pandoc },
  { Image = Image, Link = Link },
  { Pandoc = Revisions },
  { Pandoc = Openers },
  { Div = CalloutTitles },
  { Pandoc = Endnotes },
}
