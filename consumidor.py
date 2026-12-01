import pika
import psycopg2
import json
import uuid

def procesar_inscripcion(canal, metodo, propiedades, cuerpo):
    # Validar estructura y tipos del mensaje recibido
    try:
        solicitud = json.loads(cuerpo)
        solicitud_id = str(uuid.UUID(solicitud["id"]))
        curso_id = int(solicitud["curso_id"])
        codigo_estudiante = str(solicitud["codigo_estudiante"]).strip()

        if not codigo_estudiante:
            raise ValueError("Codigo de estudiante vacio")

    except (ValueError, KeyError, TypeError) as error:
        print("Mensaje invalido:", error)
        canal.basic_reject(delivery_tag=metodo.delivery_tag, requeue=False)
        return

    conexion_db = None

    try:
        conexion_db = psycopg2.connect(
            host="localhost",
            port=5432,
            database="universidad_cursos",
            user="admin",
            password="admin123"
        )
        cursor = conexion_db.cursor()
        print("\nSolicitud recibida:", solicitud)

        # Verificar UUID antes de modificar datos
        cursor.execute("SELECT id FROM inscripciones WHERE id = %s", (solicitud_id,))
        if cursor.fetchone():
            conexion_db.rollback()
            print("Solicitud duplicada (UUID ya registrado). No se procesa nuevamente.")
        else:
            # Bloquear fila del curso durante la transaccion
            cursor.execute(
                "SELECT nombre, cupos_disponibles FROM cursos WHERE id = %s FOR UPDATE",
                (curso_id,)
            )
            curso = cursor.fetchone()

            if curso is None:
                raise ValueError("Curso electivo inexistente")

            nombre_curso, cupos_disponibles = curso

            if cupos_disponibles <= 0:
                raise ValueError(f"Sin cupos disponibles en '{nombre_curso}'")

            # Registrar inscripcion y descontar un cupo
            cursor.execute(
                "INSERT INTO inscripciones (id, curso_id, codigo_estudiante) VALUES (%s, %s, %s)",
                (solicitud_id, curso_id, codigo_estudiante)
            )

            cursor.execute(
                "UPDATE cursos SET cupos_disponibles = cupos_disponibles - 1 WHERE id = %s",
                (curso_id,)
            )

            conexion_db.commit()
            print(f"COMMIT: Inscripcion registrada en '{nombre_curso}' para {codigo_estudiante}")
            print("Cupos restantes:", cupos_disponibles - 1)

    except ValueError as error:
        if conexion_db:
            conexion_db.rollback()
        print("ROLLBACK (Regla de negocio):", error)

    except psycopg2.Error as error:
        if conexion_db:
            conexion_db.rollback()
        print("Error tecnico de base de datos:", error)
        canal.basic_nack(delivery_tag=metodo.delivery_tag, requeue=True)
        canal.stop_consuming()
        return

    finally:
        if conexion_db:
            conexion_db.close()

    # Confirmar el mensaje procesado o rechazado por regla de negocio
    canal.basic_ack(delivery_tag=metodo.delivery_tag)

credenciales = pika.PlainCredentials("admin", "admin123")
conexion = pika.BlockingConnection(
    pika.ConnectionParameters(host="localhost", port=5672, credentials=credenciales)
)
canal = conexion.channel()
canal.queue_declare(queue="solicitudes_inscripcion", durable=True)
canal.basic_qos(prefetch_count=1)
canal.basic_consume(
    queue="solicitudes_inscripcion",
    on_message_callback=procesar_inscripcion,
    auto_ack=False
)

print("Consumidor iniciado. Esperando solicitudes de inscripcion...")
print("Presione Ctrl+C para detenerlo.")

try:
    canal.start_consuming()
except KeyboardInterrupt:
    canal.stop_consuming()
finally:
    conexion.close()
