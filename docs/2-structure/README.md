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