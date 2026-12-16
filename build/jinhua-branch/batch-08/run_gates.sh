#!/bin/zsh
set -u
batch="${0:A:h}"
root="$(git rev-parse --show-toplevel)"
cd "$root" || exit 2
ledger="01-evidence/jianchuan-jinhua-branch"
records="$ledger/quota-records"
d="$(git rev-parse --path-format=absolute --git-path jinhua-intake-v290/tool/skills/dali-costume-evidence-intake/scripts)"
{
echo "## check_records"
python3 "$d/check_records.py" "$records" --csv "$batch/logs/records-check.csv"
printf 'exit=%s\n' "$?"
for tool in check_image_audit check_photo_quota check_package check_professional_gate; do
  printf '\n## %s\n' "$tool"
  case "$tool" in
    check_image_audit) args=(--strict);;
    check_photo_quota) args=(--matrix --professional --audit "$batch/../batch-07-merge/batch07m.audit.csv");;
    check_package) args=(--professional --audit "$batch/../batch-07-merge/batch07m.audit.csv");;
    check_professional_gate) args=(--questions "$ledger/acceptance-batch08/questions.frozen.yaml" --answers "$ledger/acceptance-batch08/answers.yaml" --search-log "$ledger/search-log.csv" --out "$batch/gates/professional-gate.md");;
  esac
  python3 "$d/$tool.py" --records "$records" --branch jianchuan-jinhua --audit "$batch/../batch-07-merge/batch07m.audit.csv" "${args[@]}"
  printf 'exit=%s\n' "$?"
done
printf '\n## check_core_evidence\n'
python3 "$d/check_core_evidence.py" --records "$records" --branch jianchuan-jinhua \
  --audit "$batch/../batch-07-merge/batch07m.audit.csv" --out "$batch/gates/core-evidence.md"
printf 'exit=%s\n' "$?"
} > "$batch/gates/gates.txt" 2>&1
echo "saved $batch/gates/gates.txt"
