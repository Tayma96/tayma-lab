---
name: blender-cloth-rope
description: Simulate robes, cloaks, veils, curtains, hangings, and ropes in Blender so they hang heavily and move with the people who wear, hold, pull, or draw them, instead of floating, fluttering, stretching, or passing through bodies. Use whenever a Blender scene has clothing, a curtain, a rope, a sheet, or a flag, when cloth looks stiff, rubbery, or blown by wind, when hems flare at the start of a shot, or when a rope clips through a robe.
---

# Cloth and rope

Part of a set. For a whole Blender project, load `blender-project` first: it holds the order of work.

Use the newest Blender installed. Everything works headless and ends as a cached mesh (`.pc2` with a Mesh Cache modifier), which renders the same every time.

Order: body motion final, then robe, then things lying on the robe, then ropes and curtains with the baked robe as `collide`. Changing the motion means doing all of it again.

## Clothing

```bash
blender -b scene.blend --python scripts/garment.py -- cloth=Robe body=Body weight=linen save=out.blend
```

The garment must fit in the first frame, follow the armature (Armature modifier), and have a `pin` group for shoulders, belt line, and cuffs. `weight=linen|wool|veil`, or single values: `mass st bend g drag`. It reports points inside the body, shiver, and hem speed.

What made robes look real:

- **Run-in.** Hold the first pose for about 34 frames before the shot. Otherwise the hem flares out as the shot opens. The script does this.
- **Frame that travels with the person.** Air drag then calms the swing about the body. Drag in world space makes the robe float behind.
- **Soft when squeezed and sheared**, firm when pulled. With equal values, folds stand up like boards.
- **Heavier than real** (gravity factor about 1.6). Light cloth reads as flapping, viewers notice it at once.
- **Room in the cut.** A skirt cut wider falls in folds. A tight one climbs the legs.
- Colliding body in one piece. Gaps at knees or hips, or parts that cross each other, make the cloth jump.
- Self-collision makes robes puffy; leave it off unless layers visibly cross.
- Head cloths and veils: let them settle, then keep the folds they have and allow little movement. Indoors nothing may move as in wind.
- A band, belt, or sash: press the cloth in under it, or it comes through. Hanging sash ends are thick cloth and need their own simulation.
- Stripes smear into gray with long motion blur; .12 to .2 of a frame is enough.

## Ropes

```bash
blender -b scene.blend --python scripts/soft.py -- rope name=Rope holds=Post,hand.L@Rig,hand.R@Rig tail=1.2 collide=Body,Robe save=out.blend
```

`holds` are the places it is fastened to or held, in order: objects, or `bone@Armature`, with `+x,y,z` to shift. Each stretch between two holds keeps about its straight length, so the rope slides through hands. `sag=.05` makes it hang; a rope that lies over a beam needs that much, or a hold on the beam. The rest hangs free and trails on the ground.

A person pulling a rope faces the thing when they must see it stop, and steps back. The rope runs from hand to hand, never through the robe.

## Curtains and hangings

```bash
blender -b scene.blend --python scripts/soft.py -- sheet name=Curtain top=RailA,RailB height=2 full=1.3 collide=Body,Wall save=out.blend
```

Rings spread evenly between the two ends of the rail; animate one end to draw it. `full` is how much more cloth than width.

- The hand that draws it stays on the side of the cloth where the person walks, in front of the leading edge.
- Give posts, walls, and sockets as `collide`. Touching is fine, passing through is not.
- Start the next shot with a freshly settled curtain. Wrinkles from the last action look like a mistake.
- Large sheets pulled by ropes: keep the pulled edge nearly straight. Two stretched points look like rubber.

## Afterward

Check with `animation-clip-check`, then look at close-ups of cuffs, collar, hem, and the place where cloth meets hands. A robe can be clean in numbers and still look wrong from the camera.

Blender traps met on the way: `vertex_group_mass` is silently dropped if the group does not exist yet; a negative scene start frame becomes 0; an edge-only rope mesh falls through colliders, a thin tube does not; modifiers that add points must come after the cloth; a mesh with an Armature modifier must also be parented to the armature, or it stays behind when the armature object moves.
