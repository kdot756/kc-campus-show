# Codex task: EP02 prop + creature library (Blender 5.3 Python)

You are helping build a Roblox-style animated YouTube Short in Blender. Another agent (Claude) is writing the characters,
sets and animation in this same folder right now. **Only create/edit these two files:**

- `kc/props_ep02.py`  (the library)
- `props_ep02_sheet.py`  (a test script that renders a contact sheet)

Read first (don't edit): `kc/util.py` (helpers `box, cyl, sphere, empty, mat, emit_mat, plane, coll, fabric`) and
`kc/props.py` (existing EP01 props; reuse `img_mat`, `wood`, `portal_material` patterns and the style).
Look at `renders/lineup.png` to see the look of the cast.

## Rules
- Roblox look: clean low-poly blocky shapes with small bevels, smooth plastic / painted materials, saturated but pleasant
  colors, clean (not dirty) unless the prop is meant to be charred.
- Meters, Z up, every prop's FRONT faces -Y, root EMPTY at the prop's floor center (hand props: root at the grip).
- Real-life scale next to a ~1.6 m blocky character (torso 0.6 wide). Table height 0.76 m, couch seat 0.45 m.
- Each function: `def thing(col, name, loc=(0,0,0), rot_z=0, **opts) -> root_empty` (creatures return a dict, see below).
  All object names must start with `name` so several copies can exist.
- **No readable text, letters, numbers or logos anywhere.** Use stripes, colors and icons instead.
- Must run headless: `blender -b --factory-startup -P script.py`. Use the data API / bmesh, no UI context.
- Parts that need to move must be separate child objects with the pivot at the hinge, named as listed.

## Props
**Lounge (Set 1):**
- `couch(col, name, loc, rot_z, color, seats=3, worn=True)` — chunky, mismatched-looking (base + cushions + arms); `worn` adds a patch / tilted cushion.
- `armchair(...)`, `coffee_table(...)`, `beanbag(...)`, `floor_lamp(...)` (warm emissive shade).
- `ping_pong_table(col, name, loc, rot_z)` — 2.74 x 1.525 m top at 0.76 m, green top + white lines, net + posts, legs;
  scatter 10-14 "study notes" (thin blank paper rectangles in white/yellow/pastel, slightly rotated) + 2 paddles + 2 pencils on top.
  Return the root; also store the top surface height in `root["top_z"]`.
- `kitchenette(col, name, loc, rot_z, length=2.4)` — lower cabinets with doors + handles, countertop, sink + faucet,
  upper cabinets, backsplash tiles, a mini fridge at one end.
- `broken_microwave(col, name, loc, rot_z)` — countertop microwave, charred/scorched (dark soot gradient + a crack),
  dead black screen, door as child `<name>_DoorHinge` (pivot at its left edge) so it can swing.

**Mr. M's office (Set 2):**
- `metal_desk(...)` (steel desk, drawers, a closed laptop, pen cup, a framed photo with an abstract image, a plant),
  `office_chair(...)`, `filing_cabinet(col, name, loc, rot_z, drawers=4)` with each drawer a separate child
  `<name>_Drawer{i}` (front + handle) that can slide out on +-Y.
- `storage_closet(col, name, loc, rot_z)` — a walk-in closet built into a wall: door frame + heavy door slab as child
  `<name>_DoorHinge` (pivot at the left edge), yellow/black hazard stripes on the door instead of a sign, a padlock hasp.
  Inside (visible when open): metal shelves with "confiscated" junk — blank boxes, a lava lamp (emissive), a hot plate,
  a coiled extension cord, a pair of nunchucks-style foam toys, a toaster. Return root; inside floor center in `root["inside"]`.
- `coffee_mug(col, name, parent=None, loc=(0,0,0))` (hand prop, empty mug).

**Hero props:**
- `chained_microwave(col, name, loc, rot_z)` — bulky industrial steel microwave (~0.6 w x 0.45 d x 0.38 h), keypad,
  a screen with an emissive material named exactly `MicroScreen` that has a Value node named `Glitch` (0 = calm green
  readout bars, 1 = glitchy noisy strobing green — drive a noise/wave mix from it), door child `<name>_DoorHinge`,
  start button child `<name>_Start` (can be pressed in on +Y), and THICK chains wrapping it: two loops of big
  interlocking torus links (alternating flat/edge-on like a real chain, links ~6 cm) crossing over the top + one big padlock.
  Put the chain links under a child empty `<name>_Chains` so they can be hidden/blown off together.
- `microwave_shards(col, name, center, count=40, seed=1) -> list[obj]` — small irregular shards (steel grey, black glass,
  green-glow bits), all placed at `center` (hidden by the caller until the smash). Return the objects.
- `lacrosse_stick(col, name, parent=None, loc=(0,0,0))` — 1.0 m shaft, head with a mesh pocket (thin crossed strands).
- `law_textbook(col, name, parent=None, loc=(0,0,0))` — comically huge textbook (0.36 x 0.28 x 0.16 m), maroon hard
  cover with gold stripe bands (no words), cream page edges.
- `tool_bag(col, name, loc, rot_z)` — open canvas bag with a screwdriver, wrench and wires poking out.

**Creatures + FX:**
- `dough_goblin(col, name, loc=(0,0,0), scale=1.0, seed=1) -> dict` — a mutated pizza roll monster: lumpy toasted
  golden-brown body (~0.2 m long at scale 1, rounded rectangle "roll" with a crimped edge and darker toasted blotches,
  a little red sauce oozing from one side), two glowing red eyes (emissive), a mouth with tiny white triangle teeth,
  4 stubby legs. Return `{"root": empty, "body": obj, "legs": [4 leg pivots with the pivot at the hip, rotate on X to step],
  "jaw": child that can open (rotate X)}`. `seed` varies the lumps/proportions so a swarm doesn't look copy-pasted.
  `scale` 3-4 should still look good (used for a big "mutated" one on the cover).
- `green_pulse(col, name, loc)` — a flat ring (torus-like, ~0.5 m radius) with a transparent green emission material
  named `GreenPulse` whose strength fades toward the edges; the caller scales it up to ~8 m and fades it out.
- `crumbs(col, name, center, count=30, seed=1) -> list[obj]` — little smoking breadcrumb bits.

## Test sheet
`props_ep02_sheet.py`: adds the parent folder of `kc` to `sys.path` from `__file__`, clears the scene, builds every prop
(and 6 goblins with different seeds + one at scale 3.5) on a light grey floor in a grid, sun + area light, EEVEE,
`Standard` view transform, renders `renders/props_ep02_sheet.png` (1920x1080) plus a close-up of the chained microwave
and the goblins `renders/props_ep02_hero.png`, and saves `props_ep02_sheet.blend`. Wrap everything in try/except and write
the traceback (or "ok") to `renders/props_ep02.log`.

Run it with (Blender is a Microsoft Store install, `blender.exe` can't be started directly):
`powershell -File "<this folder>\run-blender.ps1" -Script "<this folder>\props_ep02_sheet.py" -TimeoutMin 15`
If you can't launch it from your sandbox, still finish the code carefully and say so. If you can, iterate until it renders
with no errors, look at both PNGs and fix anything broken (floating parts, wrong scale, parts clipping into each other,
z-fighting, missing chains, goblins that don't read as pizza rolls).

When done, reply with: the function list with dimensions, anything you couldn't verify, and the render paths.
