Build **EP13 — The Sub-Level Laundry Portal** in Blender (`bpy`) using the exact script, lore continuity, camera markers, and R6 animation specs below.

## CODEX BLENDER (`bpy`) ANIMATION, CAMERA & RIGGING RULES (STRICT)
1. **Zero Dead Air & No Empty Walks:** Hard-cut (`bpy.context.scene.timeline_markers` / camera switcher) on the exact end frame of every audio strip (`strip.frame_final_end`). Never keyframe empty walk cycles—snap-keyframe (`CONSTANT` interpolation) character root locations to their new blocking marks across cuts unless dialogue or a physical gag occurs *during* the walk.
2. **Dynamic Camera Cuts Every 1.5–2.5 Seconds (36–60 frames at 24fps):** Never use two static medium shots back-to-back. Cycle through:
   - `LOW_ANGLE_WIDE` (`28mm–32mm`, tilted `+18°` to `+25°` upward for towering portals, anomalies, or Dean Vance intimidation)
   - `OTS_DIALOGUE` (`50mm` over-the-shoulder angle for back-and-forth arguments)
   - `ECU_FACE_REACTION` (`75mm–85mm` tight close-up on head/shoulders for deadpan stares, shock, or Mir freezing around girls)
   - `DYNAMIC_TRACKING` (`35mm–40mm` camera panning/lerping alongside sprinting characters or flying props)
   - Trigger a damped `Noise` F-Curve camera shake (`4–6 frames`) on every slam, portal burst, or impact.
3. **Snappy R6 Keyframing + 2D Face Swaps:**
   - Keyframe R6 armature bones (`Torso`, `Head`, `RightArm`, `LeftArm`, `RightLeg`, `LeftLeg`) in `3–5 frames` (`0.12s–0.20s`) using `BACK` easing (`Overshoot`), never slow floaty tweens.
   - Swap 2D face textures (`CONSTANT` keyframes) on every emotional beat (`Deadpan`, `Smug`, `Shocked`, `PanicSweat`, `Angry`, `Annoyed`, `HappyArc`).
4. **Action Juice & VFX:** Toggle white speed-line meshes during sprints/throws, burst particle emitters on impacts, and `0.4x` slow-mo keyframe spacing on climax hits.
5. **Prop & Character Continuity:** Max 5 characters on screen. Use `Child Of` bone constraints (`influence = 1.0` with `CONSTANT` keyframes) for held props until explicitly thrown or set down. Keep character outfits 100% locked across all cuts.

---

## CAST RIGS & SHADERS (MAINTAIN IDENTICAL MATERIALS ACROSS ALL SHOTS)
- **KC:** Dark brown skin (`#4a2e1b`), short black low-cut waves, solid black crew-neck tee (`#1a1a1a`), khaki cargo shorts (`#c2b280`), cream sneakers (`#f5f0e1`), gold link chain (`#ffd700`). Holds overflowing plastic laundry basket in L02–L03; uses heavy wrench in L16.
- **Mir:** Latte/mocha brown skin (`#8d5b4c`), black dreadlocks, gold-and-cream varsity jacket (`#d4af37` / `#f5f0e1`) over teal tee (`#008080`), dark blue jeans (`#2b4c7e`), cream sneakers. (Confident jokester with the guys; freezes stiffly in panic whenever a girl talks to him.)
- **Michael:** Dark brown skin (`#4a2e1b`), big round black afro, rectangular black glasses, green sweater (`#2e6f40`), gray pants (`#6e737b`). Holds blue *RA Code* book in L05.
- **Wayne:** Latte/mocha brown skin (`#8d5b4c`), heavyset blocky torso, shoulder-length black dreadlocks, orange tee (`#e66c2c`), blue lanyard ID badge, black joggers (`#222428`), red sneakers (`#c92a2a`). Holds empty mug in L10–L14.
- **Dean Vance:** Tall, sharp gray suit (`#5c626b`), white shirt, dark tie, slicked-back black hair with silver streak, thin wire glasses, permanent scowl.
- **Maya (Sophomore Resident):** Warm brown skin (`#7a4938`), sleek high black puff ponytail, oversized maroon hoodie (`#6b1d2f`), gray sweatpants, white sneakers. Holds empty detergent bottle in L07–L08.

---

## BLENDER COLLECTIONS / SETS & PROPS
### SET 1: `Collection_Laundry_Room` (Miller Hall Basement Laundry Room)
- Tiled floor, painted cinderblock walls, row of commercial silver washing machines and dryers, folding table, overhead fluorescent lights.
- **Lore Detail:** Heavy steel utility door on the back wall stamped `"SUB-LEVEL LAB 4 — AUTHORIZED PERSONNEL ONLY (1974)"` with a glowing copper pipe running directly behind Washer #4.
- **VFX Mesh:** Washer #4's round glass door turns into a swirling neon-cyan vortex portal (`SubLevelPortal`) spitting out floating 1974 lab coats, vintage clipboards, and static sparks.

### SET 2: `Collection_Basement_Corridor` (Miller Hall Basement Hallway)
- Narrow cinderblock corridor leading from the laundry room to the stairwell, fire alarm box, and laundry lint chute.

