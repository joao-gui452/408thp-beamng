-- Peugeot 408: abre e fecha portas, capo e porta-malas (gatilhos, teclas e menu radial).
-- Cada peca usa os advancedCouplerControl do Vivace; o capo tem duas travas, tratadas como uma so.

local M = {}
M.type = "auxiliary"

local pecas = {
  portaDE = {"door_FL_coupler"},
  portaDD = {"door_FR_coupler"},
  portaTE = {"door_RL_coupler"},
  portaTD = {"door_RR_coupler"},
  capo = {"hoodLatchCoupler", "hoodCatchCoupler"},
  portaMalas = {"tailgateCoupler"}
}

local menu = {
  {"portaDE", "Porta dianteira esquerda", "vehicleDoorsOpen"},
  {"portaDD", "Porta dianteira direita", "vehicleDoorsOpen"},
  {"portaTE", "Porta traseira esquerda", "vehicleDoorsOpen"},
  {"portaTD", "Porta traseira direita", "vehicleDoorsOpen"},
  {"capo", "Capô", "vehicleHood"},
  {"portaMalas", "Porta-malas", "vehicleTrunk"}
}

local ESPERA = 0.6 -- a trava nova so solta depois do empurrao; evita que um clique duplo se anule
local espera = {}
local menuRegistrado = false

local function travas(peca)
  local r = {}
  for _, nome in ipairs(pecas[peca] or {}) do
    local c = controller.getController(nome)
    if c and c.typeName == "advancedCouplerControl" then
      table.insert(r, c)
    end
  end
  return r
end

-- fechada = alguma trava ainda segura a peca
local function fechada(peca)
  for _, c in ipairs(travas(peca)) do
    local s = c.getGroupState()
    if s == "attached" or s == "desyncedAttached" then
      return true
    end
  end
  return false
end

local function abrir(peca)
  for _, c in ipairs(travas(peca)) do
    c.detachGroup()
  end
end

local function fechar(peca)
  for _, c in ipairs(travas(peca)) do
    c.tryAttachGroupImpulse()
  end
end

local function alternar(peca)
  if not pecas[peca] or espera[peca] then
    return
  end
  espera[peca] = ESPERA
  if fechada(peca) then
    abrir(peca)
  else
    fechar(peca)
  end
end

-- com qualquer peca aberta, fecha todas; com tudo fechado, abre todas
local function alternarTudo()
  if next(espera) then
    return
  end
  local algumaAberta = false
  for peca in pairs(pecas) do
    if #travas(peca) > 0 and not fechada(peca) then
      algumaAberta = true
    end
  end
  for peca in pairs(pecas) do
    if fechada(peca) ~= algumaAberta then
      espera[peca] = ESPERA
      if algumaAberta then
        fechar(peca)
      else
        abrir(peca)
      end
    end
  end
end

local function updateGFX(dt)
  for peca, t in pairs(espera) do
    espera[peca] = t > dt and t - dt or nil
  end
end

local function registrarMenu()
  if menuRegistrado or not core_quickAccess then
    return
  end
  menuRegistrado = true
  local raiz = "/root/playerVehicle/vehicleFeatures/"
  core_quickAccess.addEntry(
    {
      level = raiz,
      uniqueID = "p408Aberturas",
      title = "Portas, capô e porta-malas",
      icon = "vehicleDoorsOpen",
      priority = 60,
      ["goto"] = raiz .. "p408Aberturas/"
    }
  )
  core_quickAccess.addEntry(
    {
      level = raiz .. "p408Aberturas/",
      generator = function(entries)
        for i, m in ipairs(menu) do
          if #travas(m[1]) > 0 then
            table.insert(
              entries,
              {
                title = m[2],
                desc = "Abre ou fecha",
                icon = m[3],
                priority = i,
                uniqueID = "p408_" .. m[1],
                originalActionInfo = {level = raiz, uniqueID = "p408Aberturas"},
                onSelect = function()
                  alternar(m[1])
                  return {"reload"}
                end
              }
            )
          end
        end
        table.insert(
          entries,
          {
            title = "Abrir/fechar tudo",
            icon = "vehicleDoorsClose",
            priority = 7,
            uniqueID = "p408_tudo",
            originalActionInfo = {level = raiz, uniqueID = "p408Aberturas"},
            onSelect = function()
              alternarTudo()
              return {"reload"}
            end
          }
        )
      end
    }
  )
end

local function reset()
  espera = {}
end

local function init()
  espera = {}
  registrarMenu()
end

M.init = init
M.reset = reset
M.updateGFX = updateGFX

M.alternar = alternar
M.alternarTudo = alternarTudo
M.fechada = fechada

return M
