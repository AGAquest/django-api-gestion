# API de Tickets de Soporte

API REST para registrar tickets de soporte y seguir su estado. Hecha con Django y Django REST Framework, y desplegada en Render.

- **API en vivo:** https://django-api-gestion.onrender.com/api/tickets/
- **Demo:** [laboratorio de mi portafolio](https://agaquest.github.io/portafolio/#laboratorio), un cliente web conectado a esta API

El servicio se suspende cuando no recibe visitas, así que la primera respuesta puede tardar cerca de un minuto.

## Tecnologías

Python, Django, Django REST Framework, django-cors-headers, WhiteNoise, SQLite y Gunicorn.

## Endpoints

| Método | Ruta | Acción | Respuesta |
|---|---|---|---|
| `GET` | `/api/tickets/` | Lista los tickets, del más nuevo al más antiguo | `200` |
| `POST` | `/api/tickets/` | Crea un ticket | `201` |
| `GET` | `/api/tickets/{id}/` | Muestra un ticket | `200` |
| `PUT` | `/api/tickets/{id}/` | Reemplaza los datos de un ticket | `200` |
| `PATCH` | `/api/tickets/{id}/` | Modifica solo los campos enviados | `200` |
| `DELETE` | `/api/tickets/{id}/` | Elimina un ticket | `204` |

Los datos inválidos responden `400` con el detalle por campo. Un ticket inexistente responde `404`.

## Modelo

| Campo | Tipo | Notas |
|---|---|---|
| `id` | entero | Automático |
| `titulo` | texto | Obligatorio, hasta 150 caracteres |
| `descripcion` | texto | Obligatorio |
| `estado` | opción | `PENDIENTE` (por defecto), `EN_PROCESO` o `RESUELTO` |
| `fecha_creacion` | fecha y hora | Automática |

## Ejemplo

```http
POST /api/tickets/
Content-Type: application/json

{
  "titulo": "No carga el login",
  "descripcion": "Error 500 al ingresar"
}
```

```json
{
  "id": 1,
  "titulo": "No carga el login",
  "descripcion": "Error 500 al ingresar",
  "estado": "PENDIENTE",
  "fecha_creacion": "2026-12-29T18:32:49.708067-06:00"
}
```

Para avanzar el ticket basta con enviar `{"estado": "EN_PROCESO"}` por `PATCH` a `/api/tickets/1/`.

## Instalación local

```bash
git clone https://github.com/AGAquest/django-api-gestion.git
cd django-api-gestion
python -m venv venv
```

Activa el entorno con `venv\Scripts\activate` en Windows o `source venv/bin/activate` en Linux y macOS. Después:

```bash
pip install -r requirements.txt
python manage.py makemigrations tickets
python manage.py migrate
python manage.py runserver
```

La API queda en http://127.0.0.1:8000/api/tickets/, donde también se puede probar desde el navegador.

### Variables de entorno

| Variable | Uso | Valor por defecto |
|---|---|---|
| `SECRET_KEY` | Clave secreta de Django | Clave de desarrollo |
| `DEBUG` | Modo de depuración | `True` |

En producción hay que definir una `SECRET_KEY` propia y `DEBUG=False`.

## Estructura

```
core/       Configuración, rutas y WSGI
tickets/    Modelo, serializador y ViewSet
manage.py
```

`TicketViewSet` hereda de `ModelViewSet` y resuelve el CRUD completo. `DefaultRouter` genera las rutas.

## Alcance

Es un proyecto de demostración. La API es pública, no pide autenticación y guarda los datos en SQLite, por lo que los tickets de la demo pueden reiniciarse.

## Autor

Alejandro González Véliz · [Portafolio](https://agaquest.github.io/portafolio/) · [LinkedIn](https://www.linkedin.com/in/alejandro-gonzalez0713/) · [GitHub](https://github.com/AGAquest)
