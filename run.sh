rm -f database.db database.db-journal
python task.py database.db # creates dabase
pkill -f consumer.py
sleep 5

python consumer.py database.db &
python consumer.py database.db &
python consumer.py database.db &
python consumer.py database.db &
python consumer.py database.db &
sleep 5

for n in $(seq 100)
do
    python producer.py database.db
done

python - <<'____HERE'
import sqlite3
from time import sleep
cx = sqlite3.connect("database.db")
while True:
    sleep(10)
    res = dict(cx.execute("SELECT status, COUNT(*) FROM Tasks GROUP BY status").fetchall())
    print(res)
    if res.get("pending", 0) + res.get("in_progress", 0) == 0:
        break
____HERE
pkill -f consumer.py

