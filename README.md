<!-- en -->
# Nube Resonance

A free dynamic resonance suppressor for [REAPER](https://www.reaper.fm), written as a JSFX (macOS / Windows / Linux),
part of the [Nube plugins](https://github.com/KevinMeneses/nube-plugins).

![Nube Resonance](docs/captura.png)

Finds the frequencies that stick out — harshness at 2–5 kHz in a vocal, a whistling pad, a ringing snare, an 808 note
that booms — and turns them down **only while they stick out**, without picking frequencies by hand. It analyzes the
whole spectrum with an STFT (Hann window, 75 % overlap) and compares each frequency with its neighbors (relative
detection: it works the same whether the track is loud or quiet), or with its own level over the last 2 seconds (for
notes that boom), or both. Controls: depth (maximum cut), sensitivity, sharpness (narrow rings or wide zones), attack,
release, frequency range (drag it on the graph), tilt, mix and output. Stereo linked, mid/side, mid only or side only.
**Delta** listens to only what is being removed. Three resolutions: low latency (21 ms, for tracking), normal (43 ms)
and high (85 ms, finer in the lows); REAPER compensates the latency. 15 presets for vocals, 808s, drums, pads,
guitar/piano and master.

**Install** — with [ReaPack](https://reapack.com): *Extensions → ReaPack → Import repositories*, paste
`https://github.com/KevinMeneses/nube-plugins/raw/main/index.xml`, then install **Nube Resonance**. Or copy
`nube_resonance.jsfx` into `REAPER/Effects/Nube Resonance/` (on macOS `./install.sh` links it). It shows up as
**JS: Nube Resonance**. The interface is in Spanish.

**How it was made** — designed and built with [Claude Code](https://claude.com/claude-code). Since an AI can't
listen, every feature is verified by rendering test cases inside REAPER and comparing them sample by sample with a
numpy model of the same algorithm and with theory (`tests/run.sh`).

**License** — GPL-3.0-or-later (see `LICENSE`).

---

## Español

Estabilizador de resonancias para REAPER (JSFX, macOS/Windows/Linux), hermano de
[Nube EQ](https://github.com/KevinMeneses/nube-eq), [Nube De-Ess](https://github.com/KevinMeneses/nube-deess) y los
demás Nube.

Encuentra solo las frecuencias que sobresalen y las baja solo mientras sobresalen: la dureza de 2–5 kHz de una voz que
sube, un pad que silba, el ring de un snare, una nota del 808 que retumba. No hay que elegir frecuencias: para un
problema fijo y conocido está la banda dinámica de Nube EQ; Nube Resonance es para lo que se mueve o no se sabe dónde
está.

### Cómo decide qué bajar

1. Cada 1/4 de ventana toma un cuadro del STFT (Hann, 75 % de superposición) del medio y de los lados.
2. **Detector**: la potencia de cada frecuencia promediada en una ventana angosta (±1/3 a ±1/48 de octava, según la
   **Agudeza**). Así los armónicos de una voz se juntan y queda la forma del espectro (formantes, resonancias); con
   Agudeza alta se ven los picos angostos (ring, silbidos).
3. **Referencia** (botones de abajo):
   - **Vecinas**: el promedio en dB del detector en una ventana 4 veces más ancha (entre ±1/2 y ±1.5 octavas), en dos
     pasadas (la segunda recorta lo que sobresale de la primera, para que un pico no se suba su propia referencia).
   - **Su promedio**: el nivel de esa misma frecuencia en los últimos 2 s (solo cuenta cuando suena; en silencio no se
     olvida). Para notas del 808 que retumban más que las demás.
   - **Las dos**: solo baja lo que sobresale de las vecinas **y** de su promedio.
4. Lo que sobresale por encima del umbral (**Sensibilidad** 50 % = 6 dB, 100 % = 0 dB; rodilla suave de ±2 dB) se baja
   hasta la **Profundidad**, fuera del rango **Desde–Hasta** no (se apaga en 1/3 de octava), con la **Inclinación**
   (dB por octava, centro en 1 kHz) cambiando el umbral entre graves y agudos. No toca lo que está 60 dB bajo lo más
   fuerte del cuadro ni bajo −100 dBFS.
5. La reducción se suaviza en frecuencia (3 bins) y en el tiempo (**Ataque** / **Relajación** por frecuencia), y la
   **Mezcla** la lleva en paralelo.

## Instalar

```sh
./install.sh
```

Crea un enlace en `~/Library/Application Support/REAPER/Effects/Nube Resonance/`. En REAPER aparece como
**JS: Nube Resonance**.

## Cómo se usa

Elige un preset (o deja el de por defecto) y mueve la **Profundidad**. Con **Solo lo que quita** escuchas solo lo que
se baja: si ahí suena la música y no lo que molesta, baja la Sensibilidad o achica el rango. Arriba a la derecha:
**QUITA** = cuánta energía se quitó en total (dB) y **MAX** = lo que más se baja una frecuencia.

| Acción | Cómo |
|---|---|
| Profundidad | Perilla o **arrastra arriba/abajo en la gráfica de lo que quita** |
| Rango (Desde / Hasta) | Perillas o **arrastra los bordes en la gráfica**; doble clic = valor por defecto |
| Perillas | Arrastra arriba/abajo o usa la rueda; **Shift** = fino; **doble clic** = valor por defecto |
| Resolución | Botón de arriba: Baja latencia (21 ms) → Normal (43 ms) → Alta (85 ms) |
| Referencia / Estéreo | Botones de abajo |
| Presets | Botón *Presets* o clic derecho en la gráfica |

Gráficas: arriba, **lo que quita** cada frecuencia ahora (relleno) y lo máximo reciente (línea); abajo, el espectro de
la **entrada** (gris) y la **salida** (rosa), con +3 dB/oct para que se vea parejo.

| Resolución | Ventana (48 kHz) | Latencia | Detalle |
|---|---|---|---|
| Baja latencia | 1024 | 21 ms | 47 Hz por bin: para grabar voz; poco detalle en graves |
| Normal | 2048 | 43 ms | 23 Hz por bin |
| Alta resolución | 4096 | 85 ms | 12 Hz por bin: para 808 y graves |

A otras frecuencias de muestreo la ventana se escala (a 96 kHz, el doble), así la latencia en ms y la resolución en Hz
quedan iguales.

## Presets

| Preset | Qué hace |
|---|---|
| Voz trap / drill - dureza 2-5 kHz | 1.5–8 kHz, sensibilidad 55 %, ataque 5 ms |
| Voz R&B - suave en todo | 200 Hz–16 kHz, profundidad 4 dB, agudeza baja (zonas anchas), inclinación +0.5 |
| Voz - silbidos y s | 4.5–12 kHz, profundidad 8 dB, ataque 2 ms, relajación 50 ms |
| Voz brillante - aspero sin opacar | 2–16 kHz, agudeza 75 % (solo picos angostos): baja lo áspero y deja el brillo |
| 808 - notas que retumban | 30–250 Hz, referencia **Su promedio**, alta resolución |
| 808 / bajo - resonancias del cuerpo | 60–500 Hz, agudeza 70 %, alta resolución |
| Bus de beat - suavizar | 150 Hz–12 kHz, profundidad 4 dB |
| Hats y platillos - lo que pica | 5–16 kHz, ataque 2 ms |
| Snare / clap - ring | 150 Hz–1.2 kHz, agudeza 80 % (el tono que queda sonando) |
| Pad / synth que silba | 1–12 kHz, profundidad 7 dB, relajación 250 ms |
| Guitarra / piano - resonancias | 150 Hz–6 kHz, agudeza 75 % |
| Master suave | 100 Hz–16 kHz, profundidad 2.5 dB, sensibilidad 40 %, medio / lados |
| Master - brillo sin dureza | 2–16 kHz, profundidad 3.5 dB, inclinación +1.5, medio / lados |
| Grabacion en casa - cuarto | 100–800 Hz, agudeza 80 %, referencia **Las dos**, alta resolución |
| Voz al grabar - baja latencia | 2–9 kHz, baja latencia (21 ms) |
| Por defecto | Profundidad 6 dB, sensibilidad 50 %, agudeza 50 %, 150 Hz–20 kHz |

Los presets se hicieron sin escucharlos (una IA no oye): hay que probarlos de oído y ajustar.

## Pruebas

`tests/run.sh` (REAPER + Python con numpy, scipy y soundfile: `NUBE_PY=/ruta/a/python tests/run.sh`). Abre un REAPER
**propio** (`-newinst`), así que no toca el que está abierto; desde un worktree prueba un enlace aparte
(`Effects/Nube Resonance Dev`) y lo borra al terminar. `NUBE_CASE=patron,patron` corre solo algunos casos;
`tests/run.sh perf` mide el CPU; `tests/captura.py` saca la captura de la ventana.

- **Contra un modelo en numpy** del mismo algoritmo (`tests/model.py`, escrito aparte: un `rfft` por canal en vez del
  FFT complejo con medio y lados juntos), muestra a muestra: por defecto, más profundo y más sensible, agudeza 0 y 80,
  referencia en el tiempo (808) y las dos, medio / lados, solo medio, solo lados, solo lo que quita, mezcla y salida,
  las tres resoluciones, inclinación con rango, ataque y relajación rápidos, y los 16 presets: diferencia −152 dB.
- **Sin reducción la salida es la entrada**: profundidad 0 y mezcla 0 = entrada exacta (−300 dB): la suma de las
  ventanas es exacta y REAPER compensa la latencia (la ráfaga empieza en la muestra 48000 exacta en las tres
  resoluciones).
- **Baja la resonancia y nada más**: ruido rosa con una campana de +12 dB (Q 8) en 3 kHz, valores por defecto: la
  resonancia baja 3.3 dB; 200–1000 Hz −0.22 dB, 1–2.2 kHz −0.02 dB, arriba de 4 kHz nada. El mismo ruido sin resonancia
  queda igual (−0.22 dB como mucho). Con el rango en 150–1200 Hz la resonancia de 3 kHz no se toca (0.00 dB).
- **Procesada + lo que quita = entrada** (−152 dB); lo que quita está 35 dB más fuerte en 3 kHz que en 1 kHz.
- **Solo lados**: el medio pasa exacto y la resonancia de 5 kHz que está solo en los lados baja 2.9 dB. **Solo medio**:
  los lados pasan exactos.
- **Resonancia que se mueve** (de 1 a 4 kHz y vuelve, en 8 s): 1–4 kHz baja 1.2 dB, 8–16 kHz intacto.
- **Presets** con música (premaster de Nube baja): volumen entre −0.04 y −1.5 LUFS de la entrada.
- `tests/ui_test.py`: la interfaz con el mouse de verdad (cliclick y eventos CGEvent) en un REAPER propio: referencia,
  estéreo, resolución, solo lo que quita, las 10 perillas (arrastrar, doble clic, rueda), arrastrar y doble clic en la
  gráfica, los bordes del rango (con tope entre Desde y Hasta) y los presets (botón y clic derecho); cada acción se
  verifica leyendo los sliders (47 comprobaciones). REAPER a veces pierde un apretón inyectado: los dobles clics y
  arrastres se repiten hasta 5 veces volviendo al estado de antes, y el total de repetidos se imprime. No hay que tocar
  el mouse mientras corre (unos 4 minutos).
- CPU (% de un núcleo por instancia, 10 instancias, 60 s de música): normal enlazado 2.3 %, normal medio / lados 3.2 %,
  baja latencia 2.3 %, alta medio / lados 3.2 %, alta con las dos referencias 3.4 %.

Los casos con música y 808 usan grabaciones propias que no están en el repo (`tests/signals/`, las crea
`tests/make_signals.py` desde el premaster de Nube baja y la librería de 808); sin ellas esos casos no se pueden correr.

## Detalles técnicos

- Medio y lados van juntos en un solo FFT complejo de N puntos (medio en la parte real, lados en la imaginaria) y se
  separan con Z[k] y Z[N−k]. Con ganancias gm (medio) y gs (lados) por bin, la salida es
  Y[k] = (gm + gs)/2 · Z[k] + (gm − gs)/2 · conj Z[N−k]; con gm = gs es simplemente g · Z[k].
- Ventana Hann en el análisis y en la síntesis con salto N/4: la suma de Hann² es 1.5 exacto, así sin reducción la
  salida es la entrada retrasada N muestras (`pdc_delay = N`).
- Las sumas acumuladas de las ventanas (detector y referencia) van de los agudos a los graves: el error de redondeo
  queda relativo a lo que hay de esa frecuencia para arriba, así los agudos (mucho más suaves) no se pierden contra los
  graves.
- REAPER vuelve a correr `@init` al dar play o renderizar: el estado (reducciones, promedios, anillos) se pone a cero ahí.
- EEL2 no distingue mayúsculas de minúsculas en los nombres (`N` y `n` son la misma variable) y la gráfica corre en
  otro hilo con las mismas globales: los globales del motor tienen nombres que no chocan con los locales (`NF`, `KB`,
  `WLO`...) y las temporales del audio llevan el prefijo `a_` y las de la interfaz `_`.
