-- Keep one Markdown source usable on GitHub and in the generated HTML site.
function Header(header)
  -- GitHub drops the ideographic space after a section number. Pandoc adds
  -- a hyphen there. Keep both destinations for existing website bookmarks.
  local number = pandoc.utils.stringify(header.content):match("^([A-F%d]+%.%d[%d%.]*)　")
  if number then
    local previous = header.identifier
    local prefix = number:lower():gsub("%.", "")
    if previous:sub(1, #prefix + 1) == prefix .. "-" then
      header.identifier = prefix .. previous:sub(#prefix + 2)
      if FORMAT:match("^html") then
        header.content:insert(pandoc.Span({}, pandoc.Attr(previous)))
      end
    end
  end
  return header
end

function Link(link)
  if not FORMAT:match("^html") then
    return link
  end
  local target = link.target
  -- Preserve the editorial record, but keep private review links out of reader pages.
  if target:lower():match("^https?://chatgpt%.com/c/") then
    return link.content
  end
  if target:match("^https?://") or target:match("^mailto:") or target:match("^#") then
    return link
  end
  local path, fragment = target:match("^([^#]+)(#.*)$")
  if not path then
    path, fragment = target, ""
  end
  if path:match("%.md$") then
    link.target = path:gsub("%.md$", ".html") .. fragment
  elseif path:match("/$") then
    link.target = path .. "index.html" .. fragment
  end
  return link
end

-- Apply the reading layout to the whole book. Inspect top-level
-- blocks so notes, exercises and table cells keep their own indentation.
function Pandoc(doc)
  local title = doc.blocks[1]
  if not FORMAT:match("^html") or not title or title.t ~= "Header" then
    return
  end
  local name = pandoc.utils.stringify(title)
  local part, subtitle = name:match("^(企业进阶篇 第 %d+ 章)　(.+)$")
  if part then
    title.content = pandoc.Inlines({
      pandoc.Span({pandoc.Str(part)}, pandoc.Attr("", {"volume-number"})),
      pandoc.Str(subtitle)
    })
    local blocks = pandoc.Blocks({})
    for _, block in ipairs(doc.blocks) do
      if block.t == "Para" and #block.content == 1 and block.content[1].t == "Image" then
        local image = block.content[1]
        block.content[1] = pandoc.Link({image}, image.src, "打开原图")
      elseif block.t == "Para" and #block.content == 1 and block.content[1].t == "Emph"
          and pandoc.utils.stringify(block):match("^图%d+%-%d+") and #blocks > 0 then
        block = pandoc.Div({blocks:remove(), block}, {class = "chapter-display"})
      end
      blocks:insert(block)
    end
    return pandoc.Pandoc(blocks, doc.meta)
  end
  local chapter = tonumber(name:match("^第 (%d+) 章　"))
  local other = name == "前言" or name == "如何使用本书" or name == "后言"
      or name:match("^附录 [A-F]　")
  if not other and (not chapter or chapter < 1 or chapter > 39) then
    return
  end

  local blocks = pandoc.Blocks({})
  for _, block in ipairs(doc.blocks) do
    if block.t == "Para" and #block.content > 0 then
      local first, previous = block.content[1], blocks[#blocks]
      if first.t == "Image" then
        -- A tap on a narrow screen opens the original, zoomable SVG.
        block.content[1] = pandoc.Link({first}, first.src, "打开原图")
        block = pandoc.Div({block}, {class = "chapter-display"})
      elseif previous and previous.t == "Table"
          and pandoc.utils.stringify(block):match("^表 [A-F%d]+%-%d+　") then
        block = pandoc.Div({blocks:remove(), block}, {class = "chapter-display"})
      elseif (#block.content == 1 and first.t == "Strong")
          or (first.t == "Link" and block.content[#block.content].t == "Link") then
        block = pandoc.Div({block}, {class = "chapter-aside"})
      end
    end
    blocks:insert(block)
  end
  doc.blocks = {pandoc.Div(blocks, {class = "chapter-text"})}
  return doc
end
