# tests

- `smoke.sh`：跑 validate，并回归 gate/build 的 PASS、BLOCKED、输入错误三种退出契约。
- `golden/`：金标样本（已知正确的最小数据集），改 schema 或校验脚本后必须仍通过。
