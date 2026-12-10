-- Select a format-appropriate derivative for every SVG diagram.
-- PDF figures are rendered as non-floating blocks with their caption so a page
-- break cannot separate a figure from its explanation.

local function map_source(src)
  if not src:match("%.svg$") then
    return src
  end
  local extension = "svg"
  if FORMAT == "latex" then
    extension = "pdf"
  elseif FORMAT == "docx" then
    extension = "png"
  end
  return src:gsub("%.svg$", "." .. extension)
end

function Image(el)
  el.src = map_source(el.src)
  return el
end

function Pandoc(doc)
  if FORMAT ~= "latex" then
    return nil
  end
  local output = pandoc.Blocks({})
  local blocks = doc.blocks
  local index = 1
  while index <= #blocks do
    local block = blocks[index]
    if block.t == "Para" and #block.content == 1 and block.content[1].t == "Image" then
      local image = block.content[1]
      local source = map_source(image.src)
      local caption = nil
      local following = blocks[index + 1]
      if following and following.t == "Para" then
        local text = pandoc.utils.stringify(following)
        if text:match("^Figure%s+%d+%.%d+") then
          caption = pandoc.write(
            pandoc.Pandoc({pandoc.Plain(following.content)}),
            "latex"
          ):gsub("%s+$", "")
          index = index + 1
        end
      end
      local latex = {
        "\\begin{center}",
        "\\begin{minipage}{\\linewidth}",
        "\\centering",
        "\\adjustbox{max width=\\linewidth,max totalheight=0.70\\textheight}{\\includegraphics{" .. source .. "}}",
      }
      if caption and caption ~= "" then
        latex[#latex + 1] = "\\par\\vspace{0.55em}"
        latex[#latex + 1] = "{\\small " .. caption .. "}"
      end
      latex[#latex + 1] = "\\end{minipage}"
      latex[#latex + 1] = "\\end{center}"
      output:insert(pandoc.RawBlock("latex", table.concat(latex, "\n")))
    else
      output:insert(block)
    end
    index = index + 1
  end
  return pandoc.Pandoc(output, doc.meta)
end
