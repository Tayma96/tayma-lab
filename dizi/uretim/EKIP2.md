# Team rules, second round (read fully). S=/tmp/claude-0/s/112814600807/scratchpad
Film: realistic Turkish isekai series for YouTube. Episode 1 opening: Göktürk turns 30 alone, drunk, blows out a candle, police break in, he is arrested, dies of a heart attack, and passes over to the new world.
READ FIRST, every agent: /home/user/tayma-lab/dizi/sinema-rehberi.md (everything learned so far, with sources: camera, light, film look, cutting, body, face, cloth, motion archive). Follow it. Never state as fact what you did not see or measure; new findings go into your report with their source.
Read first: /home/user/tayma-lab/dizi/bolum-01.md (scenes 1-3), S/s1/YONETMEN.md (room layout, "Rules for everybody"), S/s1/OYUNCULUK.md (acting), S/s1/common.py (cameras, light, render), S/s1/birles.py (how the scene is merged and lit), S/s1/anim.py (frame renderer).

## What the user (producer) said about the first 10 seconds
Pictures are very good, but the scene was too static, had no dialogue, the black screen at the end was far too long and the police shouting went on too long: continue the scene in pictures instead. Always important to them: reactions, emotions, gestures, facial expression; nothing may pass through anything; obey physics; cloth detail (it folds, stretches, gets pulled). Effects must be a masterpiece.

## Protected
S/s1/KORUNAN/ is the approved scene (sahne.blend, gokturk.blend, 240 frames). READ ONLY. Never change, move or re-render it. Load or append from it, save your own copies in your own folder. Also do not write into S/s1/gokturk, oda, masa, video, ses. Work only in the folder named in your task.

## Picture format
24 fps, 960x480 (2:1, fills a phone screen), AgX Medium High Contrast, exposure .3 as in anim.py, PNG frames named f_%04d.png starting at 0001 in <your folder>/video/. Motion blur only where something moves fast (it costs about 5 s per frame).

## Machines
- Local: 4 CPU cores, 15 GB RAM. Local Blender ONLY through S/s1/r.sh (one at a time). Keep single calls under about 90 s.
- GPU: free Colab T4 through S/s1/gpu.sh "FILES TO SEND" "FILES TO FETCH" SCRIPT.py -- ARGS (paths relative to S; it has a lock, shared with two others, so keep test calls short). S/s1/video.sh shows how a long render is started in the background on the VM, polled and downloaded frame by frame; copy it to your folder, change folder names and log names so you do not collide with others. Its helper colab/basla.py deletes old frames on the VM: make your own copy that touches only your folder.
- On the VM never read or write /content/drive (the user's private Drive). Never print S/colab/jeton.json. Never delete or restart the runtime. Do not start more than 2 Blender processes of your own there.
- Any single shell command of yours should finish in about a minute; long ones go to the background.

## Law and money
Nothing may cost money. No ElevenLabs, no Adobe, no paid service. Humanoit character data (Epic MetaHuman) may be used in renders but never uploaded anywhere except our Colab VM, never committed. Other assets: made by yourself or CC0 (Poly Haven) or MIT code. No real unit patches, logos, watermarks or faces of real persons. If a permission is denied, do not look for a way around it, report it. Do not touch git or /home/user/tayma-lab (reading is fine), publish nothing, start no further agents.

## Way of working
1. Write a short shot list with frame numbers. 2. Block it with a cheap preview (small, few samples, every 6th frame), look at contact sheets with the Read tool, criticise like a film director. 3. Fix. 4. Run the clipping check (skill animation-clip-check, or S/s1/carpisma.py as a model) and correct real penetrations. 5. Final frames. 6. Run /home/user/tayma-lab/.claude/skills/film-frame-qa/scripts/frameqa.py faults on them and LOOK at sheets and strips of faces and hands. Skills under /home/user/tayma-lab/.claude/skills/ are there to be read and used.
Sound is made by the director. Write <your folder>/SES.md: frame number, event, how strong, for every sound (steps, impact, cloth, breath, heartbeat, shout, silence).
Report at the end, honestly: files, what you checked and how, what still looks fake, what you left out.

## Update: parallel slots (replaces "one at a time")
- r.sh: 3 Blender processes at once here. gpu.sh: 2 at once on the Colab graphics card. colab.sh (same arguments as gpu.sh): 2 builds without rendering at once on Colab.
- Every picture, also small previews, goes through gpu.sh: rendering on this machine's processor takes minutes and blocks the others.
- Never wait by asking again and again (no sleep/poll loops): start the job in the background and do other work, or run it as one blocking command. If every slot is taken, continue with something that needs no Blender.
- Files already sent to Colab stay there; send only what changed.
