# CS: Canvas and scale

### CS-1 SHOULD: scale by whole numbers only
Enlarge pixel art by a whole number with nearest-neighbour scaling, such as 200% and not 250%.
- Why: any other scale makes some pixels wider than others or blurs their edges.
- Check: auto (scale). Threshold: the pixel block size is a whole number, on sprites and scenes.
- Since: 0.1. Source: [Derek Yu, Pixel Art Tutorial: Basics](https://derekyu.com/makegames/pixelart.html).

### CS-2 SHOULD: no half-transparent pixels on sprites
Every pixel of a sprite is either fully solid or fully clear.
- Why: a soft edge is mixed for one background and stands out on another.
- Check: auto (alpha). Threshold: 0 pixels with alpha other than 0 or 255 on sprites; scenes not checked.
- Since: 0.1. Source: [Lux, Anti-Aliasing Fundamentals for Pixel Artists](https://pixelparmesan.com/anti-aliasing-fundamentals-for-pixel-artists), which allows them for effects; [Derek Yu, Pixel Art Tutorial: Basics](https://derekyu.com/makegames/pixelart.html).
