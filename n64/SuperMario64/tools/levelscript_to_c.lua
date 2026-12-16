-- Write a level's script.c from the Lua data file tools/levelscript_to_lua.py made.
--
-- Usage, from n64/SuperMario64/:  lua tools/levelscript_to_c.lua OUT/bob.lua > OUT/script.c
-- Each command is { "MACRO", { "label", value, ... }, ... }; a label of "" writes its
-- values with no /*label*/ comment. Numbers are written as decimal integers, strings as
-- their C text. An entry with a raw field (a preprocessor line, or text between
-- scripts) is written as it is. Part of github.com/billsix/imps
-- tasks/mario64-rom-data-to-open-formats.md.

local level = dofile(arg[1])

local function value_text(value)
  if math.type(value) == "integer" then
    return tostring(value)
  end
  return value
end

local function command_text(command)
  local groups = {}
  for index = 2, #command do
    local group = command[index]
    local values = {}
    for position = 2, #group do
      values[#values + 1] = value_text(group[position])
    end
    local joined = table.concat(values, ", ")
    if group[1] ~= "" then
      joined = "/*" .. group[1] .. "*/ " .. joined
    end
    groups[#groups + 1] = joined
  end
  return command[1] .. "(" .. table.concat(groups, ", ") .. "),"
end

io.write(level.preamble)
for _, script in ipairs(level.scripts) do
  if script.raw then
    io.write(script.raw, "\n")
  else
    local static = script.static and "static " or ""
    io.write(static, "const LevelScript ", script.name, "[] = {\n")
    for _, command in ipairs(script.commands) do
      if command.raw then
        io.write(command.raw, "\n")
      else
        io.write("    ", command_text(command), "\n")
      end
    end
    io.write("};\n\n")
  end
end
