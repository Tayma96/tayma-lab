---
name: blender-natural-hair
description: Give Blender characters natural hair and beards that hang, gather in locks, follow the head, and lie on neck and clothing, instead of a stiff brush. Use whenever a character needs hair, a beard, or a mustache in a still or an animation, or when hair looks stiff, sticks out, floats, passes through clothing, trembles, looks like fur, or uses too much memory. Works on any rigged character with Cycles.
---

# Natural hair and beards

Part of a set. For a whole Blender project, load `blender-project` first: it holds the order of work.

Combed hair without weight reads as a brush, most of all at the back of the head and in a beard when the head bows. Here about a thousand guide strands are simulated with weight, stiffness, and contact with skin and cloth. Around 30,000 fine strands follow them, gathered in locks that taper to a point.

Needs Python with numpy and scipy, and the newest Blender installed (`preflight.py` in blender-project checks this and names one).

## Steps

```bash
blender -b scene.blend --python scripts/hair_collect.py -- body=Body bone=head scalp=scalp beard=beard collide=Shirt from=1 to=200 out=in.npz
python scripts/hair_grow.py in=in.npz part=scalp style=short out=hair.npz
python scripts/hair_grow.py in=in.npz part=beard style=beard_full front=80 out=beard.npz
```

Then in the script that renders:

```python
import sys; sys.path.insert(0, r'...\blender-natural-hair\scripts'); import hair_show
hair_show.show('hair.npz', color=(.05, .03, .02), start=1)      # start = first frame of the clip
hair_show.show('beard.npz', color=(.05, .03, .02), start=1)
# ... camera and scene ...
hair_show.lod(scene)                                             # fewer, thicker strands far away
```

The strands are laid at every frame by a handler, which a .blend file does not save. Call `show` in every render script; opening the file by hand shows no hair.

## Where hair grows

`scalp` and `beard` are vertex groups on the body; weight is density. Painted groups are best. `auto=1` guesses both from the shape of the head, which was good enough on a MakeHuman body. Check it in a close-up before going on. Leave a gap at the lips.

Island check: a few roots cut off from the rest, for instance on the neck under the ear, grow into a loose lock that hangs by itself. Remove them.

## Styles

`short`, `long` (parted in the middle), `beard_full`, `beard_short`, or a json file. Single values can be changed on the command line:

| value | meaning |
|---|---|
| `front side back` | length in mm |
| `mustache` | length on the upper lip; 0 = same as the beard |
| `back_ down outward` | which way it is combed |
| `stiff` | 1 keeps its combed shape, near 0 hangs freely; long hair wants about 0.1 |
| `body` | how far the layers stand off the skin, m |
| `lock clump` | hairs per lock, how strongly they gather; without locks hair looks like fog |
| `frizz wave` | mm |

## Look at it

Render front, side, and back at a frame where the head is still, one where it bows, and one just after it turned. The back is where faults show.

- Stiff or sticking out: lower `stiff`, or comb it `down`.
- Foggy edge: raise `clump`, lower `count`; strands thinner than a tenth of a pixel need `lod`.
- Cropped look where a headcloth or hat is drawn back: hair must exist there too, down to the nape. A painted scalp texture alone looks shaved.
- Through a hat or headcloth: pass it in `collide`. Hair under tight cloth should be short and pressed flat.
- Changed animation: collect and grow again, or the hair stays where the head used to be.

Costs: 20 to 40 s for 48 frames of simulation; a packed file is about 10 MB for 200 frames, compared with 400 MB when every strand is stored.

Read `scripts/hairpack.py` for the file format.
