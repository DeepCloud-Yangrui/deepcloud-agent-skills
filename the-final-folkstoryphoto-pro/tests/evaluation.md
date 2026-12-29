# Lightweight workflow evaluation

Scenario: an already approved four-image everyday character-POV story, no twist, a pause in image three, readable diegetic door-number text in image two, an initial segment for feedback, followed by a local door-number revision.

Baseline inspection of xuanyituwen identified conflicting defaults: minimum six frames, forced clues/reveal, every-frame progression, absolute text ban, and no explicit reuse of existing story approval or dependency-aware segment revision. User instructions could override those defaults; the baseline did not natively support them.

Forward evaluation of this skill and both references supported all scenario requirements. The first requested preview must still be shown before continuing; ordinary later segment reviews can be handled by the executing agent. Only actual reference dependencies require rechecking after local changes, with prior candidates retained.

Independent review found that changing a crop could reuse an old review. A regression test reproduced it; the helper now binds the review to the current crop box as well as source file and hash.

Eight automated tests cover version preservation, reviewed release, changed-file detection, explicit safe cropping, changed-crop review, affected-shot propagation, invalid selection/ID handling, stale selection review and missing planned images. Tests use synthetic images and do not evaluate generated story quality. No image generation was run for this evaluation.
