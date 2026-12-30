QUEUE_URL="http://127.0.0.1:8080/api/queues/%2F/work"
HEALTH_URL="http://127.0.0.1:8080/api/whoami"

docker compose up -d

# ready + unack
count_messages() {
    curl -s -u guest:guest "$QUEUE_URL" | jq -r '.messages'
}

ready() {
    curl -s -u guest:guest "$HEALTH_URL" | jq -r '.name'
}

# let docker wait
until [ "$(ready)" = "guest" ]
do
    echo '...Waiting for docker'
    sleep 5
done
echo 'running consumers'

python consumer.py --debug &
python consumer.py --debug &
python consumer.py --debug &
python consumer.py --debug &
python consumer.py --debug &
sleep 5

echo 'running producers'
for n in $(seq 100)
do
    python producer.py
done

echo 'waiting for job to be done'
# wait for rabbitmq to update queue stats
sleep 30

until [ "$(count_messages)" = "0" ]
do
    sleep 6
done

pkill -f "producer.py"
pkill -f "consumer.py"
docker compose down
