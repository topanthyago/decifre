--!nonstrict
local path = (noctalia.getenv("XDG_RUNTIME_DIR") or "") .. "/decifre-barra.json"
local last = nil
function update()
  local raw = noctalia.readFile(path) or ""
  if last == raw then return end
  last = raw
  local ok, v = pcall(noctalia.json.decode, raw)
  if not ok or type(v) ~= "table" then v = {} end
  noctalia.state.set("pad", v)
end
noctalia.setUpdateInterval(100)
update()
