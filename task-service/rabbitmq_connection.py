import pika

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost")
)

channel = connection.channel()

channel.queue_declare(
    queue="task_queue",
    durable=True
)

print("RabbitMQ Connected Successfully!")
print("Task Queue Created Successfully!")