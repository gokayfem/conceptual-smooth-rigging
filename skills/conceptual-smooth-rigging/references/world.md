# Build a world that responds to the performance

Use the supplied set and its permitted motion as constraints. If only a background image exists, distinguish painted scenery from the geometry needed for load, shadow and parallax. Block relevant surfaces, hazards and sightlines together. The audience needs to see what the character intends, where a movement could fail and what changes after it succeeds. Spend detail on those points first. Save a wide view and a close view of the hardest interaction before dressing the set.

**Contents** · [Layout](#design-around-events) · [Clearance](#reserve-space-for-the-moving-body) · [Cameras](#compose-in-depth) · [Lighting](#light-the-action-through-the-route) · [Materials](#make-surfaces-hold-up-in-motion) · [Effects](#time-the-world-and-the-sound) · [Checks](#review-the-finished-sequence)

## Design around events

For a new set, sketch its functional space at the chosen scale. A stationary exchange needs reach and sightlines. Flight through an opening needs a clear volume. Mark the positions where the character sees a challenge, chooses a route, makes contact and releases. Draw the intended direction of travel through turns, landings and pauses. Place each obstacle where the performer can perceive and act on it. For a chase, give the audience an early glimpse of at least one landmark they will see again at close range.

Keep one event record for animation, set mechanics, effects and sound. Store seconds, object identity, the contact patch in that object's coordinates, the expected load and a release condition. Derive release times from the solved performance when possible. If an external beat is fixed, make the pose and mechanism agree with it before adding effects.

| Event | Build constraint | What the audience should see |
|---|---|---|
| Two-hand vault | Reserve two clear patches plus the swept volume of the folded knees | Both hands catch, shoulders move forward, feet unfold beyond the edge |
| Retreat from falling masonry | Keep each support rigid until its authored release, then animate its attached trim with it | Dust leaks first, a block turns under the departing heel, the gap opens |
| Pick up a glass | Match the grasp surface, table height and glass base in both animation and render meshes | Fingers close, contact shadow separates from the table, liquid responds |
| Swim through a hatch | Reserve clearance for fins, loose gear, bubbles and a turning torso | A hand on the rim changes the swimmer's course and releases into a glide |

Attach decorations to the part that moves. Keep a door guide on the wall and its latch on the door. Preserve world transforms when parenting. Stress-test a hinge, collapsing floor or floating platform at its fastest point before modeling the joints in detail.

Decide what information each surface gives the performer. A worn bright edge can suggest a familiar handhold. Let a loose tile tilt enough to explain a hurried transfer of weight. Mark a muddy approach with older tracks, then leave a new print whose depth and direction follow the loaded foot. On a springy floor, show deflection through a neighboring seam or reflected highlight. Give the camera a view of the change long enough for the audience to connect the reaction to its cause.

## Reserve space for the moving body

For each interval, accumulate bounds of the posed body, accessories and camera near plane. Use these to reject distant obstacles cheaply. Check nearby pairs against evaluated geometry, including deformation, relief and true displacement. A point inside a bounding box only identifies a candidate. A closest-surface query measures distance but may miss a crossing by the edge of a large triangle. Combine triangle tests with signed distances where the mesh orientation is reliable.

Protect a small neighborhood around each foot or hand patch during erosion, scatter and simplification. Preserve the chosen support height, normal and edge profile there. Let wear increase beyond the patch. Give small chips and metal inlays actual depth when they affect a silhouette, shadow or grip. Check the finished collision surface again after bevels and subdivision. If a support bends, carry its anchors on the same deformed surface used by the render.

Measure clearances in the direction of possible failure. A fast shutter can pass through hair between frames. A spinning blade may sweep much faster at its tip than at its origin. For a first sampling estimate, choose a time step below `clearance / relative speed`, including rotational tip speed. Refine near the closest approach or use continuous collision detection. Include motion-blur exposure times. Record whether a test used centerlines, skin vertices or the full thickness of the moving parts.

## Compose in depth

Design three distances. Nearby surfaces show contact, texture scale and speed. Midground shapes reveal the route and establish landmarks. The far background gives orientation and a stable horizon. For a small lateral camera move `b`, two stationary features at depths `z₁, z₂` shift relative to each other by about `f b (1/z₁ − 1/z₂)` pixels for focal length `f` in pixels. Use this estimate to decide which features need geometry. A single panorama works best for negligible parallax.

Stage the decisive poses through every requested camera. Leave room in the direction of motion. Keep verticals away from the head at takeoff and the silhouette of the landing leg distinct from the ledge. On a reverse view, check entrances, prop visibility and screen direction again. If a foreground object wipes across the image, place the wipe between decisions. A readable establishing view can make a later reversal easy to follow.

Test the camera center and near-plane corners against the set. Cast sightlines to the eyes, active hands, feet and the obstacle edge throughout each action. Review a low-resolution image sequence for partial occlusion. A clear ray to the head can coexist with a hidden hand plant. Smooth the camera's tracking target over several steps while allowing the body to move within frame. Check the destination crop, including vertical or square versions, before committing to inserts.

## Light the action through the route

Choose motivated sources and the shadows they cast. Lock color management and a starting exposure. Walk the character through the brightest opening and darkest recess. Inspect the face, dark fabric, floor contact and metal at both extremes. Use reflected light or a broad fill where a key gesture disappears. A strong rim on every edge can flatten the silhouette and make an occluded limb appear detached.

| Setting | Lighting and depth choices | Common failure to test |
|---|---|---|
| Bright tiled atrium | Broad window light, a darker return wall behind pale clothing, localized reflections at the floor | Clipped windows or a mirrorlike floor confuse the foot outline |
| Mountain pass at dawn | Low directional light, cooler sky fill, separated spires and denser haze lower in the valley | A tower follows the head or a repeating skyline gives little sense of progress |
| Submerged ruin | Directional light from above, distance-dependent color loss, sparse suspended matter and moving caustics | Flicker hides the eyes or fast bubbles imply a current the cloth ignores |
| Dim workshop | Pools of work light, silhouettes of equipment, a quieter background behind the hands | Emissive tools blow out while the object being handled goes unreadable |

For inexpensive atmospheric depth, blend distant color toward a sky or haze color using transmission `exp(−σd)`, with distance `d` and extinction coefficient `σ` in inverse scene units. Use separate color channels for selective absorption. Match the haze to the viewing direction near a bright sky. Depth shading cannot cast volumetric shadows or place a shaft of light between nearby objects. Use localized volumes where those interactions matter. Check haze cards edge-on and from below. Exclude them from exports that lose their transparency.

## Make surfaces hold up in motion

Build materials at three scales. Broad wear follows exposure, drainage or traffic. Medium detail describes seams, chips and tool marks. Fine detail varies roughness and normals. Tie wetness to low spots and runoff, dust to sheltered recesses and polished wear to repeated contact. Use rest coordinates or UVs on moving objects so their grain travels with them. Sample a shared world field for drifting mist, wind or ripples.

Reduce fine contrast as details approach pixel size. Review thin rails, fur, foliage and glints over consecutive frames with final antialiasing, denoising and motion blur. Use instancing for repeated geometry, then vary spacing and grouping according to the terrain. Break repetition with a few distinctive structures where the choreography changes. Compare a simplified preview against the full set at its contact patches and fastest camera moves.

## Time the world and the sound

Drive an impact from the local relative velocity, surface type and estimated load. Give grit a sharp start, a few larger particles a readable trajectory and fine dust a slower expansion. Inherit motion from a moving surface. Keep the main plume away from the contact until the load is visible. For water, distinguish a surface splash from submerged bubbles and suspended sediment. Let wind or current affect loose clothing, foliage and effects consistently. Cache with deterministic seeds and enough preroll for an arbitrary shot start.

When sound is in scope, build separate layers for contact, body effort, equipment, environment and music. Place the first audible transient at the impact when the listener is close. Let gravel scatter, metal ring or a room reflection arrive afterward. Vary successive steps by load and surface. Let the sound of a failing support precede its fall when the character reacts to it. Choose whether the listener follows the camera or stays with the performer. Keep ambience continuous across close cuts and avoid abrupt stereo reversals.

For a constant-speed excerpt beginning at source time `s₀` and edit time `e₀`, place a cue from source time `s` at `e₀ + (s − s₀)/r`, where `r` is source seconds per edit second. For a speed ramp, invert the actual time mapping. Rebuild transients and room tails separately when stretching makes them indistinct. Check the decoded film for sync, clipping, mono cancellation and silence at joins.

## Review the finished sequence

Inspect the darkest shot, fastest crossing, closest grip and widest reverse view at delivery size. Listen once without picture and watch once without music. If an action loses its meaning, isolate the cause by hiding effects, flattening the lighting or locking the camera. Restore each layer after fixing the underlying issue.

Time representative frames before a full render. Include scene loading, peak memory and the most expensive effect. Prefer reducing distant geometry or volume samples where a comparison shows little visible change. Reopen any portable preview independently, seek directly into an impact and orbit behind the set. Check moving parents, transparent surfaces, support heights, synchronized sound and hidden faces. State which effects, lighting or geometry were simplified.
