# Pass 3 (Claude lead -> Codex worker). Kendal asked for "100x"; pass 2 is maybe 3x.

Claude built pass 2: ENV built 544 objects, 0 struct issues. Do NOT try to run Blender (your sandbox can't; Claude builds).
OPEN the pass-2 stills: renders-local\codex\pass2\fNNNN.jpg (1 112 199 296 407 577 672 779 894 1057 1170 1310 1444 1563 1658 1759) and pass2\sheet-1.jpg, sheet-2.jpg.

Good in pass 2 (keep): terrazzo, MH floor medallion, brick-texture coral walls, mural/shuttle map, cork boards, mail cubbies.

Still wrong, fix these:
1. FLOORS ARE WASHED OUT. Lobby = pale lilac/white checker (f0001, f0112, f0894, f1057, f1170, f1310); exit = pale blue/white (f1563, f1658); f1759 pale pink.
   They fill 30-50% of these frames. Make them SATURATED with strong value contrast: e.g. lobby deep plum + warm cream or honey-oak planks with dark walnut borders;
   exit deep navy + mustard or cobalt + white with a thick red runner; corridor warm wood. Lower floor roughness a little so it picks up reflections of the practicals.
   Add big colourful rugs/runners and floor stencils/arrows in the empty floor zones (keep the action paths clear: just decals, noclip, z<=0.01).
2. Walls behind wide shots still have flat stretches (f0672 lilac wall, f1563 right side, f1310 left). Fill with posters, pennants, string lights (emissive bulbs), notice boards, wall shelves.
3. Ceilings are fine; add pennant strings / paper lanterns above z=2.4, never over the ceiling holes the Hulk and Wayne go through.
4. Window views: the town should read clearly (vivid sky, roofs, trees).
5. Keep faces readable: no big saturated plane right behind a face in skin/shirt colours; caption band (56-68% of frame height) not noisy.

Rules unchanged (renders-local\codex\ep36-environment-brief.md): edit only production\blender\kc\env_ep36.py and kc\env_ep36_plus.py; decor noclip; guard path; no ep36.py edits; no other files; no network.
Append a "Pass 3" section to renders-local\codex\ep36-environment-report.md.
