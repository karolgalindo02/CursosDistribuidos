import json
import os
import uuid
import pika

RABBIT_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBIT_PORT = int(os.getenv("RABBITMQ_PORT", "5672"))
RABBIT_USER = os.getenv("RABBITMQ_USER", "admin")
RABBIT_PASS = os.getenv("RABBITMQ_PASS", "admin123")
RABBIT_QUEUE = os.getenv("RABBITMQ_QUEUE", "solicitudes_inscripcion")


def publicar_inscripcion(
    curso_id: int,
    codigo_estudiante: str,
    solicitud_id: str | None = None,
) -> str:
    id_limpio = str(uuid.UUID(solicitud_id.strip())) if solicitud_id and solicitud_id.strip() else str(uuid.uuid4())
    codigo_limpio = str(codigo_estudiante).strip()

    if not codigo_limpio:
        raise ValueError("Codigo de estudiante vacio")

    credenciales = pika.PlainCredentials(RABBIT_USER, RABBIT_PASS)
    conexion = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBIT_HOST,
            port=RABBIT_PORT,
            credentials=credenciales,
        )
    )

    try:
        canal = conexion.channel()
        canal.queue_declare(queue=RABBIT_QUEUE, durable=True)
        canal.confirm_delivery()

        solicitud = {
            "id": id_limpio,
            "curso_id": int(curso_id),
            "codigo_estudiante": codigo_limpio,
        }

        canal.basic_publish(
            exchange="",
            routing_key=RABBIT_QUEUE,
            body=json.dumps(solicitud),
            properties=pika.BasicProperties(
                delivery_mode=2,
                content_type="application/json",
            ),
            mandatory=True,
        )
        return id_limpio
    finally:
        conexion.close()


if __name__ == "__main__":
    uuid_manual = input("UUID de solicitud (Enter para generar nuevo): ").strip()
    curso_ingresado = int(input("ID del curso electivo: "))
    codigo_ingresado = input("Codigo del estudiante: ").strip()

    id_enviado = publicar_inscripcion(
        curso_id=curso_ingresado,
        codigo_estudiante=codigo_ingresado,
        solicitud_id=uuid_manual or None,
    )
    print("\nSolicitud de inscripcion enviada correctamente:")
    print(
        json.dumps(
            {
                "id": id_enviado,
                "curso_id": curso_ingresado,
                "codigo_estudiante": codigo_ingresado,
            },
            indent=4,
        )
    )