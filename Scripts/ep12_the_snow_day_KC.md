Build **EP12 — The Snow Day** in Roblox Studio using the exact script, lore continuity, camera specs, and animation rules below.

## CODEX ANIMATION, CAMERA & PACING RULES (STRICT)
1. **Zero Dead Air / No Empty Walks:** Cut immediately on the last syllable of every line. Never animate a character walking across a room or hallway unless dialogue or a physical gag happens during the walk.
2. **Dynamic Camera Cuts Every 1.5–2.5 Seconds:** Never use two static medium shots in a row. Alternate between:
   - `LOW_ANGLE_WIDE` (tilted upward for scale, domes, or Dean Vance intimidation)
   - `OTS_DIALOGUE` (over-the-shoulder angle during back-and-forth banter)
   - `ECU_FACE_REACTION` (tight close-up on head/shoulders for deadpan stares, shock, or sweat drops)
   - `DYNAMIC_TRACKING` (camera moving alongside a running/panicking character or thrown object)
3. **Snappy R6 Keyframing + 2D Face Swaps:**
   - All R6 limb and torso transitions must snap quickly (`0.12s–0.18s`) with slight rotational overshoot, never slow floaty tweens.
   - Swap 2D face decals on the head front face on every beat (`Deadpan`, `Smug`, `Shocked`, `PanicSweat`, `Angry`, `Annoyed`, `HappyArc`).
4. **Action Juice & Impact Frames:**
   - Add a `0.2s` camera `CFrame` jitter/shake, white speed-line `Beam` trails, and burst snow/pixel-debris particles on every slam, sprint, launch, or impact.
5. **Prop & Character Continuity:**
   - Max 5 characters visible in any frame. Every character keeps their exact established avatar appearance across all shots.
   - Any prop picked up stays visibly welded in hand until put down or thrown.

---

## CAST APPEARANCES (MAINTAIN IDENTICAL RIGS)
- **KC:** Dark brown skin, short black low-cut waves, solid black crew-neck tee, khaki cargo shorts, cream sneakers, simple gold link chain. Carries thick maroon *Business Law* textbook in L16–L17.
- **Mir:** Latte/mocha brown skin, black dreadlocks, gold-and-cream varsity jacket over teal tee, dark blue jeans, cream sneakers. (Jokester with the guys, terrified of talking to girls.)
- **Michael:** Dark brown skin, big round black afro, rectangular black glasses, green sweater, gray pants. Holds blue *RA Code* book in L05.
- **Wayne:** Latte/mocha brown skin, heavyset blocky torso, shoulder-length black dreadlocks, orange tee, blue lanyard ID badge, black joggers, red sneakers. Holds hot mug in L10–L13.
- **Dean Vance:** Tall, sharp gray suit, white shirt, dark tie, slicked-back black hair with silver streak, thin wire glasses, permanent scowl.
- **Chloe (Freshman):** Warm brown skin, braided half-up ponytail, pastel pink puffer jacket, white earmuffs, blue jeans, snow boots. Holds frozen iced latte cup in L07–L08.

---

## SETS & PROPS
### SET 1: Miller Hall Front Steps & Exterior Plaza (6:00 AM Winter Morning)
- Red-brick dorm facade with white trim, wide concrete entrance steps, metal handrails, snow-covered lawn, and lampposts.
- **Lore Detail:** A brass plaque by the front doors reading *"MILLER HALL — BUILT 1974 OVER SUB-LEVEL LAB 4"*.
- **Effect:** Giant translucent pale-blue glass sphere (`SnowGlobeDome`) enclosing the entire Miller Hall building with swirling white snow particle emitters inside.
- **Props:** Two plastic snow shovels, a modified yellow meteorology-club drone with glowing blue coils + handheld remote, and KC's thick maroon *Business Law* textbook.

### SET 2: Miller Hall Main Lobby
- Wooden front check-in desk, snowy welcome mat, fogged-up glass double entrance doors looking out into a solid wall of snow inside the dome, stairwell door, and wall thermostat with an icicle prop hanging from the ceiling trim.

---

