-- Corre en un REAPER PROPIO (-newinst; lo lanza tests/ui.py): pista con 20 s de musica (fader en -inf, no suena),
-- Nube Resonance (el de tests/out/fx.txt) con un preset, ventana flotante y reproduccion en loop. Queda escuchando:
-- tests/out/cmd.txt = "N dump" -> escribe los parametros en tests/out/dump.txt con "seq N" al final;
-- "N set slider valor" -> pone un slider (para preparar casos sin clics). Se cierra matando el proceso.
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local ff = io.open(OUT .. "/fx.txt"); local FX = ff and ff:read("l") or "JS:Nube Resonance/nube_resonance.jsfx"; if ff then ff:close() end
local o = io.open(OUT .. "/demo_opts.txt"); local OPTS = {}
if o then for w in o:read("a"):gmatch("%S+") do OPTS[#OPTS + 1] = tonumber(w) end o:close() end
local AUDIO = ROOT .. "/signals/music.wav"
local tr, fx
-- se arma con defer, cuando REAPER termino de arrancar (si no, el proyecto inicial pisa la pestaña)
local function setup()
reaper.Main_OnCommand(40859, 0)
reaper.InsertTrackAtIndex(0, false); tr = reaper.GetTrack(0, 0)
reaper.SetMediaTrackInfo_Value(tr, "D_VOL", 0)
local item = reaper.AddMediaItemToTrack(tr); local take = reaper.AddTakeToMediaItem(item)
local src = reaper.PCM_Source_CreateFromFile(AUDIO); reaper.SetMediaItemTake_Source(take, src)
reaper.SetMediaItemInfo_Value(item, "D_LENGTH", reaper.GetMediaSourceLength(src))
fx = reaper.TrackFX_AddByName(tr, FX, false, -1)
if OPTS[1] then reaper.TrackFX_SetParam(tr, fx, 14, OPTS[1]) end
reaper.TrackFX_Show(tr, fx, 3)
reaper.GetSet_LoopTimeRange(true, true, 0, reaper.GetMediaSourceLength(src), false)
reaper.SetEditCurPos(0, false, false); reaper.GetSetRepeat(1); reaper.OnPlayButton()
local f = io.open(OUT .. "/ui.txt", "w"); f:write("fx ", fx, "\ndone\n"); f:close()
end
local last, t0, ready, beat = -1, reaper.time_precise(), false, 0
local function loop()
  local now = reaper.time_precise()
  if not ready then
    if now - t0 > 3 then ready = true; setup() end
    reaper.defer(loop); return
  end
  if now - beat > 1 then beat = now; local h = io.open(OUT .. "/latido.txt", "w"); h:write(now, "\n"); h:close() end
  local c = io.open(OUT .. "/cmd.txt")
  if c then
    local line = c:read("l") or ""; c:close()
    local n, what, a, b = line:match("^(%d+) (%S+) ?(%S*) ?(%S*)")
    n = tonumber(n)
    if n and n ~= last then
      last = n
      if what == "set" then reaper.TrackFX_SetParam(tr, fx, tonumber(a) - 1, tonumber(b)) end
      local t = {}
      for p = 0, reaper.TrackFX_GetNumParams(tr, fx) - 1 do
        t[#t + 1] = string.format("%d %.6g", p + 1, (reaper.TrackFX_GetParam(tr, fx, p)))
      end
      local d = io.open(OUT .. "/dump.tmp", "w"); d:write(table.concat(t, "\n"), "\nseq ", n, "\n"); d:close()
      os.rename(OUT .. "/dump.tmp", OUT .. "/dump.txt")
    end
  end
  reaper.defer(loop)
end
loop()
