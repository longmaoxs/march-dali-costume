#!/usr/bin/env python3
"""预算闸门：执行一条命令，硬截断输出，防止单次回显击穿上下文。

用法:
  python3 scripts/budget_guard.py --max-bytes 6000 -- <command> [args...]
  python3 scripts/budget_guard.py --max-bytes 6000 --shell 'grep -c ... file'

超过上限只保留前 max-bytes 字节，并在末尾注明截断。
空白机器人跑检索、校验、读文件时，所有 shell 命令都应经它包裹。
"""
import argparse
import subprocess
import sys


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-bytes", type=int, default=6000)
    ap.add_argument("--shell", default=None, help="用 shell 执行一整条命令")
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    a = ap.parse_args()

    if a.shell:
        argv = ["/bin/sh", "-c", a.shell]
    else:
        cmd = a.cmd
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        if not cmd:
            sys.exit("用法: budget_guard.py --max-bytes 6000 -- <command> ...")
        argv = cmd

    p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout
    if len(out) > a.max_bytes:
        sys.stdout.buffer.write(out[: a.max_bytes])
        sys.stdout.buffer.write(
            f"\n...[budget_guard: 原始输出 {len(out)} 字节，已截断到 {a.max_bytes}]\n".encode()
        )
    else:
        sys.stdout.buffer.write(out)
    sys.exit(p.returncode)


if __name__ == "__main__":
    main()
