# Direct, repair or review a 3D performance

Copy the brief below into your coding agent. If the skill is not installed, give the agent access to the repository and point it to [SKILL.md](skills/conceptual-smooth-rigging/SKILL.md). Replace the brackets with what matters to you. A sentence is enough for a new scene. For a repair, include the editable project and a moment where the problem is easy to see.

```text
Use conceptual-smooth-rigging. [Create, repair or review] [subject doing an action in a place]. At [important moment], I want to see [specific behavior]. Keep [identity, timing, controls or other constraints]. Return [editable scene, motion, video or review] in [format].

Inspect the available inputs and say which decisions they support. Choose a test that could reveal a failure at the important moment. For a new film, start with a short sequence at delivery quality. For a repair, reproduce the failure before changing a copy. For a review, leave the source untouched.

Check the performance at normal speed and from a revealing second angle if the project supports it. Keep the clean result separate from diagnostic overlays. Tell me what you verified, what you had to infer and where the result still falls short.
```

## Choose a task

| I have | Copy this prompt | What to expect |
|---|---|---|
| An idea for a character and an action | [Build a new scene](prompts/new-scene.md) | A finished short sequence tested on the hardest move, then the complete editable scene |
| Footage, stills or motion data | [Turn references into motion](prompts/reference-to-motion.md) | A timed performance on the target rig with a matched view and an independent angle |
| A joint that pinches, tears or twists | [Repair a joint](prompts/repair-joint.md) | A revised rig, a matched comparison and checks across the action |
| A character interacting with a set or prop | [Fit the action to the environment](prompts/character-environment.md) | Synchronized contacts, clearances and surface response in the same scene |
| A finished shot that feels wrong | [Review the performance](prompts/visual-review.md) | A ranked, timecoded set of findings with visual evidence and suggested fixes |

## Example

```text
Use conceptual-smooth-rigging. My courier looks weightless as she jumps from a moving ferry to a wet pier. In the attached scene, keep the ferry speed, camera and 12-second duration. Let the last foot push from the rolling deck and show her absorbing the landing before she runs on. Save a new Blender file and a silent 1080p clip. Show me the same jump from the side in a separate clip so I can judge the two contacts.
```

For an example of what a review can reveal, see the [warrior's thigh during a camera turn](docs/review/Review.md).
