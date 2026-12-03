# qc/rules · 闸门的机器可读定义

每条闸门（G1、G1.5 … G1.8）在这里有一份 YAML。**阈值只写在这里**，`gate.py` 与 `build.py` 读表执行；`00-standards/` 里的规范文档只负责解释「为什么」。

## 规矩

- 文件名 = 闸门号：`G1.yaml`、`G1.5.yaml`、`G1.5b.yaml`、`G1.6.yaml`、`G1.7.yaml`、`G1.8.yaml`。
- 两级实拍闸：`G1.5`（a，开工线，≥3 张即可动笔）／`G1.5b`（b，出书线，按证据矩阵计数）。
- 每条规则必须写 `rule` / `title` / `standard` / `severity` / `params`，`params` 是脚本真正读的字段。
- 改阈值＝改这里，不许改脚本、不许改规范正文（否则三处不一致）。
- `rejects` 段登记**已知的反例**（真实踩过的错，指向 `qc/errata.yaml` 或 snapshot），用于冒烟回归。
- 新增闸门：先写规则文件，再在 `gate.py` 或 `build.py` 里接一个检查函数，再补一条反向断言进 `system/tests/smoke.sh`。

## 执行

```bash
python system/tools/gate.py 01-evidence/packs/<pack>            # G1 / G1.5 / G1.6
python system/tools/gate.py 01-evidence/packs/<pack> --tier-b   # 追加出书线 G1.5b
python system/renderers/cards/build.py <spec>                   # G1.5 / G1.7 / G1.8
```

每次执行都会往 `qc/runs/<对象>/<时间戳>.json` 写一份结果，这就是「质检留痕」的原始记录。

退出码统一为：`0` = PASS，`10` = 业务 BLOCKED，`2` = 输入或运行错误。测试只把 `10` 且有明确规则结果的情况视为“闸门正常拦截”；traceback、非法 YAML 结构或脚本崩溃不能冒充 BLOCKED。
