---
id: docs.index
title: 文档索引
summary: design-tips 的人工导航；完整页面索引见 _generated/index.md。
type: reference
kind: index
status: active
owner: "@simiely"
topics: [design]
source_type: doc
source: README.md
last_reviewed: 2026-12-30
related: []
---
# 文档索引

本页只做人工导航；按 type/kind 的完整索引与反链由生成器产出，见 [生成索引](_generated/index.md)。

## 入口

- [README](../README.md) — 项目简介与软件索引
- [AGENTS](../AGENTS.md) — AI / 维护者入口：路由、关键坑、命令
- [DEVELOPMENT](../DEVELOPMENT.md) — 目录架构与关键问题记录
- [CHANGELOG](../CHANGELOG.md) — 版本历史

## 跨软件通用

- [动图 WebP 无缝循环重制](common/动图WebP无缝循环.md) — "填满即重置"的动图 → 无缝循环：探针、重画、接缝验收
- [图标动效 Lottie 制作](common/图标动效Lottie制作.md) — SVG 图标 → 调帧基准页 → JSON：拆件、蒙版、保持帧、逐帧核对
- [图标动效 Lottie：画布与速度](common/图标动效Lottie画布与速度.md) — 图标集共用方形画布（边长 = 图标中心到动画最远外伸 ×2）各自居中；速度只写在根 fr，子合成 fr 不参与，op 左闭右开
- [图标动效 Lottie：像素级验收](common/图标动效Lottie验收.md) — 无头渲染求墨迹包围盒做 4 倍测量；36 帧网格逐像素比对“交付文件 = 页面播放”；先验墨迹数量再谈 0 差异
- [图标动效 Lottie：交付规范](common/图标动效Lottie交付规范.md) — 空对象统一变换、蒙版与被裁层同变换；白名单、命名版本、配色深拷贝、预览页与交付目录规则
- [图片序列 Lottie 打包](common/图片序列Lottie打包.md) — 逐帧 PNG → 单文件 Lottie：`t:"seq"` 图片资源 + `sequence_0` 预合成、每帧 ip/op 各占一帧；SHA256 逐帧对账；坑：坐标重复变换、非整画布顶对齐、占用中覆盖、按数量清理
- [图标动效 Lottie：左右舵与几何批量改造](common/图标动效Lottie左右舵与几何改造.md) — PDF 基准坐标换算 comp；柱体只拉长中间段保圆角并补偿预合成裁剪框；右舵按坐标重建 `RTL-<原名>.json`；trim 方向关键帧与探针验收
- [视频叠加层无缝循环](common/视频叠加层无缝循环.md) — 循环底片叠程序化雨层：整数周期雨滴写成 `t mod T` 纯函数、预览用 rVFC `mediaTime` 驱动、导出逐帧同帧号、循环自检两数验收

## Figma

- [编辑模式：文字链接导航](figma/编辑模式文字链接导航.md) — 普通编辑模式下点文字跳本文件画板/页面
- [编辑模式：快速定位](figma/编辑模式快速定位.md) — `Ctrl+/`、左栏、Section、`Shift+2`
- [评论排布](figma/评论排布技巧.md) — 评论簇的展开、拖开与错位摆放
- [导航速查](figma/导航速查.md) — 导航/跳转完整汇总

## Illustrator

- [SVG 还原为带分层的 AI](illustrator/svg还原分层AI.md) — 扁平 SVG + 同名 PDF → 可编辑分层 .ai
- [无头脚本自动化速查](illustrator/无头脚本自动化速查.md) — 一条命令零弹窗跑 JSX

## After Effects

- [Figma SVG 导入 AE 分层](after-effects/SVG导入AE分层.md) — 浏览器隔离渲染透明 PNG → 语义拆层 → 裁边居中 → 文本层还原 → 像素/墨量验收

## 边界

不要在这里复制完整页面清单；新增条目后按 [DEVELOPMENT](../DEVELOPMENT.md)「目录架构」的同步规则执行，`docs/_generated/` 由 `tools/repo-kit/generate.py` 重建。
