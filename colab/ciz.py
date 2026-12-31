import bpy, os, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, start, end, width, samples = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4])
if not bpy.data.filepath: raise SystemExit("SAHNE YOK: sahne.blend acilamadi, GokturkDizi klasorunu kontrol et.")
s = bpy.context.scene; r = s.render; c = s.cycles; r.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences; found = "CPU"
for t in ("OPTIX", "CUDA"):
    try: p.compute_device_type = t
    except TypeError: continue
    p.refresh_devices(); g = [d for d in p.devices if d.type == t]
    if g:
        for d in p.devices: d.use = d.type == t
        found = t; break
c.device = "CPU" if found == "CPU" else "GPU"; print("CIZIM BIRIMI:", found, flush=True)
if found == "CPU" and "--cpu" not in a: raise SystemExit("EKRAN KARTI YOK: Calisma zamani > Calisma zamani turunu degistir > T4 GPU sec, sonra tekrar baslat.")
r.resolution_x, r.resolution_y, r.resolution_percentage = width, round(width * 9 / 16 / 2) * 2, 100
c.samples = samples; r.use_persistent_data = True; r.use_border = False; r.image_settings.file_format = "PNG"
os.makedirs(out, exist_ok=True); t0 = time.time(); n = 0
cuts = sorted((m.frame, m.camera) for m in s.timeline_markers if m.camera)
for f in range(start, end + 1):
    path = os.path.join(out, f"{f:04d}.png")
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    now = [k for fr, k in cuts if fr <= f]
    if now: s.camera = now[-1]
    s.frame_set(f); tmp = os.path.join(out, f"_yarim_{f:04d}.png"); r.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, path); n += 1
    print(f"KARE {f}/{end}  ortalama {(time.time() - t0) / n:.0f} sn", flush=True)
print("BITTI", flush=True)
