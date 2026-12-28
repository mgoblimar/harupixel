# Prompting an image model for pixel art

This works with any image model. It is HaruPixel practice: starting points to test, not measured results. If the model's own guide says otherwise, follow the guide.

## Describe the content, not the style

Spend the prompt on what is in the picture: the subject, its pose, its parts, their colours, the camera angle and where the light comes from.

Leave the style to things that hold it steady: a pixel art model or LoRA with its trigger word, a reference image if the model takes one, and your cleanup. A pile of style words ("8-bit, 16-bit, retro, masterpiece, highly detailed") pulls in different directions, and "highly detailed" works against a small sprite. If the model has no pixel art style of its own, one short phrase is enough, the same in every prompt of the project.

Don't name living artists, studios or games.

| Instead of | Write |
| --- | --- |
| a beautiful retro 16-bit masterpiece of a lantern | a brass lantern with a square base, four glass panes and a ring on top, lit from inside, seen from the front |
| cool fantasy tree, highly detailed | an old tree with a thick bent trunk and three round clumps of leaves, light from the top left |

## Say only what you want

Many models handle "no" badly, and naming a thing can add it. Write "an empty wooden table", not "a table with no food on it". Use a negative prompt only if the model has one.

## Use a flat background for cut-outs

For a sprite or a prop, ask for one subject, whole and centred, with space around it, on a plain flat background of one named colour.

- Choose a colour that isn't in the subject, so that the cut-out is clean. Magenta or bright green often works.
- Ask for no ground shadow by describing the subject as floating on the flat colour. Draw the shadow later by code.
- Remove the background before you reduce the colours, or its colour bleeds into the outline.

## Know the scale

Decide the final size first, then generate at a whole number of times that size. A 128 x 128 sprite made at 1024 x 1024 has 8 image pixels to each drawn pixel.

- Use a size the model was made for, and pick the final size to divide it evenly.
- Models rarely keep to the grid exactly. Measure the blocks in the result before you reduce it.
- Keep the scale the same for things that will share a scene, so their pixels match.
- Ask for few, large shapes. A detail smaller than one drawn pixel turns into noise.

## No text in images

Never ask a model for words, letters, numbers, flags or signs (GN-1). Ask for the blank object, such as "a blank wooden board on two posts", then draw the writing by code. Don't put quoted words in the prompt, because many models will try to draw them.

If letters or marks that look like writing appear anyway, paint them out or generate again.

## One character at a time

Generate each character alone and combine them by code (GN-2). Give each one the same light, scale and camera angle so that they fit together.

## Work in small batches

1. Write down the prompt, model, seed and size of every image, so that you can repeat a good one.
2. Make a few images, look at them, then change one thing.
3. Choose by shape and pose. Colours and stray pixels can be cleaned up; a wrong pose can't.
4. Clean up the one you chose, then run the checks. Don't show raw output as if it were finished.

If a paid service makes the images, tell the person the cost first, unless the project already says how much you may spend.