## SHOT-BY-SHOT PRODUCTION SCRIPT (EP12 — The Snow Day)
| ID | Set | Speaker | Line (Audio File Match) | Camera Shot | Exact Roblox Studio Action, Face Decal & VFX |
|---|---|---|---|---|---|
| L01 | 1 | KC (VO) | We trapped our entire dorm inside a giant snow globe. Because Mir refused to shovel. | `LOW_ANGLE_WIDE` | **COLD OPEN (0.0s):** Camera whip-pans up from buried snowy steps to reveal the massive glowing translucent `SnowGlobeDome` encasing Miller Hall. Swirling blizzard particles inside; Mir (`Shocked` face) sprints away from the sparking yellow drone with white `Beam` speed-lines behind him. |
| L02 | 1 | KC (VO) | Six A M. Two feet of snow. And Dean Vance wants the front steps cleared before eight. | `MEDIUM_TWO_SHOT` | Rewind vinyl whoosh transition. Outside on buried steps before the dome: KC (`Deadpan` face) leans on a plastic snow shovel; Mir (`Annoyed` face) stands beside him holding the glowing yellow weather drone and remote. |
| L03 | 1 | KC | Bro, just grab a shovel. We'll be done in twenty minutes. | `OTS_DIALOGUE` | Over-the-shoulder behind Mir: KC tosses the second snow shovel at Mir's feet (`0.15s` snappy throw + snow puff particle burst on landing). Hard cut on last syllable—zero walking. |
| L04 | 1 | Mir | Shoveling is manual labor, KC. I borrowed the meteorology club's heat drone. Watch this. | `LOW_ANGLE_WIDE` | Low angle looking up at Mir (`Smug` face): Mir presses the remote button; the yellow drone shoots straight upward with white speed-lines and crackling blue lightning arcs. |
| L05 | 1 | Michael | Mir, operating an unlicensed thermal drone over Miller Hall's old grid is a huge violation. | `ECU_FACE_REACTION` | Snap-cut tight close-up on Michael (`PanicSweat` face) standing by the doorway holding his blue *RA Code* book, pushing his glasses up with a snappy R6 arm pose. |
| L06 | 1 | Mir | Relax, Urkel! It melts the snow in ten seconds flat. | `LOW_ANGLE_WIDE` | Camera tilts rapidly upward as Mir (`Smug` face) points at the sky; the hovering drone flashes bright red, hits the magnetic field above Miller Hall, and slams the giant translucent `SnowGlobeDome` down over the building. |
| — | 1 | — | *(SFX Impact Beat)* | `LOW_ANGLE_WIDE` | **IMPACT (0.5s):** Glass dome hits the ground—`0.25s` camera `CFrame` shake, snow erupts upward, instant indoor blizzard swirls inside the dome. |
| L07 | 2 | Chloe | Um, Mir? Why is there a blizzard inside the lobby? My iced latte is literally a brick. | `ECU_FACE_REACTION` | Hard cut inside Miller Hall Lobby: Chloe (`Annoyed` face) steps up to Mir holding a solid frozen iced latte cup. Mir freezes stiffly (`Shocked` wide eyes + `PanicSweat` drops) because a girl is talking to him. |
| L08 | 2 | Mir | H-hello female resident! The barometric moisture is forty-two percent today! | `ECU_FACE_REACTION` | Tight close-up on Mir glitching out (`PanicSweat` face), giving a stiff, awkward robotic salute; Chloe blinks in confusion and steps back out of frame. |
| L09 | 2 | KC | Bro, a girl talks to you for two seconds and you forget how to breathe. Why are we in a giant ornament?! | `OTS_DIALOGUE` | Low-angle OTS past Mir: KC (`Deadpan` shaking his head at Mir's fumble, then snapping to `Angry` face) slams both hands onto the check-in desk (`0.15s` camera shake). |
| L10 | 2 | Mir | Okay, small bug! The drone synced with the basement's seventy-four weather coil and flash-froze the air! | `DYNAMIC_TRACKING` | Camera tracks sideways with Mir (`Shocked` face) frantically mashing buttons on his smoking remote as he backs up against the fogged glass doors. |
| L11 | 2 | KC (VO) | Then Wayne walks out the stairwell. In flip-flops. | `MEDIUM_TWO_SHOT` | Hard cut to stairwell doorway: Wayne (`HappyArc` eyes) steps smoothly through the open door holding a steaming mug, completely unbothered by the indoor snow. |
| L12 | 2 | Wayne | Gang, that's the Blizzard Dome of Seventy-Four. The old sub-level lab used to trap clouds above the roof, gang. | `OTS_DIALOGUE` | OTS behind KC: Wayne gestures grandly toward the snow-packed glass doors like a museum tour guide. |
| L13 | 2 | KC | Wayne, cut the lore! How do we turn it off before the pipes burst?! | `ECU_FACE_REACTION` | Snap-cut close-up on KC (`Angry` face) pointing sharply upward as a blocky icicle snaps off the ceiling trim behind him. |
| L14 | 2 | Wayne | You gotta break the drone's receiver up top, gang! Last crew used a bowling ball, gang. | `ECU_FACE_REACTION` | Snap-cut close-up on Wayne (`HappyArc` eyes) nodding sagely while taking a sip from his mug. |
| L15 | 2 | Dean Vance | Why is there a winter wonderland in my lobby?! You boys are fired! | `LOW_ANGLE_WIDE` | Dramatic low angle: Dean Vance (`Angry` scowl) marches in from the corridor and thrusts a rigid blocky arm straight toward KC's nose (`0.15s` camera jitter). |
| L16 | 2 | KC | Nah. Business Law. Return policy. | `DYNAMIC_TRACKING` | KC (`Deadpan` face) hoists his thick maroon *Business Law* textbook overhead, winds back, and hurls it like a discus through the open lobby double doors straight up at the hovering drone. |
| — | 1 | — | *(SFX Climax Hit)* | `DYNAMIC_TRACKING` | **CLIMAX HIT (0.8s):** Camera follows the spinning textbook into the hovering drone (`0.4x` slow-mo for `0.6s`)—sparks erupt, `SnowGlobeDome` shatters into disappearing light-blue pixel shards, and all snow vanishes instantly. |
| L17 | 1 | KC (VO) | Turns out eight hundred pages of Business Law beats aerospace engineering every time. | `LOW_ANGLE_WIDE` | Hard cut to dry, sunny exterior steps: KC (`Deadpan` face) cleanly catches his falling maroon textbook one-handed while Mir (`Shocked` face) stares in disbelief. |
| L18 | 1 | Dean Vance | Well... the steps are clear. Don't let it happen again. | `OTS_DIALOGUE` | OTS behind KC and Mir: Dean Vance checks his wristwatch, nods curtly, and pivots back toward the lobby doors. |
| L19 | 1 | Mir | So... does that mean we get the rest of the snow day off? | `ECU_FACE_REACTION` | Tight two-shot close-up: Mir (`Smug` grin) looks at KC; KC (`Deadpan` stare) slaps the plastic snow shovel handle straight into Mir's chest. Hard cut to black on impact. |

---

## Voice sheet (TTS LINE MATCHING)
L01 KC (VO): We trapped our entire dorm inside a giant snow globe. Because Mir refused to shovel.
L02 KC (VO): Six A M. Two feet of snow. And Dean Vance wants the front steps cleared before eight.
L03 KC: Bro, just grab a shovel. We'll be done in twenty minutes.
L04 Mir: Shoveling is manual labor, KC. I borrowed the meteorology club's heat drone. Watch this.
L05 Michael: Mir, operating an unlicensed thermal drone over Miller Hall's old grid is a huge violation.
L06 Mir: Relax, Urkel! It melts the snow in ten seconds flat.
L07 Chloe: Um, Mir? Why is there a blizzard inside the lobby? My iced latte is literally a brick.
L08 Mir: H-hello female resident! The barometric moisture is forty-two percent today!
L09 KC: Bro, a girl talks to you for two seconds and you forget how to breathe. Why are we in a giant ornament?!
L10 Mir: Okay, small bug! The drone synced with the basement's seventy-four weather coil and flash-froze the air!
L11 KC (VO): Then Wayne walks out the stairwell. In flip-flops.
L12 Wayne: Gang, that's the Blizzard Dome of Seventy-Four. The old sub-level lab used to trap clouds above the roof, gang.
L13 KC: Wayne, cut the lore! How do we turn it off before the pipes burst?!
L14 Wayne: You gotta break the drone's receiver up top, gang! Last crew used a bowling ball, gang.
L15 Dean Vance: Why is there a winter wonderland in my lobby?! You boys are fired!
L16 KC: Nah. Business Law. Return policy.
L17 KC (VO): Turns out eight hundred pages of Business Law beats aerospace engineering every time.
L18 Dean Vance: Well... the steps are clear. Don't let it happen again.
L19 Mir: So... does that mean we get the rest of the snow day off?

## SOUND EFFECTS & MUSIC CUES
- **Music:** Fast sleigh-bell trap beat (L01) -> abrupt cut to cold wind hum (L02) -> high-tension action synth after dome slam (after L06) -> awkward record scratch on Mir's robotic line (L08) -> dead silence on KC's throw (L16) -> bouncy chill hip-hop beat (L17–L19).
- **SFX:** Rewind vinyl zip (after L01), shovel snow thud (L03), drone whir + electric zap (L04, L06), heavy glass-dome thud + bass drop (after L06), desk slam (L09), textbook whoosh + metal crunch + glass pixel shatter (after L16), shovel slap (L19).