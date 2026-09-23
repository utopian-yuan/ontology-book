-- Keep one Markdown source usable on GitHub and in the generated HTML site.
function Link(link)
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
