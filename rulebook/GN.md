# GN: Generated art

### GN-1 MUST: a model never draws text, flags or signs
Draw words, flags and the writing on signs by hand or by code; a model may draw a blank sign to write on.
- Why: image models get letters and flag details wrong.
- Check: eye.
- Since: 0.1. Source: HaruPixel practice.

### GN-2 MUST: two interacting characters are drawn separately, then combined
Generate or draw each character alone, then place them together by hand or by code.
- Why: every model tried so far failed to draw two characters interacting.
- Check: eye.
- Since: 0.1. Source: HaruPixel practice.

### GN-3 MUST: every model, LoRA and training image passes a licence check first
Before using a model, a LoRA or a training image, a person reads its licence and confirms that it allows the planned use; if the licence can't be read, don't use it.
- Why: a licence problem found after release can't be drawn over.
- Check: eye.
- Since: 0.1. Source: HaruPixel practice.

### GN-4 MUST: generated art is never approved without cleanup, checks and a person's pass
Clean up every generated image, run the checks on it and show both to a person, who alone can pass it.
- Why: raw output often breaks the pixel grid and the palette, and a check can't judge whether the art is good.
- Check: eye.
- Since: 0.1. Source: HaruPixel practice.
