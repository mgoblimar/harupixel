# LN: Lines and clusters

### LN-1 SHOULD: no orphan pixels on a sprite
Every pixel touches another pixel of its own colour, except eyes, highlights or a detail the profile names.
- Why: a lone pixel reads as noise at 1x.
- Check: auto (orphans). Threshold: over 2% of the visible pixels on sprites; scenes not checked.
- Since: 0.1. Source: [Pedro Medeiros, Pixel Grimoire #2](https://medium.com/pixel-grimoire/how-to-start-making-pixel-art-2-bcd705cb04d7).
