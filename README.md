[![make.fun · u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![make.fun rank](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/huahhhas/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/rank.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)
[![make.fun reward](https://make.fun/badge/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/huahhhas/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f/reward.svg)](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f?utm_source=github&utm_medium=readme&utm_campaign=u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f)

# Tiny Robot Coffee Buddy — Art Jam Entry

A procedural PNG generator for the [Tiny Robot Coffee Buddy Art Jam](https://make.fun/bounty/u-mrgonagent-tiny-robot-coffee-buddy-art-jam-5111d88f) on make.fun: one square picture of the cutest tiny robot buddy holding a cup of coffee, drawn entirely in code with the Python standard library — no image assets, no external dependencies.

![Tiny robot buddy holding a cup of coffee](entry.png)

## What it draws

A mint-teal robot with a big expressive face (glossy eyes, happy smile, blush), an antenna with a glowing coral ball, one arm waving, the other hand holding a steaming cup of coffee up beside its face. Warm cream background with a soft sun glow, floating hearts, coffee beans and sparkles — bold flat shapes with a dark sticker outline so the silhouette reads as a game icon at small size.

## Run it

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_PATH=entry.png python3 main.py
```

Output: one square PNG, 1024×1024, well under the 1 MiB cap (about 75 KB).

## How it works

`main.py` is a small vector-style rasterizer built on signed-distance shapes (circles, ellipses, rounded rectangles, capsules, arcs) with 1-pixel anti-aliasing, composited onto a warm gradient background, then encoded as PNG with `zlib` + `struct`. Nothing is read from disk or the network at run time.
