# Codex task: EP03 "The Fire Drill" prop + boss library (Blender 5.3 Python)

Same project and rules as `CODEX_EP02_PROPS.md` (read it first for the style/scale/API rules, and reuse your helpers from
`kc/props_ep02.py` by importing them — do not copy-paste large chunks, and do NOT edit props_ep02.py).
**Only create/edit:** `kc/props_ep03.py` and `props_ep03_sheet.py`.

Key rules again: Roblox look, meters, Z up, FRONT faces -Y, root EMPTY at floor center (hand props: root at the grip),
`def thing(col, name, loc=(0,0,0), rot_z=0, **opts)`, all object names start with `name`, NO readable text/numbers/logos,
moving parts are separate children with pivots at hinges, headless-safe, real scale next to a ~1.6 m blocky character
whose body is ~1.2 m wide with arms (so walk-through openings must be >= 1.6 m wide).
Every solid prop mesh gets `obj["solid"] = True` (used by a clipping audit); glows/particles/foam get `obj["noclip"] = True`.

## Lobby / front desk (Set 1)
- `front_desk(col, name, loc, rot_z)` — L-shaped wooden check-in desk (counter top 1.05 m, desk surface 0.76 m behind it),
  a chunky beige vintage CRT terminal + keyboard on it, a bell, a key-card box, a mug of pens. Store the counter top height in `root["top_z"]`.
- `fire_panel(col, name, loc, rot_z)` — wall-mounted red fire-alarm control box (~0.6 w x 0.15 d x 0.8 h) with a hinged door
  child `<name>_DoorHinge`, rows of small LEDs (emissive; one material per colour named `<name>_LEDGreen` / `<name>_LEDRed`
  with a Value node `Blink` 0..1 that switches them on/off), a few switches, a cable port on the side; a separate child
  empty `<name>_Port` at the port for a cable to plug into. Sparks are not needed here.
- `laptop(col, name, parent=None, loc=(0,0,0))` — open laptop (lid child `<name>_Lid` hinged at the back edge), screen
  material named `<name>_Screen` with an image-free emissive "code" look (green lines on black via a wave/noise texture)
  and a Value node `Melt` 0..1 that turns it into a green pixel-puddle glitch.
- `cable(col, name, a, b, sag=0.15)` — a thick black cable curve (bevelled curve converted to mesh is fine) from point a to b.
- `melted_laptop(col, name, loc)` — the laptop slumped into a puddle of green pixel cubes (for the swap after it melts).
- `code_book(col, name, parent=None, loc=(0,0,0))` — thick open binder of codes (blank pages, coloured tabs, no text).
- `brick_wall_material()` — returns a material named `BrickWall` (procedural red-brown brick with light mortar) for the lobby walls.
- `lobby_chair(...)`, `potted_plant(...)`, `mailboxes(col, name, loc, rot_z)` (wall of small metal cubbies, blank).

## Stairwell (Set 2) — needs ~4 m of vertical clearance
- `stair_flight(col, name, loc, rot_z, steps=10, rise=0.18, run=0.3, width=1.8)` — raw concrete steps going up toward +Y
  with a landing at the top, a metal handrail on one side (posts + rail). Return root; store the landing height in `root["top_z"]`.
- `fire_door(col, name, loc, rot_z, width=1.6)` — heavy steel fire door (grey-red paint) in a steel frame with a horizontal
  push bar and a small wired-glass window (wired glass = light blue with a dark grid, NOT emissive). Slab is a child
  `<name>_DoorHinge` (pivot at the left edge) so it can swing. `width` is the clear opening.
- `concrete_material()` -> material `RawConcrete` (light grey, subtle noise, a few darker patches).
- `strobe_light(col, name, loc, rot_z)` — wall-mounted fire strobe (red housing + white lens) whose lens material is named
  `StrobeLens` with a Value node `Flash` 0..1 (0 = off, 1 = blinding white-red) so the caller can keyframe the strobe.
- `wall_extinguisher(col, name, loc, rot_z)` — red extinguisher in a wall bracket; the EXTINGUISHER is a separate child
  `<name>_Can` (root at its grip) so it can be taken off the bracket; the bracket stays on the wall.
- `hand_extinguisher(col, name, parent=None, loc=(0,0,0))` — the same can as a standalone hand prop (root at the grip)
  for when a character carries/throws it.

## Hallway (Set 3)
- `poster_with_tape(col, name, loc, rot_z)` — a blank-art poster held on by visible strips of scotch tape at the corners.

## Boss + FX
- `fire_elemental(col, name, loc=(0,0,0), scale=1.0) -> dict` — a towering ~3.0 m (at scale 1) blocky Roblox raid boss
  built from glowing neon-orange, yellow and deep-red bricks (emissive, a few strength levels so it reads as hot, not as a
  flat orange blob), with a chunky torso, a head with two white-hot eyes and a jagged mouth, big boxy arms, a lower body
  that tapers into a pillar of flame bricks (no legs — it rises out of the floor). Separate pivots so it can be animated:
  `{"root", "torso", "head", "jaw", "armR", "armL" (shoulder pivots), "flames": [list of small loose flame-brick objects
  around it that the caller can bob/flicker]}`. Also add 2-3 orange point lights parented to it (energy as `root["light_energy"]`).
- `fire_particles(col, name, center, count=40, radius=1.2, seed=1) -> list[obj]` — small emissive orange/yellow/red cubes
  (flickering embers) for the caller to animate rising.
- `molten_block(col, name)` — a single glowing projectile brick (~0.3 m).
- `foam_burst(col, name, center, count=60, seed=1) -> list[obj]` — thick white extinguisher foam blobs (soft white,
  slightly bumpy spheres/rounded boxes, non-emissive, noclip) for the caller to scale up as an explosion.
- `smoke_puffs(col, name, center, count=12, seed=1) -> list[obj]` — soft grey translucent smoke spheres.

## Test sheet
`props_ep03_sheet.py` (same pattern as props_ep02_sheet.py): everything in a grid, plus a hero close-up of the Fire Elemental
next to a 1.6 m reference block and the stairs, `renders/props_ep03_sheet.png` + `renders/props_ep03_hero.png`,
log to `renders/props_ep03.log`. Your sandbox can't launch Blender — write the code carefully, re-read it for bugs
(names, parenting, materials reused across copies), and say what you couldn't verify. Reply with the function list + dims.
