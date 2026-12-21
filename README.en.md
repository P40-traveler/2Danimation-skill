# Side-view pixel character animation

[简体中文](README.md)

A Codex skill for animating characters in side-scrolling games. Start with a reference illustration, a transparent pixel sprite, or layered artwork. Codex separates moving parts such as hair, sleeves, and props, draws the surfaces that a turn will reveal, and poses the character with a rig. Export a full-speed preview, transparent PNG frames or a sprite sheet, and per-frame timing, movement, and event data.
（I strongly advise using gpt-6.3 astra with max inference effort）

[Watch the project introduction on Bilibili](https://www.bilibili.com/video/BV1Hg1CzsEi5/)

![A character rises into the air and fires a golden beam.](examples/sky-arsenal.gif)

## Add the skill to a project

1. Download the repository from GitHub using **Code → Download ZIP** and extract it. If you already have a local clone, use that copy.
2. Copy the entire `pixel-sideview-char-anim` folder into `.agents/skills/` at the root of your game or art project. The skill file should now be at `.agents/skills/pixel-sideview-char-anim/SKILL.md` in that project.
3. Install the rendering dependencies in the Python environment Codex will use.

   ```sh
   python -m pip install numpy Pillow
   ```

## Make a first animation

Open the project in Codex. You can start with just a character reference and decide on a motion later. For example, attach your illustration and send this first message.

> Use `$pixel-sideview-char-anim` to make a transparent, right-facing base sprite from this reference. Show it to me at native size and enlarged, then pause so I can review it.

The presets are 80 px at about 4.25 heads tall and 160 px at about 5 heads tall. You can also choose a custom height and proportion. Use the previews to request changes to the silhouette, clothing details, or stray pixels. Once you're happy with the sprite, send a second message with the action and output files you want.

> Use this version. Have the character run two steps forward, stop, and look back. Deliver a GIF at normal speed and a transparent PNG sequence.

If you already know the motion, you can include it with the reference in your first message. If you have an approved pixel sprite, Codex can go straight to cutting it into parts at its existing size and proportions.

The full workflow and motion reference notes are available in Chinese. [Skill workflow](pixel-sideview-char-anim/SKILL.md) · [Motion reference index](pixel-sideview-char-anim/references/motion-direction.md)

## Animation examples

| Blade contact and recoil | Motion trails |
| --- | --- |
| ![A sweeping sword arc knocks a training dummy back.](examples/twelve-slashes.gif) | ![Colored trails follow the character through a dash, a jump, and a turn.](examples/rainbow-trail.gif) |

| Kicks and follow-through | Layered effects |
| --- | --- |
| ![A character chases a retreating dummy with low and airborne kicks.](examples/dummy-chase.gif) | ![A winged character hovers as animals charge across a forest clearing.](examples/forest-spirit-combo.gif) |

## Testing and contributions

This skill has been tested in Codex with GPT-6.2 and GPT-6.3 series models. Other agents and model families have yet to be tested. Pull requests are welcome, including fixes and compatibility reports. If you try a different setup, the agent, model, and steps you used will help others reproduce the result.

## Copyright and license

Copyright © 2026 P40-traveler and contributors. The original skill instructions, documentation, and Python code are available under the [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE). The license grants no rights to Anthropic, PBC or the other parties excluded under Section 2. All other users may use these materials commercially, modify them, and redistribute them subject to the license terms.

The character designs shown in the examples belong to their respective rights holders, including Kuro Games and A-SOUL Official. The license does not cover the artwork and animations in `examples/`. They are shown here for non-commercial study and technical demonstration. Commercial use requires permission from the relevant rights holders.