---

## SHOT-BY-SHOT PRODUCTION SCRIPT (EP13 — The Sub-Level Laundry Portal)
| ID | Collection | Speaker | Line (Audio Strip Match) | Camera Preset & Lens | Blender Keyframe Action, Face Texture & VFX |
|---|---|---|---|---|---|
| L01 | Set 1 | KC (VO) | We opened a portal to a nineteen seventy-four basement lab. Because Mir refused to wait forty minutes for dry cycle. | `LOW_ANGLE_WIDE` (`28mm`, tilted `+22°`) | **COLD OPEN (0.0s):** Camera whip-pans from shaking Washer #4 as its glass door explodes into a neon-cyan vortex sucking in laundry baskets; Mir (`Shocked` face) clings to a folding table with white speed-lines. |
| L02 | Set 1 | KC (VO) | Sunday night. All the dryers are full. And I got an eight A M presentation tomorrow. | `MEDIUM_TWO_SHOT` (`45mm`) | Rewind transition (`SubLevelPortal` hidden). KC (`Deadpan` face) holds a full laundry basket next to Washer #4; Mir (`Smug` face) crouches by the machine holding a glowing copper jumper cable. |
| L03 | Set 1 | KC | Bro, just put the quarters in and wait like a normal person. | `OTS_DIALOGUE` (`50mm`) | OTS behind Mir: KC drops his laundry basket onto the folding table (`4-frame` snappy drop + `Child Of` influence `1 -> 0`). Hard cut on last syllable—zero walking. |
| L04 | Set 1 | Mir | Forty minutes is ancient history, KC. I bridged Washer Four into the building's main power pipe. Instant dry! | `LOW_ANGLE_WIDE` (`32mm`) | Low angle looking up at Mir (`Smug` face): Mir clamps the copper cable onto the 1974 wall pipe behind Washer #4; blue lightning arcs across the washers. |
| L05 | Set 1 | Michael | Mir, tapping into unlabeled nineteen-seventy-four basement conduits is literally an eviction offense. | `ECU_FACE_REACTION` (`80mm`) | Snap-cut tight close-up on Michael (`PanicSweat` face) holding his blue *RA Code* book, pushing his glasses up with a `4-frame` `BACK`-eased arm pose. |
| L06 | Set 1 | Mir | Relax, Urkel! Watch this spin cycle hit warp speed. | `LOW_ANGLE_WIDE` (`28mm`) | Camera tilts toward Washer #4 as Mir (`Smug` face) slams the start button; the washer drum spins like a jet turbine and tears open the glowing cyan `SubLevelPortal`. |
| — | Set 1 | — | *(SFX Portal Blast)* | `LOW_ANGLE_WIDE` (`28mm`) | **IMPACT (12 frames):** Portal blasts open—`6-frame` camera `Noise` shake, vintage 1974 lab coats and glowing blue orbs shoot out into the laundry room. |
| L07 | Set 1 | Maya | Um, Mir? Why is a nineteen-seventies lab coat floating out of my wash cycle? | `ECU_FACE_REACTION` (`75mm`) | Hard cut to Maya (`Annoyed` face) holding an empty detergent bottle right next to Mir. Mir freezes completely rigid (`Shocked` wide eyes + `PanicSweat` texture) because a girl is talking to him. |
| L08 | Set 1 | Mir | G-greetings fellow laundry user! The spin velocity is... very circular today! | `ECU_FACE_REACTION` (`85mm`) | Tight close-up on Mir glitching out (`PanicSweat` face), giving an awkward stiff double thumbs-up (`3 frames`, `CONSTANT` hold); Maya blinks in confusion and steps back. |
| L09 | Set 1 | KC | Bro, a girl asks you one question and your brain blue-screens! Shut the washer off! | `OTS_DIALOGUE` (`50mm`) | Low-angle OTS past Mir: KC (`Deadpan` shaking head, then snapping to `Angry` face) points at the swirling cyan portal pulling chairs across the tile floor. |
| L10 | Set 1 | Mir | I can't! The portal fused the timer dial to Sub-Level Lab Four! | `DYNAMIC_TRACKING` (`40mm`) | Camera tracks sideways with Mir (`Shocked` face) pulling desperately on the sparking jumper cable as static sparks burst out. |
| L11 | Set 2 | KC (VO) | Then Wayne walks past the laundry room. Eating dry cereal out a cup. | `MEDIUM_TWO_SHOT` (`45mm`) | Hard cut to Basement Corridor doorway: Wayne (`HappyArc` eyes) leans casually against the doorframe holding a red plastic cup, unbothered by the glowing cyan light. |
| L12 | Set 2 | Wayne | Gang, that's the Sub-Level Four Spin Rift. Back in seventy-four, the physics lab used industrial washers to test zero-gravity, gang. | `OTS_DIALOGUE` (`50mm`) | OTS behind KC: Wayne gestures grandly toward the glowing laundry room like a tour guide. |
| L13 | Set 1 | KC | Wayne, save the documentary! How do we close it before the basement floods?! | `ECU_FACE_REACTION` (`80mm`) | Snap-cut close-up on KC (`Angry` face) bracing against the folding table as the portal wind blows his gold chain sideways. |
| L14 | Set 1 | Wayne | You gotta ground the copper intake valve, gang! Last crew hit it with a pipe wrench, gang. | `ECU_FACE_REACTION` (`80mm`) | Snap-cut close-up on Wayne (`HappyArc` eyes) nodding sagely while shaking his cereal cup. |
| L15 | Set 2 | Dean Vance | Why does my basement sound like a jet engine?! You boys are fired! | `LOW_ANGLE_WIDE` (`30mm`) | Dramatic low angle in corridor: Dean Vance (`Angry` scowl) marches down the hall and thrusts a rigid blocky arm straight toward KC (`4-frame` camera `Noise` shake). |
| L16 | Set 1 | KC | Nah. Business Law. Liquidate the asset! | `DYNAMIC_TRACKING` (`35mm`) | KC (`Deadpan` face) grabs a heavy silver pipe wrench off the utility wall (`Child Of` influence `0 -> 1`), leaps forward, and hurls it straight at the copper intake valve behind Washer #4. |
| — | Set 1 | — | *(SFX Climax Hit)* | `DYNAMIC_TRACKING` (`35mm`) | **CLIMAX HIT (18 frames):** Camera tracks the spinning wrench into the glowing copper valve (`0.4x` slow-mo keyframe stretch)—blue sparks erupt, the valve snaps shut, and `SubLevelPortal` implodes into nothing. |
| L17 | Set 1 | KC (VO) | Turns out percussive maintenance works better than an engineering degree. | `LOW_ANGLE_WIDE` (`32mm`) | Hard cut to quiet, normal laundry room: KC (`Deadpan` face) opens Washer #4 and pulls out a warm, neatly folded stack of clothes while Mir (`Shocked` face) stares in disbelief. |
| L18 | Set 2 | Dean Vance | Well... the machines are running quietly. Keep it that way. | `OTS_DIALOGUE` (`50mm`) | OTS behind KC and Mir: Dean Vance checks the hallway clipboard, narrows his eyes, and pivots back toward the stairwell. |
| L19 | Set 1 | Mir | Yo, my clothes actually came out dry! Should I patent that? | `ECU_FACE_REACTION` (`80mm`) | Tight two-shot close-up: Mir (`Smug` grin) holds up a warm shirt; KC (`Deadpan` stare) drops Maya's heavy detergent bottle and his laundry basket straight into Mir's arms. Hard cut to black. |

