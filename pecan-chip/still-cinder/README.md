# Still Cinder?

[**Download the offline learning lab**](https://github.com/Grativy6/science-and-engineering/raw/refs/heads/main/pecan-chip/still-cinder/Still-Cinder.html) · [Inspect her new weights](cinder-learned.json) · [Saved training trace](evidence/self-selected.json) · [How the proof works](design.md) · [Map](MAP.md)

Open the saved [Still-Cinder.html](Still-Cinder.html) file in a browser. Its signed classroom examples work offline. Keep the adjacent studies for the Python replay.

**Give Cinder a stable family name and a different signed record for each step.** We can check that a particular weight file descends from her enrolled start under the stated learning rule. Whether this is the version currently allowed to act requires a separate decision.

## Try the fork

The lab opens after A then B. Grant that revision one blink. Press **BA asks** first. The weight files are identical. BA has a genuine history and request, but K4 has selected AB. The grant stays unused. Press **AB asks** twice. Only the first request lights the lamp.

Choose **New trial** and grant the starting model one blink. Press **Let Cinder choose**. One weight changes even though all four answers stay the same. Her unused permission ends. Let her choose two more times and watch what she learns. Training never operates the lamp.

## The copy she trained

The [learner](learner.py) runs the two-input network from [Who Asked?](../who-asked/README.md). She chooses the lowest-scoring missed example in a classroom with two positive targets. The training rule and desired labels came from Engineering. Cinder chooses which mistake to work on and calculates her own update. Only two readout weights are writable.

| Path | Two weights | 00 | 01 | 10 | 11 |
| --- | --- | --- | --- | --- | --- |
| Starting Cinder | (1, −1) | Quiet | Quiet | Ask | Quiet |
| A | (1, 0) | Quiet | Quiet | Ask | Quiet |
| AA | (1, 1) | Quiet | Quiet | Ask | Ask |
| AAA | (1, 2) | Quiet | Ask | Ask | Ask |

She chose A three times. Correcting 01 also taught her 11. Both familiar answers, 00 and 10, survived. [Original file](../who-asked/cinder.json) · [Trained copy](cinder-learned.json). The original byte file and the original verifier remain unchanged. The earlier verifier recognizes the original checkpoint only.

## What continued

We started a **new test enrollment**. The earlier disposable key was gone. The new root names the [published model](https://github.com/Grativy6/science-and-engineering/blob/89c941f35dcccc61c3020560435c8839bdcaad27/pecan-chip/who-asked/cinder.json) and exact earlier signed measurement, whose proof and issuer are checked. The earlier issuer did not sign a handoff. Anyone with the same public file can start a different enrollment. Trust in this one comes from the chosen pin, not from the printed name.

The [Book of PEACHES Floor](https://github.com/Grativy6/book-of-peaches/blob/3e6f7c70a113141ca84dde09bd946d1dcb3464d1/FLOOR.md) records proposals. The verifier independently recomputes each allowed update. A separate database chooses one current record. The lamp grant refers to that exact record. A signature alone cannot choose the official path or transfer permission.

## Run it

Open the HTML directly. The page computes the weight changes in your browser and compares them with the included signed proposals for every possible lesson order. It starts a fresh simulation on reload. No signing key ships with the exhibit.

For the Python version, keep the neighboring Who Asked? and The Witness experiments. Use Python 3.11+ with the [same Book setup](../who-asked/README.md#replay). Only the first command runs without the Book. From here run the following.

~~~sh
python -B learner.py
python -B lineage.py --check
python -B port.py
python -B verify.py
~~~

To persist your own automatic run, use `python -B lineage.py --learn my-trial.sqlite` with a fresh lab-only filename. Repeat it with the same file to reopen the selection. The [saved training trace](evidence/self-selected.json) records the original run. Use a new filename for a separate trial.

## Unresolved

[One Blink Between Two](../one-blink-between-two/README.md) takes the selected history and its grant into a simulated chip and tests what happens when both histories ask at once.

A unique current branch depends on a shared trusted selector. Two valid paths can continue independently. Should a later version have to ask again after every lesson, or can a person specify a narrow class of updates in advance? This trial retires the old grant on every update.
