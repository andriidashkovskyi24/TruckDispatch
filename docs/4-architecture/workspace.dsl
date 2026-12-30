workspace "TruckDispatch" "Dispatching freight trips, assigning drivers and trucks to routes, and tracking order status." {

    model {
        dispatcher = person "Dispatcher" "Plans routes, assigns drivers and trucks, and cancels dispatch orders"
        driver = person "Driver" "Reviews assigned orders, accepts or declines them, and updates trip progress"

        truckDispatch = softwareSystem "TruckDispatch" "Manages dispatch orders, driver and truck assignments, and trip status" {
            webApp = container "Web App" "Dispatch and driver interface; no business rules" "HTML, JavaScript" "Browser"
            api = container "API" "REST API, BR-1 and BR-2 checks, DispatchOrder state transitions" "Python"
            database = container "Database" "Stores dispatchers, drivers, trucks, routes, dispatch_orders, and queued notifications" "SQLite" "Database"
        }

        mapsService = softwareSystem "Maps Service" "Provides route distance, estimated travel time, and map links" "External"

        dispatcher -> webApp "Plans routes and assigns dispatch orders with"
        driver -> webApp "Reviews orders and updates trip status with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> mapsService "Requests route distance and travel time from" "HTTPS/JSON"
    }

    views {
        systemContext truckDispatch "context" {
            include *
            autolayout tb
        }

        container truckDispatch "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #999999
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Browser" {
                shape WebBrowser
            }
            element "Database" {
                shape Cylinder
            }
        }
    }

}