---

## Voice sheet (TTS AUDIO STRIP MATCHING)
L01 KC (VO): We opened a portal to a nineteen seventy-four basement lab. Because Mir refused to wait forty minutes for dry cycle.
L02 KC (VO): Sunday night. All the dryers are full. And I got an eight A M presentation tomorrow.
L03 KC: Bro, just put the quarters in and wait like a normal person.
L04 Mir: Forty minutes is ancient history, KC. I bridged Washer Four into the building's main power pipe. Instant dry!
L05 Michael: Mir, tapping into unlabeled nineteen-seventy-four basement conduits is literally an eviction offense.
L06 Mir: Relax, Urkel! Watch this spin cycle hit warp speed.
L07 Maya: Um, Mir? Why is a nineteen-seventies lab coat floating out of my wash cycle?
L08 Mir: G-greetings fellow laundry user! The spin velocity is... very circular today!
L09 KC: Bro, a girl asks you one question and your brain blue-screens! Shut the washer off!
L10 Mir: I can't! The portal fused the timer dial to Sub-Level Lab Four!
L11 KC (VO): Then Wayne walks past the laundry room. Eating dry cereal out a cup.
L12 Wayne: Gang, that's the Sub-Level Four Spin Rift. Back in seventy-four, the physics lab used industrial washers to test zero-gravity, gang.
L13 KC: Wayne, save the documentary! How do we close it before the basement floods?!
L14 Wayne: You gotta ground the copper intake valve, gang! Last crew hit it with a pipe wrench, gang.
L15 Dean Vance: Why does my basement sound like a jet engine?! You boys are fired!
L16 KC: Nah. Business Law. Liquidate the asset!
L17 KC (VO): Turns out percussive maintenance works better than an engineering degree.
L18 Dean Vance: Well... the machines are running quietly. Keep it that way.
L19 Mir: Yo, my clothes actually came out dry! Should I patent that?

## SOUND EFFECTS & MUSIC CUES
- **Music:** Fast industrial bass beat (L01) -> abrupt cut to rhythmic washing-machine hum (L02) -> high-tension sci-fi synth after portal blast (after L06) -> awkward record scratch on Mir's robotic line (L08) -> dead silence on KC's wrench throw (L16) -> upbeat chill hip-hop beat (L17–L19).
- **SFX:** Rewind vinyl zip (after L01), plastic basket thud (L03), electrical arc + turbine spin-up (L04, L06), deep portal bass blast (after L06), heavy metal wrench clang + valve hiss + portal vacuum pop (after L16), laundry pile thud (L19).