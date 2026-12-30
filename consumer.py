import argparse
import logging
import threading
import time
from random import random

import pika
from pika.adapters.thread_safe_connection import Channel

logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser()
    _ = parser.add_argument("--host", default="127.0.0.1")
    _ = parser.add_argument("--port", default="8081")
    _ = parser.add_argument("--debug", default=False, action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    connection = pika.Connection(
        pika.ConnectionParameters(
            host=args.host,
            port=int(args.port),
        )
    )

    channel = connection.channel()
    channel.basic_qos(prefetch_count=1)
    _ = channel.queue_declare("work", durable=True)

    def on_message(ch: Channel, method_frame, properties, body):
        print(method_frame, properties, body)
        try:
            if args.debug:
                time.sleep(random() * 2.0 + 0.5)
            else:
                time.sleep(30)
        except Exception:
            ch.basic_nack(method_frame.delivery_tag)
        else:
            ch.basic_ack(method_frame.delivery_tag)

    channel.basic_consume("work", on_message)

    try:
        # The IOLoop already runs in the background; block until interrupted.
        threading.Event().wait()
    except KeyboardInterrupt:
        connection.close()
