#!/usr/bin/env bash
# Демонстрация работы recipe-cli. Запускать из корня проекта.
set -u

export PYTHONPATH="src${PYTHONPATH:+:$PYTHONPATH}"
INPUT="data/input.txt"
OUT="data/output.txt"
LOG="data/app.log"

hr() { printf '%s\n' "------------------------------------------------------------"; }

echo "=== 0. Справка ==="
hr
python main.py --help
echo

echo "=== 1. process: нарезка + маринад + нагрев, verbose ==="
hr
python main.py -i "$INPUT" -o "$OUT" --mode process -v \
  --thickness 2.5 --sauce "соевый соус" --temperature 180
echo "Код возврата: $?"
echo "--- output.txt ---"
cat "$OUT"
echo

echo "=== 2. analyze ==="
hr
python main.py -i "$INPUT" --mode analyze --thickness 10 --sauce "оливковое масло"
echo "Код возврата: $?"
echo

echo "=== 3. stats ==="
hr
python main.py -i "$INPUT" --mode stats
echo "Код возврата: $?"
echo

echo "=== 4. Без фильтров (warning, без изменений) ==="
hr
python main.py -i "$INPUT" -o "$OUT" --mode process
echo "Код возврата: $?"
echo

echo "=== 5. Нет входного файла → код 1 ==="
hr
python main.py -i "data/missing.txt"
echo "Код возврата: $?"
echo

echo "=== 6. Путь — папка → код 1 ==="
hr
python main.py -i "data/"
echo "Код возврата: $?"
echo

echo "=== 7. Пустой файл → предупреждение, код 0 ==="
hr
: > data/empty.txt
python main.py -i data/empty.txt --mode stats
echo "Код возврата: $?"
echo

echo "=== 8. Нет прав на запись → код 2 (Linux/macOS) ==="
hr
if [ "$(uname)" = "Linux" ] || [ "$(uname)" = "Darwin" ]; then
  python main.py -i "$INPUT" -o /root/out.txt --mode process
  echo "Код возврата: $?"
else
  echo "Пропущено (не Linux/macOS)"
fi
echo

echo "=== 9. Содержимое журнала data/app.log ==="
hr
cat "$LOG"