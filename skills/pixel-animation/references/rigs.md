# Code rigs

A rig is a character drawn as separate parts that code moves around joints. This guide is HaruPixel practice, and it fits people, animals and creatures alike.

## Parts

Draw each part once, at 1x, on a clear background: head, torso, upper arm, lower arm, hand, thigh, shin and foot. Small sprites need fewer. Below about 32 px tall, one piece for each arm and leg is usually enough.

- Draw parts to overlap at the joint by 1 or 2 px, with a round end, so that no gap opens when they bend.
- Keep limbs at least 2 px thick, so that they can hold a light and a dark side.
- Draw a second version of a part when it has to look different, such as an open hand or closed eyes. Don't stretch one drawing to do both.

## Joints

- Each part has one joint, stored as a whole pixel position inside its own picture, and one parent. The torso is the root.
- The usual chain is torso to upper arm to lower arm to hand, torso to thigh to shin to foot, and torso to head.
- Work out positions from the root outward. Moving the torso moves everything that hangs from it.
- To plant a foot, fix its position first and work out the knee from the hip and the foot. Otherwise the foot slides.
- Knees and elbows bend one way only. Set limits.

## Moving parts without breaking the pixels

- Calculate in fractions if you like, but round to whole pixels when you draw. Round the final position once, not at every joint, or the errors add up.
- Rotating a small part by a free angle tears its outline and leaves lone pixels. It's better to draw the limb by code between its two joints, or to keep a few hand-drawn angles and choose the nearest.
- If you do rotate, use nearest-neighbour, then repair the outline. Never use smooth rotation: it makes half-transparent and off-palette pixels.
- Never scale a part by a fraction. For squash and stretch, redraw it or move rows of pixels.

## Layer order

Draw from back to front. For a character that faces the side:

1. far arm
2. far leg
3. tail, cape or anything worn on the back
4. near leg
5. torso
6. near arm
7. **head, on top**
8. hat, hair and anything else worn on the head

- **The head goes on top.** Shoulders, arms and collars pass behind it. The face carries the character, so nothing should cover it by accident.
- Change the order on purpose only, for named frames, such as a hand that covers the mouth in surprise. Put it back afterwards.
- Colour the far arm and leg one shade darker, so that the eye can tell them from the near ones.
- An outline drawn around the finished figure looks cleaner than one around each part. If the parts have outlines, remove the lines where they join.

## Clear shapes

Fill the figure with one flat colour and look at it at 1x. You should still be able to tell what it is doing.

- **Hands stay clear of the face.** Leave at least 1 px of background, or a clear change of colour, between them. A hand near the chin quickly reads as part of the face.
- **Leave space between the hands**, unless they hold the same thing. Two hands that touch become one lump.
- **Leave space between the feet** in standing and contact poses. They can cross in the passing pose, and that is when the darker far leg helps.
- Leave some background between the arms and the body in the key poses.
- Whatever a character holds is a part of its own, with the hand as its parent, and it stays clear of the face too.

## Driving the motion

1. Store each key pose as data: one offset or angle for each joint. Keep the poses apart from the drawing code.
2. Animate the legs first, then the arms, the head and the whole body, one section at a time through every frame ([Pixelblog 25](https://www.slynyrd.com/blog/2020/1/23/pixelblog-25-motion-cycles)).
3. For a walk or run, the second leg uses the first leg's motion, half a cycle later. The arms swing opposite the legs.
4. Loose parts copy their parent's motion a frame or two late.
5. Four legs: get one pair right first, then offset the other pair. Check that each planted foot stays put.

Use a fixed seed for anything random, such as a blink, so that every render is the same.

## Test the rig before animating

Draw these four and look at them at 1x:

- the resting pose
- the arms and legs as far as they go, both ways
- the passing pose, with the legs crossed
- the head turned or tilted as far as it goes

Look for gaps at the joints, parts in the wrong order and lost outlines. Then run `harupixel check` on the folder.
