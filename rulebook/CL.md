# CL: Colour

### CL-1 SHOULD: a sprite uses only its palette's colours
Every colour on a sprite is in the profile's palette file, which is Endesga 32 by default.
- Why: shared colours tie the artwork together, and stray ones often come from blurring or smudging tools.
- Check: auto (off-palette). Threshold: 0 pixels outside the palette on sprites; scenes keep their own colours.
- Since: 0.1. Source: [cure, The Pixel Art Tutorial](https://pixeljoint.com/forum/forum_posts.asp?TID=11299).

### CL-2 SHOULD: a sprite keeps to the profile's colour limit
A sprite uses no more colours than the profile allows, which is 16 by default.
- Why: a small palette is easier to control, and each colour change counts for more.
- Check: auto (colour count). Threshold: the profile's limit on sprites; scenes not checked.
- Since: 0.1. Source: [cure, The Pixel Art Tutorial](https://pixeljoint.com/forum/forum_posts.asp?TID=11299), for small palettes; [Derek Yu, Pixel Art Tutorial: Basics](https://derekyu.com/makegames/pixelart.html), for 16 as a common size.
