--!nonstrict
local function t(en, pt)
  return (noctalia.state.get("pad") or {}).language == "pt-BR" and pt or en
end
local function render(v)
  v = v or {}
  local names = {dj="DJ", swipe="Swipe", ponteiro=t("Pointer", "Ponteiro"), desligado=t("Off", "Desligado")}
  local name = v.training and t("Practice", "Treino") or names[v.mode] or t("Start", "Iniciar")
  local color = v.training and "#FFC673" or v.mode == "swipe" and "#76EAD0" or
    v.mode == "dj" and "#FFB66F" or v.mode == "ponteiro" and "#9EC6FF" or "outline"
  local content = {}
  for row,count in ipairs({10,9,7}) do
    local keys = {}
    for i=1,count do
      local lit = table.find(v.regions or {},(row-1)*10+i) ~= nil
      local fill = lit and "#FFC673" or ((v.regions and #v.regions > 0) and "outline" or color)
      table.insert(keys,ui.row({width=3,height=4,radius=1,fill=fill},{}))
    end
    table.insert(content,ui.row({gap=1,justify="center",width=40,height=4},keys))
  end
  local items = {
    ui.column({width=40,gap=2,align="center",justify="center"},content),
    ui.row({width=5,height=v.preview and 16 or 5,radius=2,fill=color},{})
  }
  local width = 56
  if barWidget.outputName() == "eDP-1" then
    local indicator = v.mode == "dj" and "DJ" or v.kind == "symbols" and (v.symbol ~= "" and v.symbol or "123  /  ?")
      or v.caseMode == "caps" and "CAPS" or v.caseMode == "shift" and "Shift"
    if indicator then
      table.insert(items, ui.label({text=indicator,width=65,fontSize=15,fontWeight="bold",color=color}))
      width += 69
    end
  end
  barWidget.render(ui.row({height=34,width=width,gap=4,align="center",justify="center"},items))
  barWidget.setTooltip("Decifre · " .. name .. t("\nClick for settings   ·   Right-click to toggle the preview","\nClique para ajustar   ·   Botão direito para mostrar ou ocultar a prévia"))
end
function onClick() noctalia.togglePanel("laptopan/decifre:panel") end
function onRightClick()
  noctalia.runAsync({noctalia.expandPath("~/decifre/decifre"),"--previa"},function() end)
end
noctalia.state.watch("pad",render)
render(noctalia.state.get("pad"))
