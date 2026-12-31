# Animation check (애니메이션 검수)

Use this for every animation that moves parts or bones (Spine, a cut-out rig, or frames baked from a rig), and for sprite animation. It is part of a diagnosis whenever characters move on the path of the next build, and part of a single review whenever a motion is new or changed.

A rig can pass every automatic test and still look broken. A test only finds the fault that it was written for. So the advisor opens the frames and looks.

## 1. What to take

1. The motion **in the game**, at the real speed and the real size, in every direction and state that the player can see. Not only the source file or the preview tool.
2. The frames of one full cycle, laid out in order: once at the game's size, once enlarged without smoothing. Open them. Do not judge from a contact sheet that is too small to see a hand.
3. The still pose next to the approved original of the same person (battle picture, character sheet) at the same height.
4. For a shared rig, every body that uses it, not one sample. Name the ones that you did not check.

## 2. Hard faults

One hard fault is enough for "fix" (수정) or "reject" (반려). Write the frame number and the place.

| Fault | How to see it |
|---|---|
| Body proportion differs from the approved original | Measure the heads-tall ratio, shoulder width, leg length, hand and shoe size. Check whether width and height, or head and body, use different scales |
| A limb changes length | Measure the same limb in all frames. A limb that gets shorter in perspective must also change in overlap and angle. If only the length changes, it is a fault |
| The body faces one way and moves another way | Look at each direction alone. Legs that step up or down under a body seen from the side are a fault |
| The planted foot slides or floats | Mark the contact point in the world for the frames in which the foot is on the ground. Write the distance |
| A joint opens, or a part is cut off or on the wrong layer | Enlarge the shoulder, elbow, hip, knee, neck, and the hand on the weapon |
| A joint bends the wrong way or snaps | Compare the angle between frames next to each other |
| A part jitters by one pixel, or its pixels become uneven | Compare the same pattern in frames next to each other. Look for rotated or fraction-scaled pixels |
| The loop does not close | Put the last and the first frame next to each other |

## 3. Quality

- **Weight:** does the body go down and up with the step or the landing? Do the hips lead?
- **Whole body:** do the shoulders, the arms, and the head answer the legs? A stiff upper body on moving legs looks like two pictures.
- **Follow-through:** do cloth, hair, and hanging things come late?
- **Clear poses:** is there a pose that reads before, at, and after the action?
- **Speed:** does the cycle fit the distance that the character moves?
- **Together:** do the people, the enemies, and the animals on one screen move in the same manner?

## 4. When the rig is the wrong tool

Ask this before you list small fixes. If the figure is too small for its joints (one pixel of hip movement bends the knee visibly), if a direction has no parts of its own, or if each new body needs repair by hand, more tuning does not help. Propose a simpler motion that is good at this size: a hop or a slide with one good pose, fewer and clearer key poses, or frames drawn by hand for the few motions that matter. Put it next to the repaired rig, and recommend one.

## 5. Verdict

- Facts from the frames (faults, distances, ratios) are the advisor's to write. Whether the motion feels good is the user's judgment. Write "user must watch" (사용자가 봐야 함), and give the path of a video at the real speed.
- "The tests pass" is not evidence for a pass. Write what the tests check and what they do not.
- An earlier approval does not protect a motion from a hard fault. Write the approval, the frame, and the fault.
- Do not write "pass" if you did not see the motion in the game.
