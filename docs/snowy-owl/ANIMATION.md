# Polaris intro films

Three silent films can play before the quote: [the moon](#the-moon-film) and [the incense](#the-incense-film), in turn, and very rarely [the launch](#the-launch-film). All are code in [index.html](../../index.html), drawn from elapsed seconds: the launch from paths, the moon and the incense from small paintings kept in the same file. The incense film took the place of a coffee film (23 to 27 Dec), whose code and notes are in the repo's history. There is no player to maintain.

The moon and the incense film take turns, and every 40th time on a device the launch plays (`introScene`, `INTRO_RARE`). All end with one star above the quote, so everything after `release` is shared: `lfWrite`, the words, the name under them.

## The launch film

The editable source is the **launch film** block. Start with `LF_CUES` for timing and `LF_ART` for appearance.

![Twelve frames from the launch with timestamps](flight.jpg)

### Brief for the next animator

Keep the pilot recognizable through the white feather brows, seven crown marks and gold eyes. Show only the head inside the round window. Preserve the [full suit](README.md#flight-suit-and-vehicle) for scenes outside the cockpit.

Keep a single, unlettered Saturn V with black roll markings, no flag and no separation. The centerline stays vertical until the fall. Show the jump to hyperspeed while the camera is still on the owl. Keep the brightest streaks outside the eyes. From there it runs straight into the black hole with no pause: the rocket is already wrapped in light when the camera pulls back, space is wound up around the hole, and the same current draws in the light, the rocket and its wake, nose first and faster all the way. The hole closes to one point, and the burst floods the whole screen. The light gathers back into one star above the quote. Who said it comes up under the words once they are written.

### Timing sheet

All times are seconds after playback begins. The storyboard shows selected frames. The code sets the exact timings.

| Cue in `LF_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Eyes check three lamps, blink, then settle forward. |
| `reveal` | 1.61 | Pull back through the window toward the launch pad. |
| `ignite`, `lift` | 2.75, 3.15 | Light the engines, then raise the stack. |
| `approach`, `face` | 5.42, 6.28 | Return to the window as the owl looks up. |
| `accelerate`, `fast` | 6.16, 7.16 | Speed builds across the glass. The camera is still close at full speed. |
| `pullBack`, `wide` | 7.46, 8.16 | The camera pulls back. The hole comes down into view ahead of the nose, with the light already winding around it. |
| `dive` | 7.97 | The nose clears the hole's edge and the fall begins. The nose is in at 8.4, the engines at 9.2. |
| `swallowed` | 9.34 | The rocket is in. The hole closes and pulls the rest of the light after it. |
| `burst` | 9.58 | One point of light, then the whole screen: full by 9.7, opening from the middle at 9.9, clear by 10.6. |
| `reverse` | 10.72 | The dust turns and runs back. |
| `release` | 11.54 | Meet the page star. 0.25 seconds later the light starts writing the quote, one word at a time, over about 1.6 seconds. |

### Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Gaze, blink, lamps | `lfPilot` calls `owlHead` directly | Keep the torso, boots and collar out of the window. |
| Camera moves | `close`, `retreat` and `lfGlide` in `lfDraw` | The camera zooms in log scale. Pull-backs from the window start gently and the push-in settles gently, so the close end never jumps. The access arm swings away in the wide shot. |
| Speed | `lfPhase`, `lfTunnel`, `lfStream` | `fast` precedes `pullBack`. The face stays clear of radial trails. The light never slows on the way in. |
| Rocket silhouette | `LF_HULL`, `lfHull`, `lfBand`, `lfRocket` | Draw one half-profile in engine-skirt units, then mirror it. |
| Whirlpool | `lfHoleAt`, `lfArm`, `lfStream` | One set of spirals for everything. The arms, the light, the rocket and its wake must all follow `lfArm`, or something starts to drift on its own. |
| Fall and stretch | `lfFallen`, `lfPhoto` | The rocket is one picture drawn in 64 slices, each at its own distance (`dist`) and width (`thin`), so nose, bands, window and tower move together. |
| Hole | `lfHole` | Draw the far disk first, then the rocket, then the shadow and the near disk over it. |
| Burst and return | `lfBurst`, `lfRays`, `skyPole` | One rise and one fall of brightness. It moves onto the measured page star while the screen is white. |
| Quote | `introQuote`, `introLine`, `introWords`, `lfWrite`, `.intro.is-lead .intro-q .w`, `.intro-by` | Keep source data, translated sayings and optional North Star text. Render the quote as page text. Each word arrives warm out of the star's glow and cools to the page colour; `lfWrite` moves a faint band of light down the lines in step. |

The fall is a drawing, not a simulation. Its idea comes from the river model of black holes, in which space itself runs into the hole and carries everything along ([Hamilton and Lisle, 2008](https://doi.org/10.1119/1.2830526)). In that model the river falls straight in, even for a turning hole; the spiral here is for looks. The rule is water running down a drain: a point at distance d0 falls to d, with d² = d0² − flow, so what goes in gets as much thinner as it gets longer. The stars behind are pushed outward by the lens equation of a point mass. The burst and the return are fiction.

The burst is one flash. Web guidelines allow at most three in a second ([WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)); keep it at one, with no flicker inside it. Reduced motion skips the film.

### Five adjustments

- `LF_ART.streaks` sets the number of radial trails in the close-up. Start at 156. Reduce this first if the close-up is slow on a phone.
- `LF_ART.stream` sets the number of light trails in the fall. Start at 216. Reduce this first if the fall is slow.
- `LF_ART.twist` sets how tightly space is wound. Start at 0.92. At 0 everything falls in straight lines.
- `LF_ART.shadow` sets how large the hole gets, as a fraction of the shorter screen side (in landscape, of 0.62 of the height). Start at 0.31.
- `LF_ART.y` sets how far down the screen the hole ends up and bursts. Start at 0.335 of the height.

For a longer close-up, move `pullBack`, `wide` and all subsequent cues later by the same amount. Leave `fast` in place. Keep `dive` 0.51 seconds after `pullBack`: that is when the nose clears the hole's edge, and earlier the tower would jump behind it. Each film's `lead` moves the page star and quote with its `release`. Keep motion a function of time so replay, resizing and dropped frames all land on the same pose.

## The incense film

![Twelve frames from the incense film with timestamps](incense.jpg)

The editable source is the **incense film** block (`wc…`, `WC_…`), with the **painted films** block above it (`ink…`), which it shares with the moon film. It lasts 7.5 seconds, and everything comes to rest at 11. It was made anew on 31 Dec, the owner's request: the moon film's six techniques, and "change it to something different than what the cloud scene looks like". The one before (27 to 31 Dec), a landscape on silk with the six stars of learning, is in the repo's history.

### Brief for the next animator

Inside a dark temple hall hung with great coils of incense, dawn falls through the roof in shafts. The smoke in the light becomes a school of carp that swims up it, and at the top they turn to light and meet in the star above the words. In the old story, the carp that swims up the waterfall at the Dragon Gate becomes a dragon; in China it long stood for passing the civil service examinations. So what is asked for goes up as smoke, and arrives as light.

Hushed and close, then awe, then calm. Dramatic, but never loud: slow starts, soft stops, no flashes. Everything the moon film is not: indoors, at daybreak, warm and deep. Lacquer red, old gold, bronze and brown-black; the only cool notes are the painted blue and green bands on the beams. Thin ink lines and flat washes, like an old Chinese painting drawn by an anime studio, never like a 3D render. The student has their back to us, so it can be anyone; never add a face. No owl. The character on the burner is 文, writing.

The owner named six techniques. What each does here:

| Technique | In this film |
| --- | --- |
| Hard surface modeling | The hall, built piece by piece: columns with brackets, painted beams, lattice doors, the altar screen, the bronze burner, the candle stand, the lanterns. |
| Displacement mapping | The pattern and the clouds pressed out of the burner's bronze, the lotus stones under the columns, the carved gold screen, the cracked ash on the burning coil. |
| Flocking simulation | The carp (`wcSchool`): each keeps its distance, goes the way its neighbors go, and stays with them. One leads. |
| Volumetric light | The shafts (`wcShafts`), worked out in every frame. The hanging coils cut their shadows into them. |
| Subsurface scattering | Light that goes into a thing and comes out elsewhere: the wax of the candles, the silk of the lanterns, the fins of the carp (`wcPaintFins`). |
| Procedural animation | Everything that moves, from formulas: the camera, the coils, smoke, flames, embers, dust, bodies and fins. |

The coils lean on those that hang in the Man Mo Temple in Hong Kong, which is dedicated to the gods of literature and of war. The hall is invented; no real one is copied. That the sun falls through the roof there like this was not confirmed.

### Timing sheet

| Cue in `WC_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Dark until the paintings are ready (2.5 seconds at most, `is-held`), then up in 0.9 seconds: the burning end of a coil, close up, the hall out of focus behind it. |
| `back` | 0.50 | The camera draws back and down, in one breath, until 5.9. By 2.5 all is sharp. |
| `dawn` | 2.30 | The first sun falls through the roof, full at 4. Smoke gathers in it. |
| `line` | 2.60 | It looks once more whether its quote is still to come. The quote has been in since the start, unseen. On wide screens the black bars open from here to 4.8. |
| `school` | 2.90 | The smoke turns into carp, one after the other: across the hall, low past us, over the student, and up the beam. |
| (the first is light) | 6.02 | The leader turns into light, then each of the others, until 7.5. |
| `release` | 7.50 | All the light has met in the page star. 0.25 seconds later it starts writing the quote. A soft shade has come up behind the words. |
| `rest` | 11.00 | Everything stands still. From here nothing is drawn any more. |

### How it was painted

[incense-art](incense-art/scene.py) holds the painter, for Blender 5: `blender --background --python scene.py`. No picture was used. Each file in `models/` builds one thing in three dimensions and photographs it, by candlelight and in the first sun, with its depth and slopes. A painter then reads those photographs and paints from them: flat washes and ink lines. The results land in `art/` (small) and `art/large/`. The small ones are `WC_ART` in `index.html`, for a phone and as a reserve; the large ones are in `intro/`, for any screen over 500 px (`INK_BIG` in `inkLoad`). After repainting one, change both.

There are sixteen, eight things in two lights (`_dim` and `_day`): a column, a beam, the far end of the hall with its altar, the burner, the candles, the student, a lantern, and the burning end of a coil. Everything is painted twice in each frame, and the shafts decide where the second light shows (`both` in `wcScene`). The coils, the carp, the smoke, the flames, the roof and the floor have no painting: they are drawn from formulas, so they can be seen from every side.

### Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Where things stand | `wcLayout`, `WC_ROWS`, `WC_COILS` | All of it follows from the screen's shape, the star and the words, in meters. Under wide words the front columns step aside (`gate`), so they never hide the student. |
| The camera | `wcEye` | One long breath, no cut. It starts at the burning end of the first coil. |
| The shafts | `wcShafts`; `from` and `to` in `wcLayout` | Drawn 300 dots wide, whatever the screen, then smeared along the way of the light. |
| The way of the carp | `marks` in `wcSchool` | Worked out once, in about 0.02 seconds. The leader follows it at one even pace. None changes from behind the burner to the front while it swims. |
| The look of a carp | `WC_GIRTH`, `wcPaintFins`, `wcCarp` | The body follows the way its head has taken. The fins are painted once, for eight strengths of the sun. |
| A coil | `wcWound`, `wcCoil` | One long line, sorted into its far and its near side. The number of points never changes while it is seen, or it shimmers. |
| The smoke | `wcWisp` | Soft threads that fold over themselves. Less of it over the words on a phone. |
| The air the carp stir | `wcBreath` | One push, and it swings back softly. |
| The shade behind the words | `wcShade` | Of 864 words measured on 12 screens, 861 stand out by 4.5 to 1 or more. The lowest is 3.8, in the small North Star line. |
| A painting | `WC_ART`, `WC_BOX` (its corners, in meters) | Keep all sixteen under 160 KB together. The large ones in `intro/` have the same corners. |
| Speed on slow devices, no stops | `inkDraw`; `f.first`, `inkRehearse` | As in the moon film. What stands still once the camera rests is painted once (`wcStill`). |

## The moon film

![Twelve frames from the moon film with timestamps](moon.jpg)

The editable source is the **moon film** block (`mn…`, `MN_…`; the cranes `mc…`, `MC_…`), with the **painted films** block (`ink…`), which it shares with the incense film. It lasts 7.4 seconds, and everything comes to rest at 11. It was made anew on 31 Dec, the owner's request: "make it dramatic and cinematic". The ones before, on the incense film's valley (27 to 31 Dec) and in the Baroque style with the owl (25 to 27 Dec), are in the repo's history.

### Brief for the next animator

A wind bell stirs under a pavilion's eave; the clouds tear open, moonlight falls through them in shafts, a flock of cranes climbs the light and crosses the moon, and one spark of it falls to the star above the words. Dark and close, then awe, then relief. Dramatic, but never loud: slow starts, soft stops, no flashes. The moon was there all along; that is the point of the film, so it stays. Ink, stone blue and stone green by night, warm only in the moon, in light that comes through things, and in the windows, where someone is still awake. No figure and no owl. It must not look like a 3D render: ink and washes finish every surface.

The owner named six techniques. What each does here:

| Technique | In this film |
| --- | --- |
| Hard surface modeling | The pavilion, built tile by tile: roofs, brackets, railings, lattice doors, bells. |
| Displacement mapping | Plain columns pushed into mountains by a height map, whose relief the ink follows. The bark of the pine, the heads of the clouds and the moon's craters too. |
| Flocking simulation | The cranes (`mnFlock`): each keeps its distance, goes the way its neighbors go, and stays with them. One leads. |
| Volumetric light | The shafts (`mnShafts`), worked out in every frame from the gaps between the clouds, so they move as the clouds do. |
| Subsurface scattering | The glowing edges of the clouds, the cranes' wings against the moon (`mcTones`), the paper windows. |
| Procedural animation | Everything that moves, from formulas: the camera, twelve bells, wings, clouds, mist, lamplight. |

The cranes lean on "Auspicious Cranes" (瑞鶴圖), the silk painting of 1112 attributed to Emperor Huizong. No part of it is copied. They beat their wings about once a second, slow on purpose; no measured rate for cranes was found.

### Timing sheet

| Cue in `MN_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | The clock starts when the paintings are ready (`begin` in `introOpen`), 2.5 seconds after the tap at the latest. Up from the dark in 0.9 seconds: the eave, close up. The quote is in already, unseen, because the cranes fly around the words. |
| `part` | 1.20 | The clouds draw apart, from the moon outward. Their edges catch the light from about 0.6 on, the ones near the moon first. The camera draws back from 0.3 to 6.9 in one move. |
| `line` | 2.60 | Is the quote still to come in this round? If another device has shown it meanwhile, another one goes in, and the picture and the cranes glide to their new places in 1.2 seconds. |
| (day) | 3.20 | The moonlight spreads over the valley until 4.8. The shafts are strongest from 2.7 to 3.9. |
| `turn` | 4.70 | The moon moves to its place beside the words, or above the star on a tall screen. The cranes turn away from it. |
| `fall` | 6.00 | One spark leaves the moon for the page star, on a thread of light. |
| `release` | 7.40 | It meets the star. 0.25 seconds later the light starts writing the quote. |
| `rest` | 11.00 | Everything stands still. From here nothing is drawn any more. |

### How it was painted

[moon-art](moon-art/scene.py) holds the painter, for Blender 5: `blender --background --python scene.py`. No picture was used. Each file in `models/` builds one thing in three dimensions and photographs it once for every light, with its depth and slopes. A painter then reads those photographs and paints from them: flat washes in two or three tones, and ink lines where forms meet. The results land in `art/` (small, in `MN_ART`) and `art/large/` (in `intro/`, for any screen over 500 px, as in the incense film). In the app `moon` is called `moon_lit`, and `mist_0` to `mist_2` are `haze_0` to `haze_2`. After repainting one, change both.

There are twenty: three clouds, each in full moonlight (`_free`) and with only its edges lit (`_edge`); the mountains left and right, the pine and the pavilion in moonlight, and the pavilion's lamps; the eave close up; the bell and its plate by night and by moonlight; the moon; three mists. `mnMake` makes the rest from them once: everything by night, the same mountains far away, and small black shapes that stop the light. Of the moon's seas and craters, 21 were checked against published tables: all stand within about one degree of their true places. The valley is drawn twice, by night and by moonlight, and the light itself decides where the second one shows (`both` in `mnScene`).

### Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Where things stand | `mnLayout` | All of it follows from the screen's shape, the star and the words. The pavilion and the pine stand beside the words where there is room, and below them on narrow screens. |
| The camera | `mnEye`, `MN_FAR` | One long breath, no cut. It starts at the corner of the top roof (`tip`). |
| The clouds' places and ways | `MN_SKY`, `MN_HIGH` | They cover the whole moon at the start, on every screen shape, and rest beside the words. |
| The shafts | `mnShafts` | Below the moon only. Drawn 300 dots wide, whatever the screen. |
| The cranes' flight | `lead` (the leader's way), `arch` and `ring` (where they go after the moon) in `mnFlock` | Worked out once, in about 0.1 seconds. No crane over a word or the star once they show; each flies the way it faces. |
| The look of a crane | `MC_INK`, `MC_BODY` and the other `MC_…`; `mcDraw` | The bones beat by formula and every feather follows. Fewer feathers when it is small. |
| Where the moon ends | `m1` and `r1` in `mnLayout` | It never touches the star or the words. |
| Night and moonlight | the sky colours in `mnScene`; `mnDusk` in `mnMake` | Under long words the pale horizon stays lower (`low`), so they stay easy to read. |
| A painting | `MN_ART`, `MN_AT` (its corner and size) | Keep all twenty under 160 KB together. The large ones in `intro/` have the same corners. |
| No stops while it moves | `f.first`, `inkRehearse` | A browser stops for a moment the first time it draws the paintings or draws in a new way. These moments are painted unseen, one at a time, while the screen is still dark. |
| Speed on slow devices | `inkDraw` | After four slow frames it paints smaller, and full size again at rest. Not when the script itself takes the time: then a smaller picture is no faster, only blurry. |

## Review before committing

Use the [handbook checks](../../POLARIS-HANDBOOK.md#10-changing-polaris-safely) and synthetic data. Tap **Polaris** to play the intro; the handbook says how to call up the other two. Inspect portrait and landscape, short and long quotes, and a translated saying. In the launch film, verify that the rocket goes in at the hole's edge and never shows over the hole, that nothing stands still between the close-up and the burst, and that the light returns before the words show. In the incense film, check that the carp are gone when the words show, that the student is in full view on a sideways phone with a long quote, and that nothing shimmers at the coils. In the moon film, check that the clouds hide the moon at the start, that it touches neither the star nor the words at the end, and that no crane flies over them. Try tap and keyboard dismissal. With reduced motion enabled the words and still sky should appear immediately.

The last frame of each storyboard illustrates the page text with a sample saying. Use the running app to check actual wrapping. Keep this sheet and [the handbook](../../POLARIS-HANDBOOK.md#flight-sequence) in sync with any timing changes.
