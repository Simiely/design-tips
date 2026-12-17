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
last_reviewed: 2026-12-17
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
- [程序化动画运动模糊](common/程序化动画运动模糊.md) — 重影叠加让主体发虚；正确=单次绘制+沿速度方向拉伸（Python 旋转压缩还原 / Canvas 离屏精灵仿射矩阵）
- [视频导出尺寸与透明坑](common/视频导出尺寸与透明坑.md) — imageio 宏块静默改尺寸、H.264 假 alpha；可靠路线=ffmpeg rawvideo 管道直写 + 透明用 VP9 WebM
- [跨端确定性随机](common/跨端确定性随机.md) — mulberry32 与整数哈希噪声 JS↔Python 逐位移植；随机数消耗顺序即协议，两端同种子同结果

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
