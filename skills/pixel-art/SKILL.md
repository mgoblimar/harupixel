---
name: pixel-art
description: Guides drawing, generating, cleaning up and reviewing still pixel art against a shared rulebook, with a tool that marks the pixels it flags. Use when making, fixing or reviewing a sprite, tile, tileset, prop, scene or palette, when doing cleanup on generated art, or when the user mentions pixel art.
license: MIT
---

# Pixel art

You propose; only a person passes, fails or accepts a fix.

For anything that moves, use the `pixel-animation` skill.

## 1. Install the tool

```sh
pip install "harupixel @ git+https://github.com/mgoblimar/harupixel@v0.1.0"
```

It needs Python 3.12 or newer. Skip this if `harupixel --version` already prints `0.1.0`. If it won't install, say so, judge the art by eye, and don't tell the person that it was checked.

## 2. Read the project's profile

Look for `harupixel.toml` in the project. It sets the palette file, the colour limit for sprites, size ratios between characters, and the rules the project overrides, each with a reason. Pass it to every check with `--profile`. It may also hold colours that the person accepted for one sprite, under `[accepted.<sprite>]`; add `--sprite <sprite>` when you check that sprite. Never add or change an accepted entry without the person's word: show the new colours from the CL-1 result first.

Without one, the tool uses the Endesga 32 palette and a limit of 16 colours. Tell the person that these are the defaults.

## 3. Plan before drawing

Settle these first, and state them in a line or two:

- **Size:** the canvas in real pixels at 1x, and the whole number it is scaled up by for export (CS-1). Take the size from the project's other art. Characters that share a frame keep the profile's size ratios.
- **Palette:** the few colours this piece needs, picked from the project's palette, as ramps from dark to light. Shadows are a darker, hue-shifted colour of the same ramp, not black (SH-2).
- **Light:** one side, top left unless the scene says otherwise (SH-1).
- **Outline:** 1 px on characters, none on backgrounds (OL-1).

Rules are in `references/rulebook/`, one file per area; its [README](references/rulebook/README.md) lists the areas and explains the levels. Read the files that fit the task: [CS](references/rulebook/CS.md) canvas, [LN](references/rulebook/LN.md) lines, [CL](references/rulebook/CL.md) colour, [SH](references/rulebook/SH.md) shading, [OL](references/rulebook/OL.md) outlines, [RD](references/rulebook/RD.md) readability, [GN](references/rulebook/GN.md) generated art. `assets/examples/` has a good and a bad picture for each rule that the tool checks.

## 4. Make it

### Draw by code

Best for small sprites, tiles, icons, text, signs and anything that must match existing art.

1. Draw at 1x on a canvas with a clear background. Use whole pixel positions and no anti-aliasing, so every pixel is fully solid or fully clear.
2. Work from large shapes to small: silhouette, then flat colours, then shade and light, then details.
3. Keep the script, so that a fix is a change to the code and not a new drawing.
4. Save as PNG, never JPG.

For a tile, also draw it repeated 3 by 3 and look for seams and for marks that repeat too clearly.

### Generate, then clean up

Best for backgrounds, detailed props and one-off characters. Read [references/prompting.md](references/prompting.md) before writing a prompt.

These rules are MUSTs:

- A model never draws text, flags or signs (GN-1). Leave the space blank and draw them by code.
- Two characters who interact are generated apart, then combined (GN-2).
- A person has read the licence of the model and any LoRA, and it allows this use (GN-3). If you can't tell, ask.
- Generated art is never final without cleanup, checks and a person's pass (GN-4).

Cleanup, in this order, always on a copy of the raw image:

1. **Cut out** the subject, if it needs a clear background.
2. **Reduce to 1x.** Find how many image pixels make one drawn pixel, and give each drawn pixel one colour: the most common one in its block, not the average. If the blocks don't line up, find the grid's offset before you reduce.
3. **Map to the palette.** Use the nearest palette colour, without dithering. Scenes can keep their own small palette.
4. **Harden the edges** of a sprite: every pixel fully solid or fully clear.
5. **Fix by hand or by code** what is left: lone pixels, broken outlines, merged shapes, wrong details.

If the shapes themselves are wrong, generate again. Cleanup can't fix a bad pose or a wrong object.

## 5. Check your own work first

Do this before you show anything:

1. Run the check on the 1x image:

   ```sh
   harupixel check hero.png --profile harupixel.toml --out harupixel-out
   ```

   Leave out `--profile` if there is none. Add `--kind scene` for a background or full scene; it runs only the scale check (CS-1), so also check each character and prop in the scene alone, as a sprite, reused ones included. Give a folder instead of a file to check a batch and get a contact sheet. `--out` can't be the art's own folder.

2. Read the JSON. The command exits with 0 even when it flags something. Exit code 2 means that it couldn't read the input, so nothing was checked.
3. Open the picture and `overlay.png`, or `sheet.png` for a batch, and look at them yourself. The tool runs only five checks. Judge the light, the outline and whether it reads at 1x by eye.
4. Fix what you can by redrawing or regenerating. Don't blur, crop or recolour just to silence a flag.
5. Run the check again on the new version, and look again.

Repeat until every flag is fixed or you have a reason to leave it. Stop and ask if two rounds in a row don't help.

What the levels mean for a flag:

- **SHOULD** (CS-1, CS-2, LN-1, CL-1): fix it, or write the reason you left it.
- **MAY** (CL-2, colour count): a hint. Look for colours that do no work, and leave the rest.

LN-1 is flagged only when more than 2% of the visible pixels are lone, so an image with no flags can still have a few. To keep lone pixels that are meant to be there, such as eyes, save a mask beside the image as `<name>.keep.png`: the same size, black, with those pixels white. Mark only what you would defend to the person, never pixels you just want to stop hearing about.

## 6. Show the person

Show all of this together:

- the picture at 1x and at the export scale
- the overlay, or the contact sheet for a batch
- one line for each flag you left, with the reason: `LN-1, 9 lone pixels: sparks on the anvil, drawn on purpose`
- each override the profile applied, and any keep mask you made

Then ask them to pass or fail it. Never say that the art passed. "The tool flagged nothing" is as far as you can go, and it isn't a pass.
