# Service Catalog

[![Coverage](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/valencorrea/96513e05dd3fd7cfb31e0d6f8aa79423/raw/service-catalog-coverage.json)](https://github.com/bazaar-fiuba-2026/service-catalog/actions)

## Tabla de contenidos
- [Introducción](#introducción)
- [Pre-requisitos](#pre-requisitos)
- [Como correr el proyecto](#como-correr-el-proyecto)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Decisiones de diseño y detalles de implementación](#decisiones-de-diseño-y-detalles-de-implementación)

---

## Introducción

Service Catalog es un microservicio backend para una plataforma de eCommerce. Se diseñó como una API REST encargada de manejar el ciclo de vida de productos: creación, consulta, actualización y eliminación.

---

## Pre-requisitos

- Docker Engine 26+
- Docker Compose Plugin v2+
- Python 3.11+
- FastAPI: 0.104.1
- Uvicorn: 0.24.0
- Pydantic: 2.5.0
- Psycopg2-binary: 2.9.9
- PostgreSQL: 15
- Pytest: 7.4.3
- Pytest-mock: 3.12.0
- Httpx: 0.25.0
- Ruff: 0.11.2
- Loguru: 0.7.2

Las dependencias se encuentran en el archivo `requirements.txt`.

---

## API Reference

### Base URL

```
http://localhost:8080
```

---

### Productos

#### Crear producto

```
POST /products
```

**Request body**

```json
{
  "sellerId": 1,
  "title": "Zapatillas Nike Air Max",
  "description": "Zapatillas deportivas talle 42",
  "price": 149.99
}
```

| Campo         | Tipo    | Requerido | Descripción                                        |
|---------------|---------|-----------|----------------------------------------------------|
| `sellerId`    | integer | si        | ID del vendedor. Debe ser mayor a 0                |
| `title`       | string  | si        | Nombre del producto. No puede estar vacío          |
| `description` | string  | si        | Descripción del producto. No puede estar vacía     |
| `price`       | float   | si        | Precio del producto. Debe ser mayor a 0            |

**Response `201 Created`**

```json
{
  "data": {
    "id": 1,
    "sellerId": 1,
    "title": "Zapatillas Nike Air Max",
    "description": "Zapatillas deportivas talle 42",
    "price": 149.99,
    "createdAt": "2024-01-01T00:00:00",
    "updatedAt": "2024-01-01T00:00:00"
  }
}
```

**Errores**

| Status | Descripción                                                              |
|--------|--------------------------------------------------------------------------|
| `400`  | `price` <= 0, `title` vacío, `description` vacía, `sellerId` <= 0       |

---

#### Obtener todos los productos

```
GET /products
```

**Response `200 OK`**

```json
{
  "data": [
    {
      "id": 1,
      "sellerId": 1,
      "title": "Zapatillas Nike Air Max",
      "description": "Zapatillas deportivas talle 42",
      "price": 149.99,
      "createdAt": "2024-01-01T00:00:00",
      "updatedAt": "2024-01-01T00:00:00"
    },
    {
      "id": 2,
      "sellerId": 2,
      "title": "Remera Adidas",
      "description": "Remera deportiva talle M",
      "price": 39.99,
      "createdAt": "2024-01-02T00:00:00",
      "updatedAt": "2024-01-02T00:00:00"
    }
  ]
}
```

Retorna una lista vacía `{ "data": [] }` si no hay productos.

---

#### Obtener producto por ID

```
GET /products/{id}
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Response `200 OK`**

```json
{
  "data": {
    "id": 1,
    "sellerId": 1,
    "title": "Zapatillas Nike Air Max",
    "description": "Zapatillas deportivas talle 42",
    "price": 149.99,
    "createdAt": "2024-01-01T00:00:00",
    "updatedAt": "2024-01-01T00:00:00"
  }
}
```

**Errores**

| Status | Descripción                          |
|--------|--------------------------------------|
| `404`  | No existe un producto con ese ID     |

---

#### Actualizar producto

```
PUT /products/{id}
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Request body**

```json
{
  "title": "Zapatillas Nike Air Max 2024",
  "description": "Edición actualizada talle 42",
  "price": 169.99
}
```

| Campo         | Tipo   | Requerido | Descripción                                       |
|---------------|--------|-----------|---------------------------------------------------|
| `title`       | string | si        | Nuevo nombre del producto. No puede estar vacío   |
| `description` | string | si        | Nueva descripción. No puede estar vacía           |
| `price`       | float  | si        | Nuevo precio. Debe ser mayor a 0                  |

**Response `200 OK`**

```json
{
  "data": {
    "id": 1,
    "sellerId": 1,
    "title": "Zapatillas Nike Air Max 2024",
    "description": "Edición actualizada talle 42",
    "price": 169.99,
    "createdAt": "2024-01-01T00:00:00",
    "updatedAt": "2024-01-03T00:00:00"
  }
}
```

**Errores**

| Status | Descripción                                               |
|--------|-----------------------------------------------------------|
| `400`  | `price` <= 0, `title` vacío o `description` vacía        |
| `404`  | No existe un producto con ese ID                          |

---

#### Eliminar producto

```
DELETE /products/{id}
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Response `204 No Content`**

Sin cuerpo de respuesta.

**Errores**

| Status | Descripción                          |
|--------|--------------------------------------|
| `404`  | No existe un producto con ese ID     |

---

### Formato de errores

Los errores siguen el formato RFC 7807:

```json
{
  "type": "about:blank",
  "title": "Not Found",
  "status": 404,
  "detail": "Product with id 99 not found"
}
```

---

## Como correr el proyecto

Copiá el archivo de ejemplo y completá las variables de entorno:

```bash
cp .env-example .env
```

### Levantar la aplicación

```bash
make up
```

Esto construye la imagen y levanta la app junto con la base de datos PostgreSQL. La API queda disponible en `http://localhost:8080`.

### Detener la aplicación

```bash
make down
```

### Formatear el código

```bash
make format
```

### Verificar formato sin modificar archivos

```bash
make format-check
```

---

## Testing

User guide de la biblioteca utilizada para testear [aquí](https://docs.pytest.org/en/stable/).

### CI/CD

El proyecto incluye un workflow de GitHub Actions que ejecuta los tests ante cada push o pull request hacia `main` o `developt`.

---


## Decisiones de diseño y detalles de implementación

### Middleware para errores

Se diseñó un middleware de errores siguiendo el formato RFC 7807. Las excepciones actuales incluyen `BadRequest` y `NotFound`, y pueden extenderse fácilmente agregando nuevas dentro de `errors_middleware/exceptions`.

### Arquitectura

El proyecto sigue una arquitectura de _package by layer_, con capas estrictamente separadas de controller, service y repositorio.

### DTOs

Se mantiene una separación explícita de los DTOs de cada capa, diferenciando los modelos de entrada (request), salida (response) y dominio (service model). Cada clase de salida incluye un mapper estático `from_()` para construirse desde el modelo de dominio.

### Git

Se trabaja mediante el flujo de _Git Flow_, partiendo desde `develop` y mergeando las ramas feature hacia ella mediante pull requests. Para releases se mergea hacia `main`.
