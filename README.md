[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/oy-builds/worst-alarm-wake-cat-20261217/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/oy-builds/worst-alarm-wake-cat-20261217/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

# World's Worst Alarm Clock: Wake the Cat

An enormous orange cat has fallen asleep draped right over the top of
the alarm clock, squashing its ringing bells flat under its belly.
The clock is in meltdown — bulging eyes rolled up at the cat, gritted
teeth, sweat flying, one hand shoving futilely at the cat, the other
swinging a tiny mallet at its own muffled bell, legs buckling, rim
cracking under the weight. The cat is bliss: closed happy eyes, a
dangling paw with toe beans, sleep bubbles drifting from its nose.

`main.py` is pure Python standard library: a small scanline rasterizer
draws the scene at 2x, box-downsamples to 1024x1024, and encodes the
PNG by hand (zlib + struct) to `/output/entry.png`. No text in the
picture, no randomness, no assets — byte-identical on every run.
