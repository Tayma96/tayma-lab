---
name: film-frame-qa
description: Check rendered frames or a finished video for faults (missing or broken frames, black dropouts, flicker, jumps, doubled frames) and lay frames out as contact sheets, frame-by-frame strips, or old-versus-new comparisons so they can actually be looked at. Use after any animation render, before sending a video or preview, when a video seems to flicker, pop, or stutter, and when reviewing motion that a single still cannot show.
---

# Checking rendered film

Part of a set. For a whole Blender project, load `blender-project` first: it holds the order of work.

A clip cannot be watched here, so look at it as pictures and measure the rest. Needs Python with numpy and Pillow, and ffmpeg (`preflight.py` in blender-project checks this and names one).

```bash
python scripts/frameqa.py faults renders/s05 film.mp4                         # quick, all frames
python scripts/frameqa.py sheet renders/s05 n=24 cols=6 out=sheet.jpg         # the whole shot at a glance
python scripts/frameqa.py strip renders/s05 from=80 to=100 box=.4,.2,.7,.6 out=strip.jpg    # one spot, frame by frame
python scripts/frameqa.py compare old_frames new_frames out=diff.jpg          # did anything else change?
```

## Order of work

1. `faults` on every shot. Then look at each place it names with `strip`; a striped robe walking past can register as flicker.
2. `sheet` for each shot: is the action readable, is anybody idle, is somebody's head cut off?
3. `strip` of the hands and faces at the moments that matter: taking hold, letting go, turning, stopping. Every frame, close enough that a hand is 150 pixels wide. This is where robotic motion, snapping thumbs, and gaps show.
4. `compare` with the last version the person approved. Whatever changed without being asked for needs a reason.
5. After joining: `faults` on the finished video, and compare its frame count and length with the shots.

## Known causes

- **A person's skin or clothing turns black partway through a shot:** graphics memory runs out in long Blender runs. Start Blender anew every 50 to 60 frames and render the bad frames again. The scene itself is fine.
- **A single black or very small frame:** the graphics card dropped out for a moment. Render it again.
- **Flicker on fine patterns or fabric:** too few samples or denoising of each frame by itself. More samples, or a coarser pattern far away.
- **Jump at a join:** two motions were joined without blending, or a simulation started without settling first.
- **Same picture twice at the end:** the join added a frame. Harmless.

Say what was checked and what was not. "No faults found" covers these measurements, not whether the motion looks natural.
