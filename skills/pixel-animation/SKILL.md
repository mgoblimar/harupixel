---
name: pixel-animation
description: Guides making and reviewing pixel art animation, from code-drawn rigs to generated frames, against a shared rulebook. Use when making, fixing or reviewing a walk cycle, run cycle, idle, rig, keyframes or animation frames, or when a pixel art sprite has to move.
license: MIT
---

# Pixel animation

You propose; only a person passes, fails or accepts a fix.

For the look of a single frame, and for generating or cleaning up art, use the `pixel-art` skill.

## 1. Install the tool

```sh
pip install "harupixel @ git+https://github.com/mgoblimar/harupixel@v0.1.0"
```

It needs Python 3.12 or newer. Skip this if `harupixel --version` already prints `0.1.0`. If it won't install, say so, judge the frames by eye, and don't tell the person that they were checked.

Version 0.1 checks single frames only. Nothing in it checks motion, so never say that the motion was checked.

## 2. Read the profile and pick the method

Look for `harupixel.toml` in the project: its palette, colour limit, size ratios and overrides hold for every frame.

Choose in this order:

1. **A code rig.** The default. Draw the character as separate parts and move them by code. The design stays identical in every frame, and a fix is a number. Read [references/rigs.md](references/rigs.md).
2. **A mix.** Clean up one generated image with the `pixel-art` skill, cut it into parts, and rig those.
3. **Generated frames.** Only when a rig can't do it, such as a turn in space or loose cloth. Expect the design to drift from frame to frame, and clean every frame up to the same palette and grid. The GN rules apply to each one.

## 3. Block the keyframes

1. Write the action in one line, such as "tired walk to the right, loops".
2. Draw only the key poses, as flat shapes with no detail. A walk needs two contacts and two passing poses.
3. Play them alone and look:

   ```sh
   harupixel preview keys/ --fps 6 --scale 4 --out harupixel-out/keys
   ```

4. If you can't tell what the action is, or which way the weight goes, fix the poses. In-betweens can't rescue them (MO-1). Push a pose further than feels natural, because small moves disappear at 1x.

Go on only when the keyframes read on their own.

## 4. Time it

Read [references/timing.md](references/timing.md). The defaults are 12 fps and cycles of 8, 6 or 4 frames (TM-1).

Set the timing with holds before you add any frames. Then add in-betweens, only where the motion needs them.

## 5. Add life, then detail

- **Follow-through:** loose parts such as hair, a tail or a bag arrive a frame or two after the body, then settle.
- **Squash and stretch:** keep the area about the same.
- **Smear:** one stretched frame can stand in for a very fast move.
- **Secondary action:** a blink or a head turn, once the main action works.

Add shading, faces and texture last. Parts that don't move stay identical from frame to frame, so copy them instead of redrawing them.

A loop's last frame leads into the first. Don't repeat the first frame at the end, or the loop will stick there.

## 6. Check your own work first

### Every character and prop, as a sprite

Do this before the first preview of a video or scene, and again for anything you redraw or recolour later. Whole frames can't stand in for it: `--kind scene` runs only the scale check (CS-1) and skips lone pixels, palette, colour count and alpha.

1. List every character and prop that appears, **new or reused**. Art that was approved for an earlier piece still goes on the list.
2. Save each one alone at its own 1x, on a clear background, in a folder of its own. For a rig or anything drawn by code, save the key poses from the same code that draws the frames. If something is drawn at 2x in the scene, save it at 1x.
3. Run the check on each folder, without `--kind scene`:

   ```sh
   harupixel check sprites/hero/ --profile harupixel.toml --out harupixel-out/sprites/hero
   ```

   If the profile has an `[accepted.hero]` table, add `--sprite hero`, so CL-1 flags only colours the person hasn't accepted yet. Report those as new. Only the person adds to that table.

4. Fix each flag or write the reason you left it. "It was already in the old sprite" says where a flag comes from; the person still decides whether it stays.

If something on the list wasn't checked, name it when you show the preview.

### The frames

Do this before you show anything:

1. Save each frame as a PNG at 1x, numbered, in a folder of its own. Then run:

   ```sh
   harupixel check frames/ --profile harupixel.toml --out harupixel-out/check
   harupixel preview frames/ --fps 12 --scale 4 --out harupixel-out/preview
   ```

   Leave out `--profile` if there is none. Add `--kind scene` to `check` if the frames are whole scenes with a background. Use the project's export scale for `--scale`. `check` needs a folder of frames; if you have a strip, cut it up first. `preview` also takes a strip, with `--frames N`.

   `preview` shows every frame for the same time. If any frame is held, copy the frames to a preview folder, repeat the held ones as [references/timing.md](references/timing.md) explains, and run `preview` on that folder instead. Otherwise the GIF has the wrong timing.

2. Read the JSON. The command exits with 0 even when it flags something. Exit code 2 means that it couldn't read the input, so nothing was checked.
3. Open `sheet.png` and look at every frame. Compare neighbours: size, outline, colours and face should match.
4. Look at `preview-1x.gif` and the enlarged GIF. If you can't play a GIF, look at its frames in order, including the step from the last back to the first, and tell the person that you judged still frames.
5. Go through this list:
   - Does the action read at 1x?
   - Does the loop close without a jump?
   - Do the feet stay put while they carry weight, or does the body glide?
   - Does the head stay on top, with the hands clear of the face?
   - Can you still see space between the hands, and between the feet?
   - Does any detail flicker, such as an eye that changes shape?
6. Fix what you can: change the rig, redraw the frame or generate it again. Then run both commands again, and look again.

Repeat until every flag is fixed or you have a reason to leave it. Stop and ask if two rounds in a row don't help.

A **SHOULD** flag (CS-1, CS-2, LN-1, CL-1) is fixed or gets a written reason. A **MAY** flag (CL-2, colour count) is a hint. LN-1 is flagged only when more than 2% of the visible pixels are lone.

## 7. Show the person

Show all of this together:

- the GIF at 1x and at the export scale
- the contact sheet, and the sheet for each character and prop
- the sprite list: what was checked, and what wasn't
- one line for each flag you left, with the reason; group the same flag across frames, such as `LN-1, frames 3 to 5: sparks, drawn on purpose`
- the frame count, the fps and which frames are held

Ask them to judge the motion at both sizes, then to pass or fail it. Never say that the animation passed. "The tool flagged nothing in the single frames" is as far as you can go, and it isn't a pass. If the frames ran as scenes, say that only their scale was checked.

## Rules

`references/rulebook/` holds every rule, one file per area, and its [README](references/rulebook/README.md) explains the levels. For motion, read [MO](references/rulebook/MO.md) and [TM](references/rulebook/TM.md) first, then [CS](references/rulebook/CS.md), [OL](references/rulebook/OL.md) and [RD](references/rulebook/RD.md).
