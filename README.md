# 横版像素角色动画 Skill

给 Codex 一张角色参考图、一份透明像素母版或一组分层素材，再描述你想做的动作。这个技能从母版拆出角色的脸、服装与配饰，用骨架摆出关键姿势，补画转身后露出的部位。完成后可以导出动画预览、透明 PNG 序列或图集，以及逐帧时长、位移和事件数据。

![菲比的空中武装与光炮动画](examples/sky-arsenal.gif)

*菲比 · 空中武装与光炮*

## 安装与使用

1. 下载并解压 [v1.0 技能包](https://github.com/P40-traveler/2Danimation-skill/releases/download/v1.0/pixel-sideview-char-anim-v1.0.zip)，将里面的 `pixel-sideview-char-anim` 文件夹放进目标项目的 `.agents/skills/`。
2. 在用于渲染的 Python 环境中运行 `python -m pip install numpy Pillow`。
3. 在 Codex 中打开该项目，附上角色图，像下面这样描述动作和交付格式。

> 用 `$pixel-sideview-char-anim` 给图里的角色做一段朝右起跑的动画。角色高 80 px，约 4.25 头身。先给我看母版，再做压低重心、蹬地和迈出第一步的动作。最后给我原速 GIF 和透明 PNG 序列。

新角色可选 80 px（约 4.25 头身）、160 px（约 5 头身），也可自定身高与头身比。已有像素母版时沿用它的尺寸和比例。各阶段的制作与交付方式见[技能说明](pixel-sideview-char-anim/SKILL.md)，走跑、腾空、武器和配饰的绘制参考见[动作专题索引](pixel-sideview-char-anim/references/motion-direction.md)。

## 更多动画示例

| 红披风 · 逆汐十二斩 | 红披风 · 虹轨叠印 |
| --- | --- |
| ![逆汐十二斩的假人试打](examples/twelve-slashes.gif) | ![虹轨叠印](examples/rainbow-trail.gif) |

| 红披风 · 冲刺十连踢 | 圣嘉然 · 三段普攻与森灵奔袭 |
| --- | --- |
| ![冲刺十连踢追击假人](examples/dummy-chase.gif) | ![160 px 版三段普攻与森灵奔袭](examples/forest-spirit-combo.gif) |
