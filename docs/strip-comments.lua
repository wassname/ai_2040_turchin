-- Drop HTML comments (provenance + TODO notes) from rendered output so the
-- LessWrong paste is clean. The .qmd keeps them; only the .md/.html lose them.
local function is_comment(el)
  return el.format == "html" and el.text:match("^%s*<!%-%-")
end

function RawBlock(el)
  if is_comment(el) then return {} end
end

function RawInline(el)
  if is_comment(el) then return {} end
end
