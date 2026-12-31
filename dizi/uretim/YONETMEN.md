# Scene 1 "Doğum günü" - director's document (read fully, the numbers are binding)
Script: /home/user/tayma-lab/dizi/bolum-01.md, scenes 1 and 2. S=/tmp/claude-0/s/112814600807/scratchpad. Work in S/s1/<your folder> only.

## Feeling
A lonely man turns 30 in a small Istanbul flat at night. Warm, tiny candle island in a cold blue room. Tender, a bit pathetic, never comic. Everything in the room was started and not finished. Photoreal, like a film still (think 50 mm, low key, soft falloff), NOT a clean 3D showroom: dust, wear, fingerprints, wrinkles, uneven placement.

## Colour and light
- Key: ONE candle flame, about 1850 K, at the flame position below. It is the only warm source.
- Fill: rainy city night through the window, cold blue-cyan, far weaker (about 1/10 on the face).
- Hallway behind the open crack of the entrance door: almost black.
- Amber against teal. No other saturated colours. Render view: AgX, Medium High Contrast (set by common.py).

## Room (metres, Z up, floor z=0)
- Room x -2.1..2.1, y -2.6..2.0, height 2.6. Göktürk sits at x=0, y=0 and faces -Y.
- Back wall y=+2.0: window centre x=.95, 1.1 wide, z .90..2.10, rain drops, blurred city lights; thin curtain half open. Left half of this wall (x<0) is HALF PAINTED: roller edge stops mid-wall, dried roller and paint can on the floor.
- Entrance door in the front wall y=-2.6, centre x=-1.2, .85 x 2.05, separate object "Kapi" with origin on its hinge, plus separate frame and lock parts (police break it in scene 2).
- Back left corner (-1.7, 1.6): guitar with broken strings, dusty. Right wall: unopened box of a home gym device, still taped. Half-read books with bookmarks, laundry on a chair back, old sofa at the left wall, radiator under the window, one frame hanging slightly crooked.
- Second chair, empty, at (0,-1.35), facing him.

## Table (top z=.74, x -.55..+.55, y -.95..-.20)
- Cake centre (.02,-.50), diameter .18, height .08, small supermarket cake, one slightly crooked candle; flame centre z=.925.
- Whisky bottle (.27,-.42), HALF empty, invented label ("Eski Liman"), ring stains under it. Glass: see below. Phone face up at (-.30,-.60). A paper party hat lying on its side. Plastic cake box and lid, plastic knife, a lighter, crumbs, receipt.
- Glass tumbler: separate object "Bardak", origin at base centre, radius .038 at the grip, height .090, whisky 1/4 full. Resting place (-.20,-.40,.74). In shot B he holds it.

## Göktürk (30)
Humanoit figure, seated, seat height .45, eyes at about z=1.24, body centre y=0, forearms on the table. Tired, drunk, 3-day stubble, dark brown messy hair a bit too long, brown eyes slightly red and wet. Worn grey-green knitted sweater with a stretched collar over a white T-shirt, sleeves pushed up, dark sweatpants, socks.

## Shots (16:9, 1920x1080, 24 fps) - cameras are in common.py
| ID | What | Lens |
|---|---|---|
| A | Macro: flame, wick, out-of-focus bottle with the flame reflected | 100 |
| B | 3/4 close-up, sings, glass in hand, candle in the lower foreground | 45 |
| C | Wide from the entrance door: small man in a dark room, door frame in the foreground | 35 |
| D | Slow pan over the unfinished things: wall, guitar, box, books | 40 |
| E | Over his shoulder to the empty chair, he raises the glass | 40 |
| F | Insert: phone, "00:41", "Bildirim yok" | 70 |
| G | Frontal close-up, the wish, candle at the bottom of frame, slow push-in | 45 |
| H | Side profile, he blows, smoke | 50 |
| I | Behind him: door bursts open, torches | 30 |
| J | Floor level: glass falls and breaks, slow motion | 50 |
| K | Floor level: his face on the floor, light leaves the eyes, last smoke | 75 |

## FIRST DELIVERY: a 10 second sample (240 frames, 24 fps). Everything below serves this first.
| Frames | Shot | Action |
|---|---|---|
| 1-84 | C, static camera | small man at the table, flame flickers, rain on the window, he sways slightly, drunk |
| 85-196 | G, slow push-in | eyes closed, the wish; 175 breathes in; 188 lips pucker, blows; 196 flame dies |
| 197-240 | G | only blue window light, smoke; 220 the door bursts open (sound), torch light hits his face, eyes wide open; cut to black at 240 |
So polish what C and G see. The other shots come later, after the user has given notes.

## Rules for everybody
- 4 CPU cores, no GPU, 15 GB RAM, shared. EVERY Blender call goes through `S/s1/r.sh script.py args` (a queue: one Blender at a time, all 4 threads). Keep each call under about 90 seconds: small resolution (640x360), 16-32 samples, crops. Never bypass the queue.
- Before modelling, read the skill files that fit your part under /home/user/tayma-lab/.claude/skills/blender-*/SKILL.md and use them.
- Free only: CC0 from Poly Haven (api.polyhaven.com, dl.polyhaven.org work; lists already in S/s1/m.json models and S/s1/t.json textures; save under S/s1/ph/) or made by yourself. No paid services, no ElevenLabs, no Adobe, no real brands, logos, songs or photos of real people. If a host is refused, do without it.
- Real sizes, real bevels, correct UV scale, textures relative to real-world size, roughness variation, imperfections. Textures 2K for things near the camera, 1K for the rest. Total scene budget: 3 million triangles without hair, 6 GB RAM in render.
- Deliver ONE .blend with one collection named as told, no lights or cameras of your own inside it (except those the director asked for), everything packed or with absolute paths, objects named in Turkish ASCII, animation-ready (separate parts, sensible origins). Also a Python script that rebuilds it.
- Look at your own renders with the Read tool, criticise them like a film art director, and fix. Check from the shot cameras that see your part, under the scene's real light (common.light()), not in a bright studio only.
- Do not touch /home/user/tayma-lab or git, do not publish or upload anything, do not start more agents.
- Hand over a first usable .blend after about 15 minutes (save it early under the final name), then improve, and stop after about 35 minutes in total. End with an honest report: files, what you verified in renders, what still looks fake.
