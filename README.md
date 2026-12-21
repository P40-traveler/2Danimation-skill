# 横版像素角色动画 Skill

[English](README.en.md)

给 Codex 一张角色参考图、一张透明像素母版，或一组已分层的部件，就可以制作横版游戏角色动画。这个 skill 把头发、衣物、四肢和道具拆成可复用的部件，补齐转身时会露出的面，再用骨架摆出动作。成品可导出为原速预览、透明 PNG 序列或图集，并附逐帧时长、位移和事件数据。
（强烈建议试试用6.3astra max推理强度试试，token消耗可控而且效果相当不错，我的天呐astra大人）

[在 B 站观看项目介绍视频](https://www.bilibili.com/video/BV1Hg1CzsEi5/)

![角色升空后向前射出金色光束](examples/sky-arsenal.gif)

## 安装到项目

1. 在仓库页面选择 **Code → Download ZIP** 并解压。把其中含有 `SKILL.md` 的整个 `pixel-sideview-char-anim` 文件夹复制到目标项目的 `.agents/skills/`。
2. 确认项目中可以找到 `.agents/skills/pixel-sideview-char-anim/SKILL.md`。
3. 在用于渲染的 Python 环境中安装依赖。

```shell
python -m pip install numpy Pillow
```

## 制作第一段动画

在 Codex 中打开目标项目。动作还没定时，可以只附角色参考图，先把像素母版做到满意。例如先发这样一条消息。

> 用 `$pixel-sideview-char-anim` 把这张参考图做成朝右站立的透明像素母版。先给我看原生大小和放大图，这一步做到母版就停。

Codex 会先请你选择像素身高和头身比。默认档为 80 px、约 4.25 头身，中等精度档为 160 px、约 5 头身，也支持自定义。看到母版后，可以指出想调整的地方，例如保留眼睛的高光、整理袖口的杂色。对外形和细节满意后，再发一条消息描述动作和交付格式。

> 就用这版母版。让角色向前跑两步，停住后回头看。最后给我原速 GIF 和透明 PNG 序列。

如果已经想好了动作，也可以在发参考图时一并描述，并说明希望在哪一步看预览。已有定稿的透明像素母版时，直接附上即可从拆件开始。[完整流程](pixel-sideview-char-anim/SKILL.md) · [动作专题索引](pixel-sideview-char-anim/references/motion-direction.md)

## 更多动画示例

| 剑刃轨迹与受击反馈 | 疾跑、跃起与转身 |
| --- | --- |
| ![剑刃划出弧光，击退训练假人](examples/twelve-slashes.gif) | ![彩色残影跟随角色疾跑、跃起和转身](examples/rainbow-trail.gif) |

| 地面与空中踢击 | 空中悬停与地面奔跑 |
| --- | --- |
| ![角色用低踢和空中踢击追上后退的假人](examples/dummy-chase.gif) | ![有翼角色停在空中，兽群从林间奔过](examples/forest-spirit-combo.gif) |

## 测试环境与贡献

本项目在 Codex 中使用 GPT-6.2、GPT-6.3 系列模型进行了测试。其他 Agent 或模型环境尚未测试。欢迎提交 PR，无论是补充其他环境的实测结果、改进动作制作流程，还是修正文档。

## 版权声明

版权所有 © 2026 P40-traveler 及贡献者。本仓库原创的技能文档和 Python 脚本采用 [MIT + NO CLAUDE 许可证（MITNC-1.0）](LICENSE)。该许可证不向 Anthropic, PBC 及第 2 条列明的其他主体授予任何权利。其他用户可在遵守许可条款的前提下商用、修改和再分发这些文档和脚本。

示例动画中的角色形象及相关知识产权分别归 Kuro Games（库洛游戏）和 A-SOUL Official 等相应权利人所有。上述许可不涵盖 `examples/` 中的角色素材和动画。这些示例仅作非商业学习与技术演示，商业使用须另行取得相应权利人的授权。
