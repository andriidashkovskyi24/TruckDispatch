# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Dispatcher** | primary, a person | plan routes, assign drivers and trucks to trips, and cancel orders when needed |
| **Driver** | primary, a person | accept or decline assigned dispatch orders and update trip progress |
| **Maps Service** | supporting, an external system | provide route distance, estimated travel time, and map links |

## Use case specification: UC2 Assign DispatchOrder

| Field | Content |
|---|---|
| **Primary actor** | Dispatcher |
| **Level** | user goal |
| **Precondition** | The dispatcher is signed in, and the route, truck, and driver already exist in the system. |
| **Success guarantee** | A DispatchOrder with status Assigned is stored for the selected route, truck, and driver, with a route estimate recorded and a notification queued for the driver. |

**Main success scenario**

1. Dispatcher selects a route and an available truck.
2. System retrieves route distance and estimated travel time from Maps Service and lists eligible drivers.
3. Dispatcher chooses a driver and submits the assignment.
4. System checks that the driver has no active dispatch order and that the truck has no overlapping active order.
5. System stores the DispatchOrder with status Assigned.
6. System queues a dispatch notification for the driver.
7. System shows the created DispatchOrder and its status to the dispatcher.

**Extensions**

- **2a.** Maps Service does not respond in time:
  System warns the dispatcher and allows assigning with a manual or cached estimate. The use case continues at step 3.
- **4a.** The driver already has an active dispatch order (Assigned, Accepted, or InProgress):
  System refuses the assignment and shows the existing order. The use case ends.
- **4b.** The truck is no longer available for this time window:
  System reports the conflict. The use case continues at step 1.

**Words used above.** Active dispatch order — a DispatchOrder in status Assigned, Accepted, or InProgress. Available truck — a Truck with no overlapping active DispatchOrder.