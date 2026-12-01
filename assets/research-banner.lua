-- The page's status, shown to readers (HTML only). One label per page, worked
-- out by scripts/page_status.py from the owner's review (`review-status` and the
-- review gate, scripts/source_watch/review_gate.py), then the edition (`status:`),
-- then the older `research-status`, so a reviewed page can never say "Draft".
-- scripts/newlook/build_context.py writes it into _newlook/context/<page>.json
-- as "status": {label, tone, text, reviewed}. This filter:
--   * sets `fmw-status`, which assets/partials/title-block.html shows after the
--     eyebrow above the title ("Implementation guide · Reviewed 2026-11-29");
--   * puts a short status callout at the top of the page when the status has
--     text: Draft, Awaiting review, Changed since review, or a review more than
--     90 days old (scripts/source_watch/review_dates.py lists those weekly).
-- On a page with a status, `research-type` sets the eyebrow ("Implementation guide").
-- A page without a status is left alone.

local stringify = pandoc.utils.stringify

local TYPE = {
  ["explainer"] = "Explainer",
  ["product deep dive"] = "Product deep dive",
  ["implementation guide"] = "Implementation guide",
  ["training module"] = "Training module",
  ["external learning path"] = "External learning path",
  ["reference"] = "Reference",
  ["evaluation"] = "Evaluation",
}

local status -- {label, tone, text, reviewed}, or nil

local function load_status()
  local dir = quarto.project.directory
  local input = quarto.doc.input_file
  if dir == nil or input == nil then return nil end
  dir = dir:gsub("\\", "/")
  input = input:gsub("\\", "/")
  local f = io.open(dir .. "/_newlook/context/" .. input:sub(#dir + 2) .. ".json", "r")
  if f == nil then return nil end
  local text = f:read("a")
  f:close()
  local ok, data = pcall(pandoc.json.decode, text, false)
  if ok and type(data) == "table" and type(data["status"]) == "table" then return data["status"] end
  return nil
end

function Meta(meta)
  if not quarto.doc.is_format("html") then return nil end
  status = load_status()
  if status ~= nil and status["label"] then
    if meta["research-type"] ~= nil then
      local t = stringify(meta["research-type"])
      meta["fmw-eyebrow"] = pandoc.Inlines(TYPE[t:lower()] or t)
    end
    local label = status["label"]
    if label == "Reviewed" and status["reviewed"] and status["reviewed"] ~= "" then
      label = label .. " " .. status["reviewed"]
    end
    meta["fmw-status"] = pandoc.Inlines(label)
  end
  return meta
end

function Pandoc(doc)
  if status == nil or not quarto.doc.is_format("html") then return nil end
  local text = status["text"]
  if text == nil or text == "" then return nil end
  local callout = pandoc.Div(
    { pandoc.Header(2, "Status — " .. status["label"]), pandoc.Para(pandoc.Str(text)) },
    { class = status["tone"] == "warning" and "callout-warning" or "callout-note" }
  )
  table.insert(doc.blocks, 1, callout)
  return doc
end

return {
  { Meta = Meta },
  { Pandoc = Pandoc },
}
