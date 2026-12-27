# What could an observer tell?

[Sunflower Step](Sunflower-Step.html) · [Signal test](paired.cpp) · [Paired runs](results.json)

Math Workshop suggested matching entire public traces. Its example shows how to distinguish two seat assignments from which seat was selected, even though the final team and the number of questions agree. Here the analogous wire is the moment when the public scanner reaches the private owner’s address.

## Two comparisons

The [existing reader interface](../first-light/top.sv) declares visible, held and word as the recipient bundle. We drove two independently instantiated copies of the exact-packed circuit from one control schedule, with different retained words. The IDs below are synthetic test values.

| Pair | Saved words | First match ticks | Difference samples on match wire | Recipient differences |
| --- | --- | --- | ---: | ---: |
| Two owners in one group | 293,320,210 and 293,320,466 | 1,050 and 1,050 | 0 | 0 |
| Two different groups | 293,320,210 and 65,375,750 | 1,050 and 810 | 16 | 0 |

The first profile has 17 peaches at capacity six or 19 at capacity seven. The other has 5 at capacity two or 14 at capacity five. Each possible stock needs three trays. After adding one peach to every possibility the tray count is still three. Capacity is withheld both times.

Each pair experienced resets after 34,000 and 59,000 startup edges, followed by an uninterrupted boot. The public sequence included a tray question, a withheld capacity answer, a final-edge veto, a committed update interrupted before acknowledgement, a reboot and both questions again. All prompts, grant and confirmation controls, write acknowledgements and resets were the same. The cut schedule never read a private match.

Each run compared **222,694 rising edges** and **445,388 observation samples**. Samples include both sides of each rising edge after the first reset and a readback after the commit. We also required equality of armed, decoded, failed, old_enabled, write_enable, finished, stage and section. The matched replies were three trays, Hold, three trays, Hold. Veto produced no pulse. There was one committed write per reader.

## What stayed private

The differences are useful positive controls. The memory write payload differed during the commit, the private owner fields differed and the second pair selected its groups 240 ticks apart. Routing match_here to a public pin would distinguish the second pair. Routing a raw memory write to an observer would distinguish both.

Keep the selection wire, stored word, private count, capacity and memory data inside the protected interface. A design that exposes a new address bus, retry, selector or arbitration signal needs that signal included in its observation model.

## Unresolved

The experiment is a finite regression check on these two pairs and this input schedule. It does not establish equal traces for every possible history and control stream. It does not measure physical switching, power or emissions.
