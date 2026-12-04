-- Carga Nube Resonance en una pestaña nueva, renderiza cada caso y cierra la pestaña.
-- Uso: tests/run.sh (abre un REAPER propio con -newinst; escribe tests/out/*.wav y tests/out/log.txt)
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local ff = io.open(OUT .. "/fx.txt"); local FX = ff and ff:read("l") or "JS:Nube Resonance/nube_resonance.jsfx"; if ff then ff:close() end
local PRESET = 15
os.execute('mkdir -p "' .. OUT .. '"')
local logf = io.open(OUT .. "/log.txt", "w")
local function log(...) local t = {} for _, v in ipairs({...}) do t[#t+1] = tostring(v) end logf:write(table.concat(t, " "), "\n") logf:flush() end

-- {nombre, señal, parámetros (número de slider = valor), segundos}
local CASES = {
  -- contra el modelo en numpy
  {"m_def", "music.wav", {}, 8},
  {"m_deep", "music.wav", {[1] = 12, [2] = 80, [3] = 80}, 8},
  {"m_wide", "music.wav", {[1] = 9, [2] = 70, [3] = 0, [6] = 40}, 8},
  {"m_time", "808.wav", {[11] = 1, [6] = 30, [7] = 250, [13] = 2, [4] = 20, [5] = 200}, 8},
  {"m_both", "music.wav", {[11] = 2, [2] = 80}, 8},
  {"m_ms", "music.wav", {[12] = 1, [2] = 70}, 8},
  {"m_solom", "sideres.wav", {[12] = 2, [2] = 70}, 6},
  {"m_solos", "sideres.wav", {[12] = 3, [2] = 70}, 6},
  {"m_delta", "music.wav", {[14] = 1, [2] = 70}, 8},
  {"m_mix", "music.wav", {[9] = 50, [10] = -3, [2] = 70}, 8},
  {"m_low", "music.wav", {[13] = 0, [2] = 70}, 8},
  {"m_high", "music.wav", {[13] = 2, [2] = 70}, 8},
  {"m_tilt", "music.wav", {[8] = 2, [6] = 500, [7] = 12000, [2] = 60}, 8},
  {"m_fast", "pinkmove.wav", {[4] = 1, [5] = 10, [2] = 70}, 8},
  -- teoria
  {"null_d0", "music.wav", {[1] = 0}, 8},
  {"null_mix0", "music.wav", {[9] = 0, [2] = 100, [1] = 24}, 8},
  {"lat_low", "burst.wav", {[1] = 0, [13] = 0}},
  {"lat_norm", "burst.wav", {[1] = 0, [13] = 1}},
  {"lat_high", "burst.wav", {[1] = 0, [13] = 2}},
  {"res_on", "pinkres.wav", {}, 8},
  {"res_delta", "pinkres.wav", {[14] = 1}, 8},
  {"res_out", "pinkres.wav", {[6] = 150, [7] = 1200}, 8},
  {"pink_on", "pink.wav", {}, 8},
  {"move_on", "pinkmove.wav", {}, 8},
  {"side_solos", "sideres.wav", {[12] = 3}, 6},
  {"side_solom", "sideres.wav", {[12] = 2}, 6},
  {"silence", "silence.wav", {[2] = 100, [1] = 24}},
}
for p = 1, 16 do CASES[#CASES + 1] = {"preset" .. p, "music.wav", {[PRESET] = p}, 8} end

reaper.Main_OnCommand(40859, 0) -- nueva pestaña
reaper.GetSetProjectInfo(0, "PROJECT_SRATE", 48000, true)
reaper.GetSetProjectInfo(0, "PROJECT_SRATE_USE", 1, true)
reaper.InsertTrackAtIndex(0, false); local tr = reaper.GetTrack(0, 0)
local item = reaper.AddMediaItemToTrack(tr)
local take = reaper.AddTakeToMediaItem(item)
reaper.SetMediaItemInfo_Value(item, "D_POSITION", 0)
-- solo algunos casos: tests/out/only.txt con patrones separados por comas (REAPER no ve las variables de la terminal)
local of = io.open(OUT .. "/only.txt"); local only = of and of:read("l") or nil; if of then of:close() end
log("fx", FX)

for _, c in ipairs(CASES) do
  local name, src, params, secs = c[1], c[2], c[3], c[4] or 30
  local sel = not only
  if only then for pat in only:gmatch("[^,]+") do if name:find(pat) then sel = true end end end
  if sel then
    local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/" .. src)
    reaper.SetMediaItemTake_Source(take, s)
    reaper.SetMediaItemInfo_Value(item, "D_LENGTH", math.min(reaper.GetMediaSourceLength(s), secs))
    reaper.SetMediaItemInfo_Value(item, "D_FADEINLEN", 0); reaper.SetMediaItemInfo_Value(item, "D_FADEOUTLEN", 0)
    reaper.UpdateItemInProject(item)
    while reaper.TrackFX_GetCount(tr) > 0 do reaper.TrackFX_Delete(tr, 0) end
    local fx = reaper.TrackFX_AddByName(tr, FX, false, -1)
    if fx < 0 then log("ERROR no cargó el FX", FX) break end
    if params[PRESET] then reaper.TrackFX_SetParam(tr, fx, PRESET - 1, params[PRESET]) end
    for s_, v in pairs(params) do
      if s_ ~= PRESET then reaper.TrackFX_SetParam(tr, fx, s_ - 1, v) end
    end
    local file = OUT .. "/" .. name .. ".wav"
    os.remove(file)
    reaper.GetSetProjectInfo(0, "RENDER_SETTINGS", 0, true)
    reaper.GetSetProjectInfo(0, "RENDER_BOUNDSFLAG", 1, true)
    reaper.GetSetProjectInfo(0, "RENDER_SRATE", 48000, true)
    reaper.GetSetProjectInfo(0, "RENDER_CHANNELS", 2, true)
    reaper.GetSetProjectInfo(0, "RENDER_TAILFLAG", 0, true)
    reaper.GetSetProjectInfo_String(0, "RENDER_FORMAT", "ZXZhdyAAAQ==", true)   -- wav float 32 (sin recorte en 0 dBFS)
    reaper.GetSetProjectInfo_String(0, "RENDER_FILE", OUT, true)
    reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", name, true)
    reaper.Main_OnCommand(42230, 0)
    local vals = {}
    for k = 1, 15 do vals[#vals + 1] = string.format("%d=%.10g", k, reaper.TrackFX_GetParam(tr, fx, k - 1)) end
    log("caso", name, src, table.concat(vals, " "))
  end
end
reaper.Main_SaveProjectEx(0, OUT .. "/_tmp_test.rpp", 0)
reaper.Main_openProject("noprompt:" .. OUT .. "/_tmp_test.rpp")
reaper.Main_OnCommand(40860, 0) -- cerrar pestaña
log("done")
logf:close()
