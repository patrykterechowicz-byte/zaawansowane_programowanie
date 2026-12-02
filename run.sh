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

pkill -f consumer.py
python - <<'____HERE'
import sqlite3
from time import sleep
cx = sqlite3.connect("database.db")
while True:
    sleep(10)
    res = cx.execute("SELECT * FROM Tasks WHERE status=done").fetchall()

____HERE

