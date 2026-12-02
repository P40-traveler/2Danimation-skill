# Side-view pixel character animation

[简体中文](README.md)

A Codex skill for animating characters in side-scrolling games. Start with a reference illustration, a transparent pixel sprite, or layered artwork. Codex separates moving parts such as hair, sleeves, and props, draws the surfaces that a turn will reveal, and poses the character with a rig. Export a full-speed preview, transparent PNG frames or a sprite sheet, and per-frame timing, movement, and event data.

![A character rises into the air and fires a golden beam.](examples/sky-arsenal.gif)

## Add the skill to a project

1. Download the repository from GitHub using **Code → Download ZIP** and extract it. If you already have a local clone, use that copy.
2. Copy the entire `pixel-sideview-char-anim` folder into `.agents/skills/` at the root of your game or art project. The skill file should now be at `.agents/skills/pixel-sideview-char-anim/SKILL.md` in that project.
3. Install the rendering dependencies in the Python environment Codex will use.

   ```sh
   python -m pip install numpy Pillow
   ```

## Make a first animation

Open the project in Codex, attach your artwork, and describe the motion and the files you need.

> Use `$pixel-sideview-char-anim` to animate the attached character running two steps forward, stopping, and looking back. Show me the base sprite and wait for my approval before animating it. Deliver a GIF at normal speed and a transparent PNG sequence.

For an illustration, choose a native sprite height and body proportion. The presets are 80 px at about 4.25 heads tall and 160 px at about 5 heads tall. Custom proportions are supported. Codex shows the base sprite at native size and enlarged so you can decide whether to clean up stray pixels. An existing pixel sprite keeps its size and proportions and goes straight to the cutout stage.

The full workflow and motion reference notes are available in Chinese. [Skill workflow](pixel-sideview-char-anim/SKILL.md) · [Motion reference index](pixel-sideview-char-anim/references/motion-direction.md)

## Animation examples

| Blade contact and recoil | Motion trails |
| --- | --- |
| ![A sweeping sword arc knocks a training dummy back.](examples/twelve-slashes.gif) | ![Colored trails follow the character through a dash, a jump, and a turn.](examples/rainbow-trail.gif) |

| Kicks and follow-through | Layered effects |
| --- | --- |
| ![A character chases a retreating dummy with low and airborne kicks.](examples/dummy-chase.gif) | ![A winged character hovers as animals charge across a forest clearing.](examples/forest-spirit-combo.gif) |

## Copyright and license

The original skill instructions, documentation, and Python code are available under the [MIT License](LICENSE).

The character designs shown in the examples belong to their respective rights holders, including Kuro Games and A-SOUL Official. The artwork and animations in `examples/` are outside the MIT license grant and are shown here for non-commercial study and technical demonstration. Commercial use requires permission from the relevant rights holders.
