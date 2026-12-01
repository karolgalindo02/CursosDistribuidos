import pika
import json
import uuid

credenciales = pika.PlainCredentials("admin", "admin123")

conexion = pika.BlockingConnection(
    pika.ConnectionParameters(
        host="localhost",
        port=5672,
        credentials=credenciales
    )
)

canal = conexion.channel()
canal.queue_declare(queue="solicitudes_inscripcion", durable=True)
canal.confirm_delivery()

uuid_manual = input("UUID de solicitud (Enter para generar nuevo): ").strip()
solicitud_id = str(uuid.UUID(uuid_manual)) if uuid_manual else str(uuid.uuid4())

solicitud = {
    "id": solicitud_id,
    "curso_id": int(input("ID del curso electivo: ")),
    "codigo_estudiante": input("Codigo del estudiante: ").strip()
}

canal.basic_publish(
    exchange="",
    routing_key="solicitudes_inscripcion",
    body=json.dumps(solicitud),
    properties=pika.BasicProperties(
        delivery_mode=2,
        content_type="application/json"
    ),
    mandatory=True
)

print("\nSolicitud de inscripcion enviada correctamente:")
print(json.dumps(solicitud, indent=4))

conexion.close()
