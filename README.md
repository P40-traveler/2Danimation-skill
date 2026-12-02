# 横版像素角色动画 Skill

[English](README.en.md)

给 Codex 一张角色参考图、一张透明像素母版，或一组已分层的部件，就可以制作横版游戏角色动画。这个 skill 把头发、衣物、四肢和道具拆成可复用的部件，补齐转身时会露出的面，再用骨架摆出动作。成品可导出为原速预览、透明 PNG 序列或图集，并附逐帧时长、位移和事件数据。

![角色升空后向前射出金色光束](examples/sky-arsenal.gif)

## 安装到项目

1. 在仓库页面选择 **Code → Download ZIP** 并解压。把其中含有 `SKILL.md` 的整个 `pixel-sideview-char-anim` 文件夹复制到目标项目的 `.agents/skills/`。
2. 确认项目中可以找到 `.agents/skills/pixel-sideview-char-anim/SKILL.md`。
3. 在用于渲染的 Python 环境中安装依赖。

```shell
python -m pip install numpy Pillow
```

## 制作第一段动画

在 Codex 中打开目标项目，附上角色图，写明角色要做什么，以及你想拿到哪些文件。

> 用 `$pixel-sideview-char-anim` 让图中的角色向前跑两步，停住后回头看。先给我看像素母版，等我确认再做动作。最后交付原速 GIF 和透明 PNG 序列。

如果提供的是参考图，Codex 会先请你选择角色身高和头身比。默认档为 80 px、约 4.25 头身，中等精度档为 160 px、约 5 头身，也支持自定义。母版完成后，你可以看原大和放大预览，再决定是否整理零散像素。如果已经有定稿的透明像素母版，可以直接从拆件开始。[完整流程](pixel-sideview-char-anim/SKILL.md) · [动作专题索引](pixel-sideview-char-anim/references/motion-direction.md)

## 更多动画示例

| 剑刃轨迹与受击反馈 | 疾跑、跃起与转身 |
| --- | --- |
| ![剑刃划出弧光，击退训练假人](examples/twelve-slashes.gif) | ![彩色残影跟随角色疾跑、跃起和转身](examples/rainbow-trail.gif) |

| 地面与空中踢击 | 空中悬停与地面奔跑 |
| --- | --- |
| ![角色用低踢和空中踢击追上后退的假人](examples/dummy-chase.gif) | ![有翼角色停在空中，兽群从林间奔过](examples/forest-spirit-combo.gif) |

## 版权声明

本仓库原创的技能文档和 Python 脚本采用 [MIT 许可证](LICENSE)。

示例动画中的角色形象及相关知识产权分别归 Kuro Games（库洛游戏）和 A-SOUL Official 等相应权利人所有。`examples/` 中的角色素材和动画仅作非商业学习与技术演示。MIT 许可范围不含这些示例素材。商业使用须另行取得相应权利人的授权。
