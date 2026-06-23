# Arquitectura — Service Catalog (Vistas 4+1)

Modelo de Philippe Kruchten aplicado al microservicio de catálogo de productos.  
Los diagramas usan [Mermaid](https://mermaid.js.org/) y se renderizan automáticamente en GitHub.

---

## Vista de Escenarios (+1)

Los casos de uso que articulan y validan las cuatro vistas restantes.

```mermaid
graph LR
    Seller(["Seller"])
    Admin(["Admin"])
    Ext(["External Service"])

    subgraph SC["Service Catalog"]
        UC1["Create Product"]
        UC2["Update Product"]
        UC3["Delete Product"]
        UC4["Upload Images"]
        UC5["Reorder / Delete Image"]
        UC6["Toggle Seller Visibility"]
        UC7["Toggle Admin Visibility"]
        UC8["Browse / Filter Catalog"]
        UC9["Get Recommendations"]
        UC10["View Audit History"]
        UC11["Manage Categories"]
        UC12["Query Stock"]
        UC13["Adjust Stock"]
    end

    Seller --> UC1 & UC2 & UC3 & UC4 & UC5 & UC6 & UC8 & UC12 & UC13
    Admin  --> UC7 & UC10 & UC11
    Ext    --> UC8 & UC9 & UC12
    UC13 -.->|"notifies"| Ext
```

---

## Vista Lógica

Modelo de dominio: entidades del negocio y sus relaciones.

```mermaid
classDiagram
    direction TB

    class Product {
        +int id
        +str seller_id
        +str title
        +str description
        +float price
        +bool seller_enabled
        +bool admin_enabled
        +datetime created_at
        +datetime updated_at
    }

    class Category {
        +int id
        +str name
    }

    class Stock {
        +int product_id
        +int quantity
        +datetime updated_at
    }

    class ProductImage {
        +int id
        +str url
        +int display_order
    }

    class ProductAuditLog {
        +int id
        +int product_id
        +str changed_by
        +datetime changed_at
        +dict previous_value
        +dict new_value
        +str reason
    }

    Category "1" <-- "N" Product : belongs to
    Product  "1" *--  "0..5" ProductImage   : images
    Product  "1" *--  "1"    Stock           : stock
    Product  "1" *--  "0..*" ProductAuditLog : history
```

---

## Vista de Procesos

Flujos de ejecución en tiempo de runtime para los dos casos de uso principales.

### Crear producto

```mermaid
sequenceDiagram
    actor Client
    participant MW as Middleware
    participant C  as ProductsController
    participant S  as ProductsService
    participant CR as CategoryRepository
    participant PR as ProductRepository
    participant SR as StockRepository
    participant DB as PostgreSQL

    Client->>MW: POST /products (application/json)
    MW->>MW: Validate Content-Type
    MW->>C: forward
    C->>C: Validate ProductRequest (Pydantic)
    C->>S: create_product(request)
    S->>CR: get_by_id(category_id)
    CR->>DB: SELECT FROM categories
    DB-->>CR: row
    CR-->>S: Category
    S->>PR: create(product)
    PR->>DB: INSERT INTO products
    DB-->>PR: row
    PR-->>S: Product
    S->>SR: create(product_id, quantity)
    SR->>DB: INSERT INTO product_stock
    DB-->>SR: row
    SR-->>S: Stock
    S-->>C: Product
    C-->>Client: 201 ProductDataResponse
```

### Ajustar stock (con notificación)

```mermaid
sequenceDiagram
    actor Client
    participant C  as StockController
    participant S  as StockService
    participant PR as ProductRepository
    participant SR as StockRepository
    participant NC as NotificationsClient
    participant DB as PostgreSQL
    participant NS as NotificationsService

    Client->>C: PATCH /products/{id}/stock
    C->>S: adjust_stock(product_id, operation, amount)
    S->>PR: get_by_id(product_id)
    PR->>DB: SELECT FROM products
    DB-->>PR: row
    PR-->>S: Product
    alt operation = "increase"
        S->>SR: adjust_increase(product_id, amount)
    else operation = "decrease"
        S->>SR: adjust_decrease(product_id, amount)
        Note over SR,DB: Returns None if insufficient stock → 409
    end
    SR->>DB: UPDATE product_stock
    DB-->>SR: updated row
    SR-->>S: Stock
    S-)NC: _notify_stock_update(...)
    Note over S,NC: Fire-and-forget — non-blocking
    NC-)NS: POST /internal/notifications/stock-update
    S-->>C: Stock
    C-->>Client: 200 StockDataResponse
```

---

## Vista de Desarrollo

Organización estática de paquetes y sus dependencias.

```mermaid
graph TB
    subgraph ENTRY["Entry Point"]
        APP["app.py\nFastAPI · Middleware registration · Route mounting"]
    end

    subgraph CTL["controller/"]
        PC["ProductsController\n11 routes"]
        CC["CategoriesController\n3 routes"]
        SC["StockController\n3 routes"]
        HC["HealthcheckController\n1 route"]
    end

    subgraph DTOS["controller/model/"]
        REQ["Request DTOs\nProductRequest · UpdateProductRequest\nToggle*Request · StockAdjustRequest · ..."]
        RES["Response DTOs\nProductResponse · ProductListDataResponse\nStockResponse · CategoryResponse · ..."]
    end

    subgraph MW["Middleware & Error Handling"]
        VM["RequireJsonContentTypeMiddleware\nPOST / PUT / PATCH validation"]
        EH["Exception Handlers\nRFC 7807 Problem Details\nBadRequest · NotFound · Conflict"]
    end

    subgraph SVC["service/"]
        PS["ProductsService"]
        CS["CategoriesService"]
        SS["StockService"]
    end

    subgraph DOM["service/model/ — Domain Models"]
        P["Product"]
        CAT["Category"]
        STK["Stock"]
        PI["ProductImage"]
        PAL["ProductAuditLog"]
    end

    subgraph CLI["clients/"]
        NC["NotificationsClient\nfire-and-forget HTTP"]
    end

    subgraph REPO["repository/"]
        PRP["ProductRepository"]
        CRP["CategoryRepository"]
        SRP["StockRepository"]
        ARP["ProductAuditLogRepository"]
        DBU["db_utils\nconnection · query loader · init_database"]
    end

    subgraph SQL["repository/queries/"]
        SQLP["product/  — 36 .sql files"]
        SQLC["category/ —  7 .sql files"]
        SQLS["stock/    —  7 .sql files"]
    end

    subgraph UTL["utils/"]
        LOG["logger_config  (loguru)"]
        RND["round_helper   round_up_2()"]
        DDT["dd_tracer      Datadog APM"]
        STOR["storage_client Supabase SDK"]
    end

    APP --> CTL & MW
    CTL --> DTOS & SVC
    PS  --> PRP & CRP & ARP & STOR
    SS  --> SRP & PRP & NC
    CS  --> CRP
    SVC --> DOM
    PRP & CRP & SRP & ARP --> DBU --> SQL
    APP --> DDT
    SVC & REPO --> LOG
```

---

## Vista Física

Despliegue de contenedores e integraciones externas.

```mermaid
graph TB
    subgraph DEV["Developer / CI"]
        MAKE["Makefile\nmake up · make test · make format"]
        GH["GitHub Actions\n.github/workflows/tests.yml\nlint + pytest + coverage badge"]
    end

    subgraph DOCKER["Docker Compose"]
        subgraph APPC["service-catalog-container  :8080"]
            APP["FastAPI App\nPython 3.11-alpine · Uvicorn ASGI"]
        end
        subgraph DBC["service-catalog-database  :5432"]
            PG["PostgreSQL 15-alpine\nproducts · categories · product_stock\nproduct_images · product_audit_log"]
        end
        VOL[("postgres_data\nnamed volume")]
    end

    subgraph EXT["External Services (opt-in via env vars)"]
        SUP["Supabase Storage\nproduct-images bucket\npublic image URLs"]
        DD["Datadog\nAPM + Distributed Tracing\nddtrace auto-instrument"]
        NS["Notifications Service\nPOST /internal/notifications/stock-update"]
    end

    MAKE -- "docker compose up --build" --> DOCKER
    GH   -- "docker compose run --rm"   --> DOCKER
    APP  -- "psycopg2 · raw SQL"        --> PG
    PG   ---                               VOL
    APP  -- "Python SDK · file upload"  --> SUP
    APP  -- "ddtrace · auto-patch"      --> DD
    APP  -- "HTTP POST · fire-and-forget" --> NS
```

---

> Para editar o previsualizar los diagramas fuera de GitHub: [mermaid.live](https://mermaid.live)
