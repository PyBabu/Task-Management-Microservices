import pika

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost")
)

channel = connection.channel()

channel.queue_declare(queue="task_queue", durable=True)

message = "New Task Created Successfully!"

channel.basic_publish(
    exchange="",
    routing_key="task_queue",
    body=message
)

print(f"Message Sent: {message}")

connection.close()