# Polaris · Snowy Owl

![The Polaris canvas drawing in four poses, ready, curious, suited for launch and looking up in orbit](polaris.png)

These four poses come from the drawing code in [index.html](../../index.html). The launch film follows the pilot from the cockpit to orbit. The standing poses are ready for reuse. To replay the launch, tap the Polaris name with reduced motion off. The star still switches focus.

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

## Flight suit and vehicle

![Six shots from the launch film, from the owl's eye to the North Star](flight.jpg)

Fit the suit to the owl. The folded wings form the sleeves, with pearl shoulder caps, overlapping navy plates and thin cyan seams. The boots echo three talons on each foot. The gold star sits inside a single tilted orbit on the chest. The helmet has a dark liner and a clear curved visor. Keep the amber irises and white brows easy to read. A reflected horizon can cross the lower visor as the eyes lift.

The CT-01 vehicle carries the same star on a pearl hull, a dark swept canopy and two detachable side boosters. Its blue plume and the owl’s gaze both lead toward the star. For a cockpit illustration, keep the panel low in the frame and leave room for the wing caps. For a wide launch shot, show the ridge and observatory in silhouette.

## Drawing the owl inside Polaris

Use `owlDraw` in the launch film block of `index.html`. The cockpit in `lfCabin` calls the same function as the standing pose. Set `suit: true` to include `owlBodySuit` and `owlHelmet`. The natural owl and pilot share `owlHead`. See the [flight sequence](../../POLARIS-HANDBOOK.md#flight-sequence) for shot timing.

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
| `suit` | Pass `true` for the pearl and navy suit and helmet. |
| `horizon`, `roll` | Set reflection opacity from 0 to 1 and the reflected horizon angle in radians. Both default to zero. |

For a still image, choose a single pose. Preserve the launch film's reduced-motion ending. For changes to the drawing, compare a blink, focus and wonder at phone and laptop sizes. Check that each glint stays within a pupil and both eyes follow the same lamp.
