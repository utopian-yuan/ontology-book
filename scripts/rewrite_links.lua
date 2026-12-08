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
  if target:match("^https?://") or target:match("^mailto:") or target:match("^#") then
    return link
  end
  local path, fragment = target:match("^([^#]+)(#.*)$")
  if not path then
    path, fragment = target, ""
  end
  if path:match("%.md$") then
    link.target = path:gsub("%.md$", ".html") .. fragment
  end
  return link
end
