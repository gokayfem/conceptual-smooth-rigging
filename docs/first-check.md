# Check a joint in Blender

This walkthrough takes three poses from the orc run. It reads the scene and writes a report. It leaves the rig unchanged and works without an AI agent.

## Get the scene and the checker

You need the full checkout, the revised Blender file and Blender 5.2.2. The checkout contains the script. Blender supplies its Python and NumPy.

With Git and curl installed, run the commands below. No GitHub account is required. If you already cloned the repository, open a terminal at its root and skip the first two lines.

```sh
git clone https://github.com/gokayfem/conceptual-smooth-rigging.git
cd conceptual-smooth-rigging
mkdir -p downloads
curl -fL https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.blend -o downloads/Warrior.blend
```

You can also download [Warrior.blend](https://github.com/gokayfem/conceptual-smooth-rigging/releases/download/v0.1.0/Warrior.blend) in a browser and place it in a folder called `downloads` in the checkout.

## Run the check

The file is called `Warrior.blend`. Inside it, the body mesh is named **Weir**. Use that name after `--mesh`. Choose a fresh report path if you already have a file named `scan.json`.

```sh
blender --factory-startup --disable-autoexec -b downloads/Warrior.blend \
  --python-exit-code 1 \
  --python skills/conceptual-smooth-rigging/scripts/scan_skin.py -- \
  --mesh Weir --frames 1241 1954 2241 --fast --json downloads/scan.json
```

If the shell cannot find Blender, use the full path to the executable. On macOS this is usually `/Applications/Blender.app/Contents/MacOS/Blender`. In PowerShell, paste the command on one line and remove the line-ending backslashes.

## Read the result

The included scene produced this output in Blender 5.2.2. Small numerical differences are possible on other systems.

```text
Weir @1241: flagged 4.463% of reference area, 15895 triangles
Weir @1954: flagged 8.838% of reference area, 25837 triangles
Weir @2241: flagged 6.417% of reference area, 21840 triangles
```

Start at **1954**, the two-hand vault. Pause and look under the arms and around the shoulders. The percentages describe how much resting surface area belongs to triangles that shrink or stretch beyond the cutoffs. They include the costume. They cannot tell you how much muscle volume remains or whether the body intersects the obstacle.

At **1241**, keep the pose fixed and orbit from the side toward the knee. At **2241**, compare the hip fold from the front and behind. See the [review](review/Review.md) for the camera and limb measurements.

## Try your own rig

Replace the scene path, object name, frame numbers and report filename. Use the mesh object name from the Outliner, including capitalization. Include the frame before contact, the deepest bend and the release. If ordered point or face checks fail, inspect modifiers that add, remove or reorder geometry. A topology change prevents direct comparison by vertex index.

For a repair, give your agent the scene and report with the [joint repair prompt](../prompts/repair-joint.md). Pick the worst frame by eye as well as by measurement. Verify the full action and review the exported camera turn before accepting the repair.
