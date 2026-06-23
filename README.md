# Service Catalog

[![Coverage](https://img.shields.io/endpoint?url=https://gist.githubusercontent.com/valencorrea/48aa72bc1e9a1d59a0da4d7f86f80fb9/raw/service-catalog-coverage.json)](https://github.com/bazaar-fiuba-2026/service-catalog/actions)

## Tabla de contenidos
- [Introducción](#introducción)
- [Pre-requisitos](#pre-requisitos)
- [Como correr el proyecto](#como-correr-el-proyecto)
- [API Reference](#api-reference)
  - [Productos](#productos)
    - [Crear producto](#crear-producto)
    - [Obtener productos](#obtener-productos)
    - [Ordenamiento del catálogo](#ordenamiento-del-catálogo)
    - [Recomendaciones por categoría](#recomendaciones-por-categoría)
    - [Obtener producto por ID](#obtener-producto-por-id)
    - [Historial de cambios de un producto](#historial-de-cambios-de-un-producto)
    - [Actualizar producto](#actualizar-producto)
    - [Habilitar o deshabilitar producto (vendedor)](#habilitar-o-deshabilitar-producto-vendedor)
    - [Habilitar o deshabilitar producto (administración)](#habilitar-o-deshabilitar-producto-administración)
    - [Subir imágenes adicionales (archivos)](#subir-imágenes-adicionales-archivos)
    - [Eliminar imagen](#eliminar-imagen)
    - [Reordenar imágenes del producto](#reordenar-imágenes-del-producto)
    - [Eliminar producto](#eliminar-producto)
  - [Categorías](#categorías)
    - [Listar categorías](#listar-categorías)
    - [Crear categoría](#crear-categoría)
    - [Eliminar categoría](#eliminar-categoría)
  - [Stock](#stock)
    - [Obtener stock de un producto](#obtener-stock-de-un-producto)
    - [Ajustar stock de un producto](#ajustar-stock-de-un-producto)
    - [Eliminar stock de un producto](#eliminar-stock-de-un-producto)
  - [Formato de errores](#formato-de-errores)
- [Testing](#testing)
- [Diagramas](#diagramas)
- [Decisiones de diseño y detalles de implementación](#decisiones-de-diseño-y-detalles-de-implementación)
- [Monitoreo con Datadog](#monitoreo-con-datadog)

---

## Introducción

Service Catalog es un microservicio backend para una plataforma de eCommerce. Se diseñó como una API REST encargada de manejar el ciclo de vida de productos: creación, consulta, actualización y eliminación. También gestiona categorías de productos y el stock por producto, y ofrece un endpoint de **recomendaciones por categoría** pensado para integrarse con un historial de productos vistos (lista de IDs provista por otro servicio o el BFF).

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
  "seller_id": "seller-abc",
  "title": "iPhone 15",
  "description": "Smartphone Apple último modelo",
  "price": 999.00,
  "category_id": 2,
  "stock": 50
}
```

| Campo         | Tipo    | Requerido | Descripción                                                        |
|---------------|---------|-----------|--------------------------------------------------------------------|
| `seller_id`    | string  | sí        | ID del vendedor. No puede estar vacío. No acepta enteros ni booleanos |
| `title`       | string  | sí        | Nombre del producto. No puede estar vacío                          |
| `description` | string  | sí        | Descripción del producto. No puede estar vacía                     |
| `price`       | float   | sí        | Precio del producto. Debe ser mayor a 0. Se redondea hacia arriba  |
| `category_id` | integer | no        | ID de la categoría. Si se omite, se asigna la categoría "Otros"    |
| `stock`       | integer | sí        | Cantidad inicial en stock. Debe ser > 0 (entero positivo)          |

**Response `201 Created`**

```json
{
  "data": {
    "id": 1,
    "seller_id": "seller-abc",
    "title": "iPhone 15",
    "description": "Smartphone Apple último modelo",
    "price": 999.00,
    "images": [],
    "category": {
      "id": 2,
      "name": "Electrónica"
    },
    "stock": 50,
    "seller_enabled": true,
    "admin_enabled": true,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
}
```

> Los campos `seller_enabled` y `admin_enabled` se establecen en `true` automáticamente al crear un producto. En base de datos la columna del vendedor sigue llamándose `enabled` (`p.enabled`); en la API se expone como `seller_enabled` para distinguirla de `admin_enabled`.

> Las imágenes se cargan con `PATCH /products/{id}/image` (multipart). Cada imagen tiene un `display_order` (`0` = portada del catálogo). No se puede borrar la única imagen del producto ni la imagen en posición `0` sin reordenar antes. El orden se cambia con `PATCH /products/{id}/images/reorder` (JSON). La variable de entorno `MAX_PRODUCT_IMAGES` (por defecto `5`) limita el número total de imágenes por producto.

**Errores**

| Status | Descripción                                                                          |
|--------|--------------------------------------------------------------------------------------|
| `400`  | `price` ≤ 0, `title` vacío, `description` vacía, `seller_id` vacío, `stock` ≤ 0      |
| `400`  | `category_id` no existe                                                              |

---

#### Obtener productos

```
GET /products
```

Soporta filtros opcionales mediante query params. Por defecto (sin `seller_id`) el listado es el **catálogo público**: solo productos visibles (`seller_enabled` y `admin_enabled` en `true`), ordenados por fecha de creación (más recientes primero) salvo que se indique otro criterio con `order_by_field` y `order_by_direction` (ver [Ordenamiento del catálogo](#ordenamiento-del-catálogo)).

**Query params**

| Param                 | Tipo    | Default      | Descripción                                                                                     |
|-----------------------|---------|--------------|-------------------------------------------------------------------------------------------------|
| `search`              | string  | —            | Búsqueda por palabra clave en título o descripción (case-insensitive, búsqueda parcial)         |
| `category_id`         | integer | —            | Filtra por categoría                                                                            |
| `seller_id`           | string  | —            | Filtra por vendedor                                                                             |
| `in_stock`            | boolean | `true`       | Si es `true`, devuelve solo productos con stock > 0. Por defecto excluye agotados               |
| `page`                | integer | `1`          | Número de página (≥ 1)                                                                          |
| `page_size`           | integer | `20`         | Productos por página (1–100)                                                                    |
| `ids`                 | string  | —            | Lista de IDs separados por coma (ej: `1,2,3`). Ignora los demás filtros salvo paginación       |
| `min_price`           | float   | —            | Si se envía, solo productos con `price >= min_price` (≥ 0).                                     |
| `max_price`           | float   | —            | Si se envía, solo productos con `price <= max_price` (> 0).                                     |
| `order_by_field`      | string  | `created_at` | Campo de orden: `created_at` o `price`                                                          |
| `order_by_direction`  | string  | `DESC`       | Dirección: `ASC` o `DESC` (mayúsculas). Junto con `price`: más baratos primero (`ASC`) o más caros primero (`DESC`) |
| `catalog_visibility` | boolean | —            | Ver tabla de visibilidad debajo                                                                 |

**Visibilidad en el listado (`catalog_visibility`)**

Un producto es **visible en el catálogo público** solo si `seller_enabled` y `admin_enabled` son ambos `true` (en SQL: `p.enabled AND p.admin_enabled`).

| `seller_id` | `catalog_visibility` en query | Comportamiento |
|-------------|------------------------------|----------------|
| No enviado  | omitido o `true`             | Solo productos visibles en catálogo (`seller_enabled` y `admin_enabled`). |
| No enviado  | `false`                      | Solo productos que **no** son visibles en catálogo (al menos uno de los dos flags en `false`). |
| Enviado     | omitido                      | **Todos** los productos de ese vendedor (habilitados y deshabilitados a nivel catálogo). Útil para el panel del vendedor. |
| Enviado     | `true`                       | Solo los visibles en catálogo para ese vendedor. |
| Enviado     | `false`                      | Solo los que no son visibles en catálogo para ese vendedor. |

> **Nota:** Los parámetros `search`, `category_id`, `seller_id`, `min_price`, `max_price` e `in_stock` se combinan con `AND`. El parámetro `ids` tiene prioridad y anula `search`, `category_id`, `seller_id`, `min_price`, `max_price` e `in_stock`. Las reglas de `catalog_visibility` arriba se aplican igualmente cuando se usa `ids` (el filtro de visibilidad sigue activo salvo el caso *seller_id + catalog_visibility omitido*).

**Response `200 OK`**

```json
{
  "data": [
    {
      "id": 1,
      "seller_id": "seller-abc",
      "title": "iPhone 15",
      "description": "Smartphone Apple último modelo",
      "price": 999.00,
      "images": [
        {
          "id": 1,
          "url": "https://example.com/iphone15.jpg",
          "display_order": 0
        }
      ],
      "category": {
        "id": 2,
        "name": "Electrónica"
      },
      "stock": 50,
      "seller_enabled": true,
      "admin_enabled": true,
      "created_at": "2024-01-01T00:00:00",
      "updated_at": "2024-01-01T00:00:00"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total": 87,
    "total_pages": 5
  },
  "order_by": {
    "field": "created_at",
    "direction": "DESC"
  }
}
```

Si no hay productos que coincidan, `data` es `[]` y `pagination.total` es `0`.

La respuesta siempre incluye `order_by`, reflejando el criterio aplicado a esa respuesta (valores por defecto o los enviados en query).

**Errores (ordenamiento y precio)**

| Status | Descripción                                                                 |
|--------|-------------------------------------------------------------------------------|
| `400`  | `order_by_field` no es `created_at` ni `price`, o `order_by_direction` no es `ASC` ni `DESC` |
| `400`  | `min_price` mayor que `max_price` cuando ambos están presentes                |
| `400`  | `min_price` negativo o `max_price` menor o igual a 0 (query params fuera de rango; mismo formato RFC 7807 que el resto de errores de validación) |

---

#### Ordenamiento del catálogo

El listado `GET /products` ordena **toda la consulta filtrada** antes de paginar. Los query params planos `order_by_field` y `order_by_direction` evitan la notación con corchetes (`order_by[field]`, etc.), habitual en otros frameworks pero menos cómoda en clientes HTTP.

| Objetivo                         | Ejemplo de query |
|----------------------------------|------------------|
| Más recientes primero (default)  | `GET /products` o `order_by_field=created_at&order_by_direction=DESC` |
| Más antiguos primero             | `order_by_field=created_at&order_by_direction=ASC` |
| Más baratos primero              | `order_by_field=price&order_by_direction=ASC` |
| Más caros primero                | `order_by_field=price&order_by_direction=DESC` |
| Mismo criterio con filtros       | `GET /products?category_id=2&order_by_field=price&order_by_direction=ASC` |
| Solo precio ≥ X                  | `GET /products?min_price=100` |
| Solo precio ≤ Y                  | `GET /products?max_price=500` |
| Rango cerrado                    | `GET /products?min_price=10&max_price=99.99` |

Los valores de dirección deben enviarse en **mayúsculas** (`ASC`, `DESC`).

---

#### Recomendaciones por categoría

```
GET /products/recommendations
```

Devuelve productos del **catálogo público** (misma regla que `GET /products`: `seller_enabled` y `admin_enabled` en `true`) cuya categoría coincide con al menos una de las categorías de los productos indicados en `ids`. Sirve para armar una sección tipo “te puede interesar” en la home u otra pantalla, usando como semilla los IDs que ya consultó el usuario (por ejemplo recibidos desde otro microservicio).

**Query params**

| Param   | Tipo    | Default | Descripción |
|---------|---------|---------|-------------|
| `ids`   | string  | — (obligatorio) | IDs de productos separados por coma, sin espacios obligatorios (`1,2,3` o `1%2C2%2C3` en URL). Al menos un ID entero válido. |
| `limit` | integer | `10`    | Cantidad máxima de productos en la respuesta (entre `1` y `50`). |

**Comportamiento**

- Se obtienen las **categorías distintas** (`category_id`) de los productos listados en `ids` que existan en base y tengan categoría asignada (`category_id` no nulo). Los productos sin categoría explícita en la semilla no aportan categoría (en la práctica suelen estar en “Otros” solo si así figura en la fila).
- La respuesta incluye **todos** los productos visibles en catálogo que pertenezcan a **cualquiera** de esas categorías, **incluidos** los que aparecen en `ids` si cumplen visibilidad y categoría.
- Orden: **`created_at` descendente** (más recientes primero), hasta `limit`.
- Si ningún ID existe, o ninguno aporta categoría, `recommendations` es `[]`.

> **Nota:** Este endpoint está registrado como `GET /products/recommendations` (ruta estática **antes** de `GET /products/{id}`) para que `{id}` no interprete la palabra `recommendations` como un número.

**Response `200 OK`**

```json
{
  "data": {
    "recommendations": [
      {
        "id": 3,
        "seller_id": "seller-abc",
        "title": "Auriculares",
        "description": "Bluetooth 5.0",
        "price": 49.99,
        "images": [],
        "category": {
          "id": 2,
          "name": "Electrónica"
        },
        "stock": 10,
        "seller_enabled": true,
        "admin_enabled": true,
        "created_at": "2024-01-15T12:00:00",
        "updated_at": "2024-01-15T12:00:00"
      }
    ]
  }
}
```

Cada elemento de `recommendations` usa el mismo esquema que un ítem de `GET /products` (incluye `images`, `stock`, etc.).

**Errores**

| Status | Descripción |
|--------|-------------|
| `400`  | Falta `ids`, `ids` vacío o solo separadores, o algún token no es un entero válido (mismo formato de problema que el resto de validaciones). |
| `422`  | Parámetro requerido ausente según validación de FastAPI (por ejemplo llamada sin `ids`). |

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
    "seller_id": "seller-abc",
    "title": "iPhone 15",
    "description": "Smartphone Apple último modelo",
    "price": 999.00,
    "images": [
      {
        "id": 1,
        "url": "https://example.com/iphone15.jpg",
        "display_order": 0
      }
    ],
    "category": {
      "id": 2,
      "name": "Electrónica"
    },
    "stock": 50,
    "seller_enabled": true,
    "admin_enabled": true,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
}
```

> Este endpoint devuelve el producto aunque no sea visible en el catálogo (`seller_enabled` o `admin_enabled` en `false`) o sin stock (`stock: 0`). Es responsabilidad del frontend interpretar estos campos y mostrar el mensaje correspondiente al usuario.

**Errores**

| Status | Descripción                          |
|--------|--------------------------------------|
| `404`  | No existe un producto con ese ID     |

---

#### Historial de cambios de un producto

```
GET /products/{id}/history
```

Devuelve el **historial de auditoría** del producto: cada vez que se crea, se actualizan campos editables (`title`, `description`, `price`, `category_id`) o cambian los flags `seller_enabled` / `admin_enabled`, se registra una fila con quién hizo el cambio, cuándo, valores anteriores y nuevos (solo las claves que cambiaron, salvo en la creación inicial) y un motivo opcional.

Las entradas vienen ordenadas por **fecha descendente** (el cambio más reciente primero).

**Response `200 OK`**

```json
{
  "data": [
    {
      "id": 3,
      "product_id": 1,
      "changed_by": "seller-abc",
      "changed_at": "2024-01-03T10:00:00",
      "previous_value": { "seller_enabled": true },
      "new_value": { "seller_enabled": false },
      "reason": "Pausa temporal"
    },
    {
      "id": 2,
      "product_id": 1,
      "changed_by": "seller-abc",
      "changed_at": "2024-01-02T15:00:00",
      "previous_value": { "price": 999.0, "title": "iPhone 15" },
      "new_value": { "price": 1199.0, "title": "iPhone 15 Pro" },
      "reason": "Actualización de ficha"
    },
    {
      "id": 1,
      "product_id": 1,
      "changed_by": "seller-abc",
      "changed_at": "2024-01-01T00:00:00",
      "previous_value": null,
      "new_value": {
        "title": "iPhone 15",
        "description": "Smartphone Apple último modelo",
        "price": 999.0,
        "category_id": 2,
        "seller_enabled": true,
        "admin_enabled": true,
        "stock": 50
      },
      "reason": null
    }
  ]
}
```

| Campo             | Descripción |
|-------------------|-------------|
| `changed_by`      | Identificador del actor (string). En la **creación** se usa automáticamente `seller_id`. En actualizaciones y toggles debe enviarse en el body del request correspondiente. |
| `changed_at`      | Marca de tiempo en servidor. |
| `previous_value`  | Objeto con los campos que cambiaron y su valor **antes**; `null` en la creación inicial. |
| `new_value`       | Objeto con los campos que cambiaron y su valor **después** (o snapshot completo al crear). |
| `reason`          | Motivo opcional (texto); se informa en `PUT` y `PATCH` de flags cuando el cliente lo envía. |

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
  "title": "iPhone 15 Pro",
  "description": "Versión Pro con titanio",
  "price": 1199.00,
  "category_id": 2,
  "changed_by": "seller-abc",
  "reason": "Actualización de ficha"
}
```

| Campo         | Tipo    | Requerido | Descripción                                                              |
|---------------|---------|-----------|--------------------------------------------------------------------------|
| `title`       | string  | sí        | Nuevo nombre del producto. No puede estar vacío                          |
| `description` | string  | sí        | Nueva descripción. No puede estar vacía                                  |
| `price`       | float   | sí        | Nuevo precio. Debe ser mayor a 0                                         |
| `category_id` | integer | no        | Nueva categoría. Si se omite, conserva la categoría existente            |
| `changed_by`  | string  | sí        | Quién realiza el cambio (no vacío). Se registra en el historial de auditoría |
| `reason`      | string  | no        | Motivo del cambio (opcional). Se guarda en el historial                  |

**Response `200 OK`**

```json
{
  "data": {
    "id": 1,
    "seller_id": "seller-abc",
    "title": "iPhone 15 Pro",
    "description": "Versión Pro con titanio",
    "price": 1199.00,
    "images": [
      {
        "id": 1,
        "url": "https://example.com/iphone15.jpg",
        "display_order": 0
      }
    ],
    "category": {
      "id": 2,
      "name": "Electrónica"
    },
    "stock": 50,
    "seller_enabled": true,
    "admin_enabled": true,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-02T00:00:00"
  }
}
```

**Errores**

| Status | Descripción                                                    |
|--------|----------------------------------------------------------------|
| `400`  | `price` ≤ 0, `title` vacío, `description` vacía               |
| `400`  | `category_id` no existe                                        |
| `404`  | No existe un producto con ese ID                               |

---

#### Habilitar o deshabilitar producto (vendedor)

```
PATCH /products/{id}/seller-enabled
```

Permite al **vendedor** marcar su producto como disponible o no en catálogo (`seller_enabled`, columna `enabled` en PostgreSQL). Si un administrador deshabilitó el producto (`admin_enabled: false`), el vendedor **no** puede volver a poner `seller_enabled: true` hasta que un administrador restablezca `admin_enabled` (la API responde `400`).

Los productos que no son visibles en el catálogo público no aparecen en `GET /products` con los defaults habituales; siguen siendo accesibles por ID.

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Request body**

```json
{
  "seller_enabled": false,
  "changed_by": "seller-abc",
  "reason": "Sin stock temporal"
}
```

| Campo             | Tipo    | Requerido | Descripción                                  |
|-------------------|---------|-----------|----------------------------------------------|
| `seller_enabled`  | boolean | sí        | `true` para habilitar, `false` para deshabilitar |
| `changed_by`      | string  | sí        | Quién realiza el cambio (registrado en historial) |
| `reason`          | string  | no        | Motivo opcional                              |

**Response `200 OK`**

Devuelve el producto actualizado con el nuevo valor de `seller_enabled` (y `admin_enabled` sin cambios salvo otro endpoint).

```json
{
  "data": {
    "id": 1,
    "seller_id": "seller-abc",
    "title": "iPhone 15",
    "description": "Smartphone Apple último modelo",
    "price": 999.00,
    "images": [
      {
        "id": 1,
        "url": "https://example.com/iphone15.jpg",
        "display_order": 0
      }
    ],
    "category": {
      "id": 2,
      "name": "Electrónica"
    },
    "stock": 50,
    "seller_enabled": false,
    "admin_enabled": true,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-02T00:00:00"
  }
}
```

**Errores**

| Status | Descripción                          |
|--------|--------------------------------------|
| `400`  | Se intenta `seller_enabled: true` pero el producto está deshabilitado por administración (`admin_enabled: false`) |
| `404`  | No existe un producto con ese ID     |

---

#### Habilitar o deshabilitar producto (administración)

```
PATCH /products/{id}/admin-enabled
```

Controla el flag **`admin_enabled`**. Cuando es `false`, el producto deja de ser visible en el catálogo público aunque el vendedor tenga `seller_enabled: true`, y el vendedor no puede reactivar `seller_enabled` hasta que un administrador vuelva a poner `admin_enabled: true`.

> Este microservicio no implementa autenticación: en producción conviene proteger este endpoint en el API gateway o capa similar.

**Request body**

```json
{
  "admin_enabled": false,
  "changed_by": "admin-42",
  "reason": "Incumplimiento de políticas"
}
```

| Campo            | Tipo    | Requerido | Descripción                                      |
|------------------|---------|-----------|--------------------------------------------------|
| `admin_enabled`  | boolean | sí        | `true` permite publicación (junto con `seller_enabled`); `false` la bloquea a nivel administración |
| `changed_by`     | string  | sí        | Quién realiza el cambio (registrado en historial) |
| `reason`         | string  | no        | Motivo opcional                                  |

**Errores**

| Status | Descripción                          |
|--------|--------------------------------------|
| `404`  | No existe un producto con ese ID     |

---

#### Subir imágenes adicionales (archivos)

```
PATCH /products/{id}/image
```

Sube **uno o varios** archivos al storage de Supabase y los registra en `product_images` al **final** del orden actual (siguientes posiciones `display_order`). Si el producto no tenía imágenes, la primera subida queda en `display_order: 0` (portada). El request debe enviarse como `multipart/form-data` (no JSON). Repetí el mismo nombre de campo `files` por cada archivo (por ejemplo varias partes `files` en el mismo request).

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Form data**

| Campo   | Tipo | Requerido | Descripción |
|---------|------|-----------|-------------|
| `files` | file | sí (≥ 1)  | Uno o más archivos de imagen |

**Response `200 OK`**

Devuelve el producto completo actualizado con la lista `images` actualizada. No puede superarse el tope `MAX_PRODUCT_IMAGES` en total.

**Errores**

| Status | Descripción |
|--------|-------------|
| `400`  | Sin archivos, o superar `MAX_PRODUCT_IMAGES` |
| `404`  | No existe un producto con ese ID |
| `500`  | Error al subir a Supabase |

---

#### Eliminar imagen

```
DELETE /products/{id}/images/{image_id}
```

Elimina una imagen por su `id` (el devuelto en `GET` o tras un `PATCH` de subida). No se puede dejar el producto **sin** imágenes: si solo queda una, el `DELETE` responde `400`. Tampoco se puede borrar la imagen con `display_order == 0` (portada actual); hay que **reordenar** primero con `PATCH /products/{id}/images/reorder` para que otra imagen pase a la posición `0`. Tras un borrado válido, las imágenes restantes se renumeran consecutivamente (`0`, `1`, …).

**Response `204 No Content`**

Sin cuerpo.

**Errores**

| Status | Descripción |
|--------|----------------|
| `400`  | Producto con una sola imagen, o intento de borrar la imagen en `display_order` 0 |
| `404`  | Producto o imagen inexistente, o la imagen no pertenece al producto |

---

#### Reordenar imágenes del producto

```
PATCH /products/{id}/images/reorder
```

**Request body** (`application/json`)

```json
{
  "image_ids": [12, 10, 11]
}
```

| Campo        | Tipo           | Requerido | Descripción |
|--------------|----------------|-----------|-------------|
| `image_ids`  | array de int   | sí        | **Todos** los IDs de imágenes del producto, en el orden deseado de galería. El primero del array queda en `display_order: 0` (portada del catálogo). |

**Response `200 OK`**

Devuelve el producto completo con `images` ordenadas por `display_order` ascendente.

**Errores**

| Status | Descripción |
|--------|-------------|
| `400`  | Lista incompleta, IDs de más, duplicados, o IDs que no pertenecen al producto |
| `404`  | No existe un producto con ese `id` |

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

### Categorías

#### Listar categorías

```
GET /categories
```

**Response `200 OK`**

```json
{
  "data": [
    { "id": 1, "name": "Otros" },
    { "id": 2, "name": "Electrónica" }
  ]
}
```

> La categoría "Otros" siempre está presente (se inserta al inicializar la base de datos).

---

#### Crear categoría

```
POST /categories
```

**Request body**

```json
{
  "name": "Electrónica"
}
```

| Campo  | Tipo   | Requerido | Descripción                             |
|--------|--------|-----------|-----------------------------------------|
| `name` | string | sí        | Nombre de la categoría. No puede estar vacío |

**Response `201 Created`**

```json
{
  "data": {
    "id": 2,
    "name": "Electrónica"
  }
}
```

**Errores**

| Status | Descripción                                  |
|--------|----------------------------------------------|
| `400`  | El nombre de la categoría está vacío         |
| `409`  | Ya existe una categoría con ese nombre       |

---

#### Eliminar categoría

```
DELETE /categories/{id}
```

**Path params**

| Param | Tipo    | Descripción       |
|-------|---------|-------------------|
| `id`  | integer | ID de la categoría |

**Response `204 No Content`**

Sin cuerpo de respuesta.

**Errores**

| Status | Descripción                                                   |
|--------|---------------------------------------------------------------|
| `400`  | No se puede eliminar la categoría "Otros"                     |
| `404`  | No existe una categoría con ese ID                            |
| `409`  | Hay productos asignados a esta categoría                      |

---

### Stock

#### Obtener stock de un producto

```
GET /products/{id}/stock
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Response `200 OK`**

```json
{
  "data": {
    "product_id": 1,
    "quantity": 50
  }
}
```

**Errores**

| Status | Descripción                                               |
|--------|-----------------------------------------------------------|
| `404`  | No existe un registro de stock para ese producto          |

---

#### Ajustar stock de un producto

```
PATCH /products/{id}/stock
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Request body**

```json
{
  "operation": "increase",
  "amount": 10
}
```

| Campo       | Tipo    | Requerido | Descripción                                               |
|-------------|---------|-----------|-----------------------------------------------------------|
| `operation` | string  | sí        | `"increase"` para aumentar, `"decrease"` para disminuir  |
| `amount`    | integer | sí        | Cantidad a ajustar. Debe ser un entero positivo (> 0)     |

**Response `200 OK`**

```json
{
  "data": {
    "product_id": 1,
    "quantity": 60
  }
}
```

**Errores**

| Status | Descripción                                                          |
|--------|----------------------------------------------------------------------|
| `400`  | `operation` no es `"increase"` ni `"decrease"`                      |
| `400`  | `amount` no es un entero positivo                                    |
| `409`  | No hay stock suficiente para `"decrease"` (incluye competencia concurrente por la última unidad) |
| `404`  | No existe un registro de stock para ese producto                     |

---

#### Eliminar stock de un producto

```
DELETE /products/{id}/stock
```

**Path params**

| Param | Tipo    | Descripción     |
|-------|---------|-----------------|
| `id`  | integer | ID del producto |

**Response `204 No Content`**

Sin cuerpo de respuesta.

**Errores**

| Status | Descripción                                               |
|--------|-----------------------------------------------------------|
| `404`  | No existe un registro de stock para ese producto          |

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

### Configurar Supabase Storage (para subida de imágenes)

El endpoint `PATCH /products/{id}/image` (subida de uno o más archivos) requiere un bucket de Supabase configurado:

1. Crear un bucket llamado `product-images` en Supabase Dashboard → Storage → New bucket, con visibilidad **pública**.
2. Obtener las credenciales en Settings → API:
   - **Project URL** → `SUPABASE_URL`
   - Clave **service_role** → `SUPABASE_KEY` (no usar la clave `anon`)
3. Completar en `.env`:

```
SUPABASE_URL=https://<proyecto>.supabase.co
SUPABASE_KEY=<service_role_key>
SUPABASE_BUCKET=product-images
MAX_PRODUCT_IMAGES=5
```

Opcional: `MAX_PRODUCT_IMAGES` limita el total de imágenes por producto (por defecto `5`).

Sin las variables de Supabase, el endpoint de subida de archivo devuelve `500`.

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

### Correr los tests

```bash
make test
```

### Correr un test en particular

```bash
docker compose run --rm --build -e PYTHONPATH=/app app pytest src/test/integration_tests/test_products_integration.py::TestProductsIntegration::test_all_endpoints_ok -v
```

### CI/CD

El proyecto incluye un workflow de GitHub Actions que ejecuta los tests ante cada push o pull request hacia `main` o `develop`.

---

## Diagramas

A continuación se muestran diagramas de arquitectura y flujo de datos.

### Diagrama general de clases

![](src/main/resources/images/diagrama_clases.png)

### Diagramas de secuencia

![](src/main/resources/images/diagrama_secuencia_1.png)

![](src/main/resources/images/diagrama_secuencia_2.png)

---

## Decisiones de diseño y detalles de implementación

### Middleware para errores

Se diseñó un middleware de errores siguiendo el formato RFC 7807. Las excepciones actuales incluyen `BadRequestException`, `NotFoundError` y `ConflictException`, y pueden extenderse fácilmente agregando nuevas dentro de `errors_middleware/exceptions`.

### Arquitectura

El proyecto sigue una arquitectura de _package by layer_, con capas estrictamente separadas de controller, service y repositorio.

### DTOs

Se mantiene una separación explícita de los DTOs de cada capa, diferenciando los modelos de entrada (request), salida (response) y dominio (service model). Cada clase de salida incluye un mapper estático `from_()` para construirse desde el modelo de dominio.

### SQL dinámico sin ORM

El filtrado de productos (`GET /products`) construye la query SQL dinámicamente: una query base se carga desde un archivo `.sql`, y los fragmentos de condición (`WHERE`, `AND`) se cargan desde archivos `.sql` individuales. Python solo maneja la estructura (la palabra `WHERE`, el `AND` de unión, el `LIMIT`), manteniendo toda la lógica SQL en archivos.

### Stock obligatorio

El campo `stock` es requerido al crear un producto y debe ser > 0. Un producto puede quedar con stock 0 posteriormente (vendido/agotado) mediante el endpoint de ajuste de stock, pero no puede crearse ya agotado. El catálogo (`GET /products`) excluye productos agotados por defecto (`in_stock=true`); pasando `in_stock=false` se incluyen todos.

### Paginación

`GET /products` devuelve los resultados paginados. Cada request ejecuta dos queries con las mismas condiciones `WHERE`: una de datos (con `LIMIT` y `OFFSET`) y una de conteo (`SELECT COUNT(*)`). La respuesta incluye el objeto `pagination` con `page`, `page_size`, `total` y `total_pages`.

### Ordenamiento del catálogo

Solo se permiten `order_by_field` ∈ `{created_at, price}` y `order_by_direction` ∈ `{ASC, DESC}` (validación en capa controller). El repositorio arma un `ORDER BY p.<campo> <dirección>` sobre la misma query base del catálogo; valores inválidos no llegan a SQL y responden `400`.

### Filtro por rango de precio

`min_price` y `max_price` son opcionales; cada uno agrega un fragmento SQL (`p.price >= %s`, `p.price <= %s`) en el mismo armado dinámico que el resto de filtros. Si ambos vienen informados y `min_price > max_price`, la API responde `400` antes de consultar la base.

### Categorías y stock

Las categorías y el stock se gestionan en tablas separadas (`categories`, `product_stock`). La categoría "Otros" se inserta automáticamente al inicializar la base de datos y no puede eliminarse. Los productos sin categoría explícita se asignan a "Otros".

### Habilitación y visibilidad en catálogo

Cada producto tiene dos banderas booleanas (por defecto `true`):

- **`seller_enabled`:** lo controla el vendedor con `PATCH /products/{id}/seller-enabled` (columna `enabled` en PostgreSQL).
- **`admin_enabled`:** lo controla la administración con `PATCH /products/{id}/admin-enabled`.

Solo si **ambas** son `true` el producto es visible en el catálogo público (`GET /products` sin `seller_id`, o con `catalog_visibility=true`). Con `seller_id` y sin query `catalog_visibility`, el listado incluye todos los productos de ese vendedor para armar paneles de gestión.

`GET /products/{id}` sigue devolviendo el recurso con ambos flags para que el frontend pueda distinguir motivos de indisponibilidad.

### Historial de auditoría (`product_audit_log`)

Los cambios relevantes (creación, `PUT /products/{id}`, `PATCH .../seller-enabled`, `PATCH .../admin-enabled`) se persisten en la tabla `product_audit_log` con columnas JSON para `previous_value` y `new_value`. No se auditan subidas de imágenes, stock ni borrado del producto (al borrar el producto se eliminan en cascada las filas de historial).

---

### Recomendaciones por categoría

El endpoint `GET /products/recommendations` ejecuta una única consulta SQL (`get_recommendations_by_category.sql`): un CTE obtiene las categorías distintas a partir de los IDs semilla y el `SELECT` principal devuelve productos visibles en catálogo de esas categorías, ordenados por `created_at DESC` y acotados con `LIMIT`. No filtra por stock: un producto agotado puede aparecer en recomendaciones si el catálogo lo sigue mostrando como visible.

### Imágenes de producto (`product_images`)

Cada fila tiene `display_order` entero por producto; `0` es la portada del catálogo. Hay un índice único `(product_id, display_order)`. El reordenamiento hace un *bump* intermedio de órdenes y luego un único `UPDATE ... FROM (VALUES ...)` (vía `psycopg2.extras.execute_values`) para no violar el índice durante la transición. Tras un `DELETE` válido se ejecuta un `UPDATE` con `ROW_NUMBER()` para compactar a `0..n-1`.

### Git

Se trabaja mediante el flujo de _Git Flow_, partiendo desde `develop` y mergeando las ramas feature hacia ella mediante pull requests. Para releases se mergea hacia `main`.

## Monitoreo con Datadog

Este servicio emite metricas APM a Datadog automaticamente via el SDK [`ddtrace`](https://docs.datadoghq.com/tracing/trace_collection/dd_libraries/python/). No hay que escribir metricas a mano: el SDK instrumenta FastAPI, psycopg2 y httpx, y captura cantidad de requests, errores y tiempos de respuesta sin tocar el codigo de los controllers ni los repositories.

La instrumentacion es **opt-in**: solo se activa cuando la variable de entorno `DD_API_KEY` esta definida. Si no esta, el SDK queda apagado y el servicio funciona exactamente igual que antes.

### Variables de entorno

| Variable | Descripcion | Default |
| --- | --- | --- |
| `DD_API_KEY` | API key de Datadog. Si esta vacia, el monitoreo no se activa. | (vacio) |
| `DD_SITE` | Región de Datadog (us1/us5/eu1/etc). | `us5.datadoghq.com` |
| `DD_ENV` | Etiqueta de entorno (production, staging). | `production` |

Las variables estan documentadas tambien en `.env-example`. **Nunca commitear el valor real de `DD_API_KEY`** — la key vive solo en Render como env var protegida.

### Metricas emitidas

El servicio aparece en el dashboard de Datadog con el tag `service:service-catalog`. Las metricas automaticas mas relevantes son:

| Metrica Datadog | Que mide |
| --- | --- |
| `trace.fastapi.request.hits` | Cantidad de requests recibidas |
| `trace.fastapi.request.errors` | Requests que terminaron con error (5xx) |
| `trace.fastapi.request.duration` | Latencia por request (p50, p95, p99) |

### Como consumir estas metricas desde el `api-gateway`

El gateway puede consultar la Datadog Metrics API con queries como:

```bash
sum:trace.fastapi.request.hits{service:service-catalog}.as_count()
sum:trace.fastapi.request.errors{service:service-catalog}.as_count()
p95:trace.fastapi.request.duration{service:service-catalog}
```

Estas queries devuelven series temporales que el gateway agrega y mapea al payload del endpoint `GET /api/health/system` que consume el backoffice.
