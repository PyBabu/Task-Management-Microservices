import pika

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost")
)

channel = connection.channel()

channel.queue_declare(queue="task_queue", durable=True)


def callback(ch, method, properties, body):
    message = body.decode()

    print("Notification Service Received:")
    print(message)

    ch.basic_ack(delivery_tag=method.delivery_tag)


channel.basic_consume(
    queue="task_queue",
    on_message_callback=callback
)

print("Notification Service Started...")
print("Waiting for task notifications...")

channel.start_consuming()