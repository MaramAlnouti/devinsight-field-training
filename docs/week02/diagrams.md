# Diagrams

## 1. Use-case view
```mermaid
flowchart LR
    R[Reporter] --> A([Submit issue])
    R --> B([Search and view issues])
    V[Reviewer] --> C([Set priority])
    V --> D([Close duplicate])
    V --> E([Delete issue])
    V --> F([View summary])
    D2[Developer] --> G([Update status])
```

## 2. ERD
```mermaid
erDiagram
    USER ||--o{ ISSUE : reports
    ISSUE |o--o{ ISSUE : "is original of"
    USER {
        int id PK
        string username
        string password_hash
        string role
    }
    ISSUE {
        int id PK
        string title
        string description
        string priority
        string status
        string category
        int reporter_id FK
        int duplicate_of FK
        string close_reason
    }
```

## 3. Architecture
```mermaid
flowchart LR
    B[Browser] -->|HTTP| API[FastAPI backend]
    API -->|read and write| DB[(Database)]
    API -->|issue text| M[ML model]
    M -->|category| API
```
The model runs inside the backend to keep deployment simple and free.