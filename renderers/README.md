# renderers

每个子目录 = 一种「组装器」，只读 `data/` 与 `assets/`，只写 `data/outputs/`。

| 目录 | 职责 | 状态 |
|---|---|---|
| base-gen | subject + style → master/alpha/变体 | 规划 |
| compositor | base + layout → 成图（PIL） | 规划 |
| html-cards | 图文卡（现有六卡模板迁移） | 待迁移 |
| html-plates | 图版/对照页（书与长图共用） | 规划 |
| html-look | 交互式看板（网页浏览支系） | 规划 |
| print-pdf | 印刷 PDF（CMYK 打样链路） | 规划 |
| social-export | 平台规格导出（尺寸/命名/文案） | 规划 |
| video-storyboard | base → 分镜表 / 运镜脚本 | 规划 |
| motion | 动画（甩帕、转身、层序展开） | 规划 |
| common | 坐标换算、裁切安全区、字体度量 | 规划 |

铁律：组装器不得改形制、不得重画、不得改风格；只裁切、摆放、压字。
