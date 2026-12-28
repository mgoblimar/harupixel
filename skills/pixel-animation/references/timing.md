# Timing

Defaults: **12 fps**, and cycles of **8, 6 or 4 frames** (TM-1). They are starting points. The person's eye at 1x decides.

## The cycle table

At 12 fps one tick is about 83 ms. A shorter cycle holds some frames longer, so that every version takes 8 ticks, about 0.67 s, and keeps the same speed.

| Frames | Ticks for each frame | Use it for |
| --- | --- | --- |
| 8 | 1 1 1 1 1 1 1 1 | The smoothest, and the most drawing |
| 6 | 1 1 2 1 1 2 | A good middle for most cycles |
| 4 | 2 2 2 2 | The key poses only; small sprites |

In the 6-frame row, the held frame is the passing pose of each step.

This follows Raymond Schlitter's run cycles, where 8 frames show for 80 ms each and 4 frames for 160 ms ([Pixelblog 8](https://slynyrd.com/blog/2018/8/19/pixelblog-8-intro-to-animation)). The 6-frame row is HaruPixel's own fit to 12 fps.

Make the whole cycle slower for a tired, heavy or large character by adding ticks, not frames.

## Holds in a preview

`harupixel preview` shows every frame for the same time. To hold a frame, save it again under the next number. For the 4-frame cycle at 12 fps, that makes 8 files: `01` and `02` are the same picture, `03` and `04` are the next, and so on.

Keep these copies in a preview folder, and note the holds as ticks in the animation's data. An engine or a video script can then hold one frame without copies.

## Walk

| Pose | Body height | Legs |
| --- | --- | --- |
| Contact | Lowest | Furthest apart; the front heel lands |
| Passing | Tallest | Cross under the body |

A cycle is contact, passing, contact, passing, with the legs swapped in the second half. Eight frames add an in-between after each of the four. The arms swing opposite the legs. Source: [Pixelblog 50](https://www.slynyrd.com/blog/2024/5/24/pixelblog-50-human-walk-cycle).

To keep the feet from sliding, move the body forward by as much as the planted foot moves back under it. If the character stays in place, move the ground by that much.

## Run

Start from the contact and passing poses, as in a walk, and lean the body forward. If you cut frames from 8, first remove the ones that look most like their neighbour, and keep the contact and passing poses (Pixelblog 8).

## Idle

- Move little, but move: a breath of 1 px in the body is often enough. On a tiny sprite even 1 px is a big move, so a blink or a small gesture can work better.
- Let the hands move a little more than the body.
- Play the way down faster than the way up, to give weight. Schlitter uses 100 ms a frame up and 50 ms down for a fighting stance ([Pixelblog 52](https://www.slynyrd.com/blog/2024/9/26/pixelblog-52-idle-fighting-stance)). At 12 fps, hold each frame up for 2 ticks and each frame down for 1.

## One-off actions

A hit, a jump or a throw doesn't loop. Give it an uneven rhythm:

| Part | Timing |
| --- | --- |
| Wind-up | Hold a little longer than feels right |
| Action | Fast: 1 tick a frame, with one smear frame if it needs it |
| Impact | Hold 1 or 2 extra ticks on a strong hit |
| Recovery | Go 1 px past the resting pose for one frame, then settle |

Source for the holds, the smear and the overshoot: [Pixelblog 9](https://www.slynyrd.com/blog/2018/9/8/pixelblog-9-melee-attacks).

## When it looks wrong

| It looks | Try |
| --- | --- |
| Sluggish | Remove in-betweens; push the key poses further apart |
| Weightless | Hold the wind-up longer; make the way down faster |
| Mechanical | Uneven holds; let loose parts arrive later |
| Jittery | Move parts by whole pixels, in one direction at a time |
| Stuck once a loop | Remove the last frame if it repeats the first |
