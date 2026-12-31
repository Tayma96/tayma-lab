---
name: animation-clip-check
description: Find where things pass through each other in an animated Blender scene (hands through curtains, arms through bodies, ropes through robes, props through palms), with frame numbers, depth in mm, and close-up pictures. Use after every change to an animation with people, cloth, ropes, or props, before showing a preview, and whenever someone reports clipping, floating, gaps, or objects that do not touch.
---

# Things passing through each other

Part of a set. For a whole Blender project, load `blender-project` first: it holds the order of work.

Clipping is easy to miss in a preview and is the first thing viewers point out. Measure it before showing anything.

```bash
blender -b scene.blend --python scripts/clipcheck.py -- from=1 to=200 step=4 tol=8 pics=6 out=clip
```

- `who=Man,Woman`: movers, by object, collection, or armature name. Default: everything with an armature, else everything animated. Body, clothes, and hair on one armature count as one person.
- `against=Curtain,Rod`: default is everything visible. `skip=Ground,Grass` leaves things out by part of the name.
- `far=12`: ignore movers farther than this from the camera, in meters.
- Start with `step=6 tol=15` for the whole shot, then `step=1 tol=3` around what it finds. Crowded scenes take minutes; split them by `who`.

Reading the report: `deep in` is how far a point sits inside a solid thing. `line through` is the length of the cut where something pokes through a sheet, such as a curtain or robe. "The same all the time" is usually built that way, like a post in its socket.

Look at the pictures before fixing. A sleeve that lies on a table shows up too, and 5 mm behind a fold nobody sees.

The scene has to be built the way it renders. If handlers or a script place objects at each frame, run the check from that script: `import clipcheck; clipcheck.A = {'step': '2'}; clipcheck.main()`.

## What it cannot see

- **Gaps.** A hand 2 cm from the rope it pulls passes this check. Render the contact close up where hands take hold, carry, and let go. A gap reads as "hovering" or "stuck in the air".
- **Someone walking through a rope between two sampled frames.** Use `step=1` for thin things.
- Cloth passing through itself.

## Fixes that worked, in this order

1. Change the plan: let the person stand on the other side, walk around the rope, let go earlier, step back. Most clipping is a staging fault.
2. Move the hand, not the cloth: the palm lies on the surface, fingers follow it.
3. Simulate the soft thing against the moving person, with the person as collider and 5 to 10 mm of distance. Do not push cloth out afterward frame by frame; it jitters.
4. Hide what cannot be seen anyway, such as skin under a robe.

After a fix, run the check again on the whole shot, since moving one arm often creates the next collision.
