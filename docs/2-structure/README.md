# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR
    class Dispatcher {
        id
        name
        email
    }
    class Driver {
        id
        name
        licenseNumber
        isAvailable
    }
    class Truck {
        id
        plateNumber
        capacityKg
        isAvailable
    }
    class Route {
        id
        origin
        destination
        distanceKm
        estimatedMinutes
    }
    class DispatchOrder {
        id
        plannedStartAt
        plannedEndAt
        status : DispatchOrderStatus
    }
    class DispatchOrderStatus {
        <<enumeration>>
        Assigned
        Accepted
        InProgress
        Completed
        Cancelled
    }
    Dispatcher "1" -- "0..*" DispatchOrder : creates
    Driver "1" -- "0..*" DispatchOrder : executes
    Truck "1" -- "0..*" DispatchOrder : serves
    Route "1" -- "0..*" DispatchOrder : covers
    DispatchOrder ..> DispatchOrderStatus
```

How to read it:

- A Dispatcher creates any number of DispatchOrders; a DispatchOrder is created by exactly one Dispatcher.
- A Driver executes any number of DispatchOrders; a DispatchOrder is executed by exactly one Driver.
- A Truck serves any number of DispatchOrders; a DispatchOrder is served by exactly one Truck.
- A Route covers any number of DispatchOrders; a DispatchOrder covers exactly one Route.

A rule that the diagram cannot show: BR-1 (a Driver can have at most one active DispatchOrder in status Assigned, Accepted, or InProgress at a time) and BR-2 (a Truck cannot have overlapping active DispatchOrders across plannedStartAt and plannedEndAt).

## ERD

```mermaid
erDiagram
    dispatchers ||--o{ dispatch_orders : creates
    drivers ||--o{ dispatch_orders : executes
    trucks ||--o{ dispatch_orders : serves
    routes ||--o{ dispatch_orders : covers
    dispatchers {
        integer id PK
        text name
        text email
    }
    drivers {
        integer id PK
        text name
        text license_number
        boolean is_available
    }
    trucks {
        integer id PK
        text plate_number
        integer capacity_kg
        boolean is_available
    }
    routes {
        integer id PK
        text origin
        text destination
        integer distance_km
        integer estimated_minutes
    }
    dispatch_orders {
        integer id PK
        integer dispatcher_id FK
        integer driver_id FK
        integer truck_id FK
        integer route_id FK
        text planned_start_at
        text planned_end_at
        text status
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Dispatcher` | table `dispatchers` | a class becomes a table; its name is plural and lower-case |
| `Dispatcher "1" -- "0..*" DispatchOrder` | `dispatch_orders.dispatcher_id` FK | one-to-many: the foreign key is on the "many" side |
| `Driver "1" -- "0..*" DispatchOrder` | `dispatch_orders.driver_id` FK | one-to-many: the foreign key is on the "many" side |
| `Truck "1" -- "0..*" DispatchOrder` | `dispatch_orders.truck_id` FK | one-to-many: the foreign key is on the "many" side |
| `Route "1" -- "0..*" DispatchOrder` | `dispatch_orders.route_id` FK | one-to-many: the foreign key is on the "many" side |

**A rule the ERD cannot express — and where it will be enforced:**

- BR-1 (one active DispatchOrder per Driver) and BR-2 (no overlapping active DispatchOrders per Truck) cannot be expressed as simple foreign keys in standard ERD; they will be enforced in the application/service layer during `UC2 Assign DispatchOrder` and via database checks or transactional locking.