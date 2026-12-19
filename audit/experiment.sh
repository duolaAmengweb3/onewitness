set -eu
test ! -e state.db
echo "ow$(date +%s)" > tag
for role in author worker auditor editor repair newcomer; do python3 engine.py "$role" "$(cat tag)"; done
python3 review.py --live
