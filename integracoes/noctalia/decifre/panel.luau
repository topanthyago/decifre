--!nonstrict
local opened = false
local page = 1
local render
local function run(cmd)
  noctalia.runAsync({noctalia.expandPath("~/decifre/decifre"),cmd},function(r)
    if r.exitCode ~= 0 then noctalia.notifyError("Decifre","Retire os dedos do touchpad e tente de novo.") end
  end,12000)
end
local function label(text, size, color, bold, width)
  return ui.label({text=text,fontSize=size or 14,color=color or "on_surface",fontWeight=bold and "bold" or "normal",width=width})
end
local function button(text,cmd,selected)
  return ui.button({text=text,variant=selected and "primary" or "secondary",flexGrow=1,height=37,
    onClick=function() run(cmd) end})
end
local function step(key,sign)
  return ui.button({glyph=sign == "+" and "plus" or "minus",width=32,height=30,variant="ghost",
    onClick=function() run("--ajuste:" .. key .. ":" .. sign) end})
end
local function setting(title,subtitle,key,value)
  return ui.row({height=52,gap=8,align="center"},{
    ui.column({gap=1,flexGrow=1},{label(title,15,nil,true),label(subtitle,13,"on_surface_variant")}),
    step(key,"-"),label(value,15,"primary",true,72),step(key,"+")
  })
end
local function mapping(icon,key,value)
  return ui.row({height=45,gap=4,width=294,align="center",fill="surface_container",radius=10,paddingHorizontal=8},{
    ui.row({width=5},{}),label(icon,16,"primary",true,32),step(key,"-"),label(value,13,nil,true,158),step(key,"+")
  })
end
render = function(v)
  if not opened then return end
  v = v or {}
  local s = v.settings or {}
  local actions = v.actions or {}
  local status = v.training and "Treino sem saída" or ({dj="DJ",swipe="Swipe",ponteiro="Ponteiro",desligado="Desligado"})[v.mode] or "Inativo"
  local rows = {
    ui.row({height=34,align="center",gap=14},{
      label("Decifre",24,nil,true),label(status,15,"primary",true),
      ui.row({flexGrow=1},{}),
      ui.button({glyph="x",variant="ghost",onClick=function() panel.close() end})
    }),
    ui.row({gap=8},{
      button("Swipe","--swipe",v.mode=="swipe"),button("Ponteiro","--ponteiro",v.mode=="ponteiro"),
      button("DJ","--dj",v.mode=="dj"),button("Desligado","--desligado",v.mode=="desligado")
    }),
    ui.row({gap=8},{
      button(v.preview and "Ocultar prévia" or "Mostrar prévia","--previa",v.preview),
      button(v.training and "Sair do treino" or "Treinar sem digitar","--treino",v.training),
      button(s.gestures and "Gestos ativos" or "Ativar gestos","--gestos",s.gestures)
    }),
    label("Copilot alterna. Duas vezes abre o DJ. Ctrl + Copilot desliga ou retoma.",13,"on_surface_variant"),
    ui.row({gap=8},{
      ui.button({text="Distâncias e mouse",variant=page==1 and "primary" or "ghost",flexGrow=1,
        onClick=function() page=1; render(noctalia.state.get("pad")) end}),
      ui.button({text="Ações dos gestos",variant=page==2 and "primary" or "ghost",flexGrow=1,
        onClick=function() page=2; render(noctalia.state.get("pad")) end})
    })
  }
  if not v.mode then
    table.insert(rows, label("Escolha um modo para iniciar o Decifre.",15))
  elseif page==1 then
    table.insert(rows,setting("Dois dedos juntos","Toque para clicar. Pressione e mova para arrastar.","near",s.near .. " mm"))
    table.insert(rows,setting("Dois dedos bem afastados","Deslize para rolar o conteúdo.","wide",s.wide .. " mm"))
    table.insert(rows,setting("Distância do gesto","Entre as duas faixas, deslize e solte para navegar.","travel",s.travel .. " mm"))
    table.insert(rows,setting("Velocidade do mouse","Pixels de movimento por milímetro percorrido.","gain",s.gain .. " px"))
    table.insert(rows,label("Toque com separação média para o botão direito. Três dedos cancelam.",13,"on_surface_variant"))
  else
    for _,pair in ipairs({{"←","w","→","e"},{"↑","n","↓","s"},{"↖","nw","↗","ne"},{"↙","sw","↘","se"},{"⇥⇤","in","⇤⇥","out"}}) do
      table.insert(rows,ui.row({gap=10},{mapping(pair[1],pair[2],actions[pair[2]]),mapping(pair[3],pair[4],actions[pair[4]])}))
    end
    table.insert(rows,label("Feche ou abra a pinça para usar a última linha. Altere as ações com − e +.",13,"on_surface_variant"))
  end
  table.insert(rows,ui.row({gap=12,align="center"},{
    label("Shift + Super + F8  ·  Prévia      Alt + Super + F8  ·  Treino",13,"on_surface_variant"),
    ui.row({flexGrow=1},{}),ui.button({text="Restaurar padrões",variant="ghost",onClick=function() run("--padrao") end})
  }))
  panel.render(ui.column({padding=24,gap=11,fill="surface",flexGrow=1},rows))
end
function onOpen() opened=true; render(noctalia.state.get("pad")) end
function onClose() opened=false end
noctalia.state.watch("pad",render)
