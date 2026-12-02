# Sistema Distribuido de Cursos Electivos
![Spongebob thinking](https://tenor.com/view/spongebob-spongebob-squarepants-think-thinking-hmm-gif-11570469479394618754.gif)

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.0+-black?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/RabbitMQ-4.0-FF6600?style=for-the-badge&logo=rabbitmq&logoColor=white" alt="RabbitMQ">
  <img src="https://img.shields.io/badge/PostgreSQL-17-316192?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
</p>

## ★ Objetivo Estratégico ★
Implementar una arquitectura de procesamiento transaccional distribuido para la gestión e inscripción de cursos electivos universitarios, integrando una interfaz web en **Flask**, mensajería asíncrona durable mediante **RabbitMQ** y persistencia transaccional ACID con bloqueo pesimista (`FOR UPDATE`) e idempotencia (`UUID`) en **PostgreSQL**, todo orquestado sobre contenedores **Docker**.

---

## Estructuración 🔧

Para ofrecer modularidad y mantener separados los scripts de mensajería, infraestructura y capa web, se definió la siguiente estructura de proyecto:

```text
CursosDistribuidos/
|-- .venv/
|-- static/
|   |-- css/
|   |-- images/
|-- templates/
|   |-- cursos.html
|   |-- index.html
|   |-- insertar_inscripcion.html
|   |-- layout.html
|-- consumidor.py
|-- docker-compose.yml
|-- init.sql
|-- main.py
|-- productor.py
|-- README.md
|-- requirements.txt
```

### Modelo Relacional en PostgreSQL (`init.sql`)
* **`cursos`**: Almacena el catálogo de materias electivas (`id`, `nombre`, `docente`, `horario`, `cupos_disponibles` con restricción `CHECK >= 0`).
* **`inscripciones`**: Registra las matrículas confirmadas (`id` como `UUID` primario para garantizar idempotencia, `curso_id` como llave foránea, `codigo_estudiante` y `fecha_registro`).

---
## Construido con 🛠️

Herramientas y librerías utilizadas dentro del proyecto:

* **Python 3.11+**: Lenguaje base de programación para el backend web, productor y consumidor.
* **Flask**: Framework web ligero para la gestión de vistas, rutas y formularios de inscripción.
* **RabbitMQ 4**: Middleware de mensajería asíncrona con colas durables (`solicitudes_inscripcion`) y confirmaciones manuales (`ACK` / `NACK`).
* **PostgreSQL 17**: Motor de base de datos relacional encargado de la persistencia transaccional (`COMMIT` / `ROLLBACK` y `SELECT ... FOR UPDATE`).
* **Pika**: Librería cliente de protocolo AMQP para conectar Python con RabbitMQ.
* **Psycopg2-binary**: Adaptador transaccional de PostgreSQL para Python.
* **Docker & Docker Compose**: Contenerización y orquestación de los servicios de base de datos y mensajería.
* **Bootstrap 5 & CSS**: Diseño responsivo de la interfaz gráfica.

---

## Funcionamiento 👾

### 1. Catálogo de Cursos Disponibles y Envío de Solicitud a RabbitMQ
Visualización en tiempo real de los cupos disponibles por curso y notificación de envío de la solicitud con identificador único `UUID` hacia la cola durable `solicitudes_inscripcion`.

![Catálogo de Cursos Electivos](static/images/vista_cursos.png)

### 2. Formulario de Inscripción y Validación de Disponibilidad
Selección de curso electivo con validación dinámica de cupos antes y después del procesamiento transaccional en PostgreSQL.

![Formulario de Inscripción](static/images/vista_inscripcion.png)
