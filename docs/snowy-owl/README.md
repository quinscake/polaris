# Polaris · Snowy Owl

![The Polaris canvas drawing in four poses, ready, curious, suited for launch and floating on a tether](polaris.png)

These four poses come from the drawing code in [index.html](../../index.html). For the cockpit, see the [animation baseline](ANIMATION.md). The standing poses are ready for reuse. To see the moon film, tap the Polaris name with reduced motion off; the [handbook](../../POLARIS-HANDBOOK.md#flight-sequence) says how to call up the older two. The star still switches focus.

There is also a [painted edition](painted/README.md): the same owl by lamplight, like an old oil picture, with 35 poses, a slate for words and numbers, a few chalk drawings, and one finished scene, a total eclipse. It is for covers, posters and slides. Everything below is about the flat owl in the app.

For a new illustration or simulation, start with the [transparent PNG](ready.png) or [scalable SVG](ready.svg). For a flight scene, use the [transparent suited pose](flight-suit.png). The sheets below show how to turn the character and open the wings. These files are references only. The app draws the owl locally without fetching these images.

## Character

The owl first appeared as a face looking out of a rocket window. The two defining traits are **intellect** and **persistence**. The owl notices small changes, waits for evidence and tries a different approach after a setback. A four-point star in each open pupil connects the character to the sky.

In a silent scene, show the thought before the action. The eyes find something, the head tilts, the body goes still, then the wings move. In a speaking scene, use short, specific observations. “The second light blinked later.” Acknowledge uncertainty. “One more reading should tell us.” Keep a quiet, steady manner.

## Drawing reference

![The front, a curious tilt and a flying pose](Model.png)

![Three-quarter, profile and back views](Turnaround.png)

- Give the owl a broad white dome, four short indigo dashes above three and swept **white feather brows** meeting in a shallow V. Leave a thin periwinkle shadow underneath. No ear tufts.
- Set round gold eyes in navy rims. Place one white four-point glint in each visible open pupil. Both pupils track the same point. A small navy diamond forms the beak.
- Use two little cheek flares on each side, a scalloped white ruff, and a pear-shaped torso with three diminishing pairs of blue breast marks. The neck stays hidden.
- Fold tapered white wings along the sides with pale blue and indigo bands at the tips. Show small white feathered feet with three dark talon tips per foot from the front. The short tail fans out behind in flight.
- In a profile, show one eye. In a rear view, leave the crown and back plain, with the ruff, wing bands and tail visible. Let hidden markings disappear naturally.
- Use broad geometric shapes, soft corners, crisp edges and cool cel shadows. Keep the eyes the warmest feature of the bird. Avoid black eyebrows, human hands, extra limbs and heavy contour lines. Default to natural plumage. A space setting needs no costume.

## Proportions and colors

With standing height set to 100, the head and ruff take about 46 units. The folded silhouette spans 68 and the cheeks span 57. The eye line sits 24 below the crown. Each eye is about 17 across, with centers 21 apart.

| Role | sRGB |
| --- | --- |
| Feather highlight | #FFFFFF |
| Ice shadow | #E8EBFF |
| Light wing bar | #A4B5FC |
| Chest markings | #6576CE |
| Crown dashes | #454FAE |
| Wing tips | #4653AC |
| Eye rims, beak and talons | #121C51 |
| Iris | #FFBF01 |

## Image request

Copy this and fill the brackets. Attach a standing image or the closest matching pose.

> Draw the same single snowy owl as in the reference and brief. Show [action] from [camera angle]. The gaze is fixed on [target]. Convey [thought] through [eye direction, tilt and wing position]. Place the owl [position in frame] in [setting], lit by [light]. Use [aspect ratio and crop]. Preserve the reference proportions, forehead pattern, gold eyes with white star glints, white feather brows, scalloped ruff and barred wings. Keep the silhouette clear. No extra characters, lettering or watermarks.

For example, show the owl in three-quarter view on the left of a wide frame. A flickering lamp catches its eye. One wing pauses over the switch as it waits for a second blink. Leave space along the line of sight.

## Simulation rules

Use the host’s observations to select a response. Never invent a reading or announce success from missing data. For each beat, give a visible action, pose, duration and optional line. End with the observation needed to continue if it is still unknown.

| Event | Response |
| --- | --- |
| Waiting | Ready. Breathe softly and keep the wings folded. |
| Something moves | Curious. Lead with the eyes, then tilt the head about 18 degrees toward the cue. |
| Incomplete information | Study. Compare two readings. Hold until more evidence arrives. |
| First miss | Retry. Blink once, adjust a single variable, then focus. |
| Repeated miss | Study again. Change the observation or ask for help. |
| Confirmed result | Found. Brighten the star reflections briefly, nod once, then relax. |

## In the bubble, without the suit

![The owl on a coffee break in space, from the drop drifting out of its mug to the galaxy in the cup](coffee.jpg)

In the [coffee film](ANIMATION.md#the-coffee-film) the owl keeps its own feathers and wears only a clear glass bubble: a thin blue and lilac rim, two white reflections at the upper left and a lavender tint at the bottom. The wings open into long feathers with indigo tips. In free fall nothing hangs: the wings float out, the legs draw up and the toes relax. `cfOwl` draws it from a pose and a face.

## Flight suit and vehicle

![From the window through launch, hyperspeed, the black hole and the quote](flight.jpg)

For a full-body scene outside the rocket, start with the [transparent pilot](flight-suit.png). Draw a round glass bubble about two thirds of the pilot’s full standing height. Keep a broad band of warm light above the brow, two white highlights at the upper left and violet glass behind the feathers. The lower white collar curves up at both ends. Keep the reflection below the eyes.

The white body is small and soft. A wing fills each tapered sleeve. Give the belly a lavender shadow, one blue tab and a gold star button. Two little blue boots pivot separately. In free flight, spread the sleeves, bend the legs unevenly and let an optional tether trail from the side of the suit. A seated pilot looks across the controls, blinks once and holds the gaze forward.

| Suit detail | sRGB |
| --- | --- |
| Bubble rim in sunlight | #FFF16D to #FFB51C |
| Glass behind the face | #351974 |
| White fabric and shadow | #FAFCFF and #AC9AF4 |
| Blue boots and highlights | #089DEA and #69E9FF |
| Star button | #FFBB38 |

**Illustration prompt**

> Draw the referenced snowy owl floating in a white one-piece spacesuit. Tilt its body slightly to the left. Let the eyes track a light just above the frame. Show the whole amber bubble helmet, white wing sleeves, a single star button, two small blue boots and a loose tether curving out to the right. Leave a clear gap around the silhouette. Keep the seven crown marks, white brows, gold eyes and star glints legible through the glass.

For the launch, show only the owl’s head in the round blue window. Use a white Saturn V with black roll markings, an escape tower, no lettering and no flag. Keep one vertical stack until the fall, where the current bends it. Build speed around the owl’s face, then pull back straight into the fall: a whirlpool of light draws the rocket into the black hole, which closes and floods the screen with light. The returning light forms the star above the quote.

## Drawing the owl inside Polaris

The cockpit in `lfPilot` calls `owlHead` directly. For the full body, paste [owl-body.js](owl-body.js) into the app script after `owlHead` and call `owlDraw`. Set `suit: true` to include `owlBodySuit` and `owlHelmet`. Both versions share `owlHead`. See the [flight sequence](../../POLARIS-HANDBOOK.md#flight-sequence) for shot timing.

The following example runs within the app script where the drawing functions are in scope. It assumes a 360 × 480 canvas with a 2D context named `g`.

```js
g.save();
g.translate(180, 166);
g.scale(132, 132);
owlDraw(g, { look: [0.85, -0.6], tilt: 0.3, brow: -0.4 });
g.restore();
```

| Control | Meaning |
| --- | --- |
| `look: [x, y]` | Use −1 to 1 on each axis. Positive values look right and down. |
| `tilt` | Head angle in radians, clockwise positive. About 0.3 gives a curious tilt. |
| `lid` | 0 for open, 1 for shut. Blink once between observations. |
| `brow` | −1 for raised, 0 for resting, 1 for focused. |
| `awe`, `pup` | Raise `awe` from 0 to 1 to brighten the glints. `pup` is a scale, normally 1. |
| `arch`, `turn` | `arch` from 0 to 0.25 opens the brows, for wonder. `turn` from −1 to 1 slides the face as the head turns. |
| `suit` | Pass `true` for the white suit and bubble helmet. |
| `float` | Move from 0 for a seated or standing pose to 1 for open wings and bent knees. |
| `kick` | Vary from −1 to 1 to swing the boots and wings as the owl floats. |
| `tether` | Pass `true` to draw a curved cord from the hip. Leave room on the right. |
| `bob` | Move the head vertically inside the helmet. Try ±0.012 in local units. |
| `horizon`, `roll` | Set reflection opacity from 0 to 1 and the reflected horizon angle in radians. Both default to zero. |

For a floating loop, call this once per frame with elapsed seconds `t` on a 600 × 450 canvas. Redraw the background first. To hold a still, use `t = 0`.

```js
function drawFloatingPilot(g, t) {
  const phase = t * 2 * Math.PI / 6;
  g.save();
  g.translate(236 + 13 * Math.sin(phase), 175 + 10 * Math.cos(phase));
  g.rotate(-0.54 + 0.076 * Math.sin(phase - 0.4));
  g.scale(113.5, 113.5);
  owlDraw(g, {
    suit: true, float: 1, kick: Math.sin(2 * phase - 0.61), tether: true,
    look: [-0.8, -0.57], brow: -0.49, tilt: -0.1, bob: 0.012 * Math.cos(2 * phase)
  });
  g.restore();
}
```

For a still image, choose a single pose. Preserve the films' reduced-motion ending. For changes to the drawing, compare a blink, focus and wonder at phone and laptop sizes. Check that each glint stays within a pupil and both eyes follow the same lamp.
