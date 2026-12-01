# out · 交付物

这里放**成品**：正 / 侧 / 背 / 斜侧四视图、人像、卡面。不是素材，不放过程稿、参考图、测量图。

```
out/<支系>/head/    <支系>-head-{front,side,back,three-quarter}.png   900×1200
out/<支系>/figure/  <支系>-girl-{front,bust,hero}.jpg
out/<支系>/card/    <序号>-<支系>.png                                   2160×2880
```

规矩：

1. **不许手改。** 卡面由 `python renderers/cards/build.py renderers/cards/specs/<序号>-<支系>.yaml` 生成，路径由 spec 的 `branch` 字段决定；spec 缺 `branch` 直接报错。
2. **进这里之前必须过闸。** 四视图要过 G1.8，成图要过 G1.7（`data/core/checks/*.yaml` 的 `verdict.pass: true`）。
3. **过程稿留在 `assets/figures/{sketch,heads}/`**：可以删了重画的东西不进 `out/`。
4. **改名即破坏引用。** 这里的路径被 README、案例文档、`data/core/figures/` 引用；改名前先 grep。
