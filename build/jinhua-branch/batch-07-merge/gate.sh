#!/bin/zsh
# 第七批合并复验：直接读取正式 quota-records，所有照片门禁显式传机器审计表。
# 全支系没有冻结问题计划；不得把新娘试点 questions.frozen.yaml 挪来使用。
set -u
batch="${0:A:h}"
root="$(git rev-parse --show-toplevel)"
cd "$root" || exit 2
records="01-evidence/jianchuan-jinhua-branch/quota-records"
log="01-evidence/jianchuan-jinhua-branch/search-log.csv"
d="$(git rev-parse --path-format=absolute --git-path jinhua-intake-v290/tool/skills/dali-costume-evidence-intake/scripts)"
{
echo "## check_records (formal 01-evidence)"
python3 "$d/check_records.py" "$records" --csv "$batch/records-check.csv"
printf 'exit=%s\n' "$?"
for tool in check_image_audit check_photo_quota check_package check_professional_gate; do
  printf '\n## %s\n' "$tool"
  case "$tool" in
    check_image_audit) args=(--strict);;
    check_photo_quota) args=(--matrix --professional --audit "$batch/batch07m.audit.csv");;
    check_package) args=(--professional --audit "$batch/batch07m.audit.csv");;
    check_professional_gate) args=(--search-log "$log" --out "$batch/gates/batch07m.professional-gate.md");;
  esac
  python3 "$d/$tool.py" --records "$records" --branch jianchuan-jinhua --audit "$batch/batch07m.audit.csv" "${args[@]}"
  printf 'exit=%s\n' "$?"
done
printf '\n## check_core_evidence\n'
python3 "$d/check_core_evidence.py" --records "$records" --branch jianchuan-jinhua \
  --audit "$batch/batch07m.audit.csv" --out "$batch/gates/batch07m.core-evidence.md"
printf 'exit=%s\n' "$?"
} > "$batch/gates/batch07m.gates.txt" 2>&1
echo "saved $batch/gates/batch07m.gates.txt"
