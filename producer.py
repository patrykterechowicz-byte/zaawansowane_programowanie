import argparse

import pika


def parse_args():
    parser = argparse.ArgumentParser()
    _ = parser.add_argument("--host", default="127.0.0.1")
    _ = parser.add_argument("--port", default="8081")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    connection = pika.Connection(
        pika.ConnectionParameters(host=args.host, port=int(args.port))
    )
    channel = connection.channel()

    _ = channel.queue_declare("work", durable=True)
    channel.basic_publish(
        exchange="", routing_key="work", body=b"Test message."
    )
    connection.close()
