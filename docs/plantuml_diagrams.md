# PlantUML Diagrams for Emergency Alert System

This document contains PlantUML code for all system diagrams. Copy any diagram code into [PlantUML Online Editor](http://www.plantuml.com/plantuml/uml/) or use the server URLs provided.

---

## 1. Use Case Diagram

Shows actors (users) and their interactions with system functionality.

```plantuml
@startuml UseCase_EmergencyAlertSystem
!theme plain
skinparam backgroundColor #FEFEFE
skinparam actorStyle awesome

left to right direction

actor Student as S
actor Teacher as T
actor Admin as A

rectangle "Emergency Alert System" {
  usecase "Send Alert" as UC1
  usecase "Acknowledge Alert" as UC2
  usecase "View Dashboard" as UC3
  usecase "Manage Users" as UC4
  usecase "View Alerts" as UC5
  usecase "Receive Notification" as UC6
  usecase "Track Location" as UC7
  usecase "Suggest Actions" as UC8
  usecase "Generate Reports" as UC9
}

S --> UC1 : sends
S --> UC7 : provides
S --> UC6 : receives
T --> UC2 : acknowledges
T --> UC3 : views
T --> UC5 : views
T --> UC6 : receives
T --> UC8 : reviews
A --> UC3 : accesses
A --> UC4 : manages
A --> UC9 : generates

UC1 .> UC6 : includes
UC1 .> UC7 : includes
UC2 .> UC8 : includes
UC3 .> UC9 : extends
@enduml
```

**Explanation:**  
This use case diagram identifies three primary actors—**Student**, **Teacher**, and **Admin**—and their interactions with the system. Students send alerts, provide location data, and receive notifications. Teachers acknowledge alerts, view dashboards, and review suggested actions. Admins manage users, access dashboards, and generate reports. The diagram shows that sending an alert automatically includes notification delivery and location tracking, while acknowledging alerts includes reviewing suggested actions.

---

## 2. Activity Diagram

Shows the workflow of alert creation, delivery, and response.

```plantuml
@startuml Activity_AlertWorkflow
!theme plain
skinparam backgroundColor #FEFEFE

start
:Student initiates alert;
:Select alert type (SOS, Pain, Bathroom, etc);
:Request location permission;
:Capture GPS coordinates;
:Create alert record;
:Queue alert (online/offline);
fork
  :Send via Django API;
  :Store in MySQL database;
fork again
  :Send Firebase notification;
  :Queue for offline sync if needed;
end fork
:Alert reaches Teacher/Admin dashboard;
:Dashboard displays suggested action;
:Teacher acknowledges alert;
:Log acknowledgement timestamp;
:Update alert status;
:Send confirmation to student;
:Analytics updated;
stop
@enduml
```

**Explanation:**  
This activity diagram illustrates the complete workflow from alert initiation to acknowledgment. When a student initiates an alert, the system captures the alert type and GPS location, then processes it through parallel paths: one stores the data via Django API to MySQL, while another sends Firebase notifications. The alert appears on the teacher/admin dashboard with a suggested action. Upon acknowledgment, the system logs the response, updates the status, sends confirmation to the student, and updates analytics—ensuring a complete closed-loop communication cycle.

---

## 3. Class Diagram

Shows database models and relationships.

```plantuml
@startuml ClassDiagram_DatabaseModels
!theme plain
skinparam backgroundColor #FEFEFE

class User {
  -id: int
  -username: string
  -email: string
  -password_hash: string
  -is_staff: boolean
  -is_superuser: boolean
  -date_joined: datetime
}

class UserProfile {
  -id: int
  -user_id: int (FK)
  -user_type: string {student|teacher|admin}
  -phone_number: string
  -emergency_contact: string
  -created_at: datetime
}

class Alert {
  -id: int
  -user_id: int (FK)
  -type: string
  -message: string
  -latitude: float
  -longitude: float
  -timestamp: datetime
  -acknowledged: boolean
}

class Notification {
  -id: int
  -user_id: int (FK)
  -alert_id: int (FK)
  -message: string
  -created_at: datetime
  -read: boolean
  -type: string
}

class Device {
  -id: int
  -user_id: int (FK)
  -fcm_token: string
  -created_at: datetime
}

class Suggestion {
  -id: int
  -alert_id: int (FK)
  -user_id: int (FK)
  -suggestion: text
  -created_at: datetime
}

User "1" -- "*" UserProfile : has
User "1" -- "*" Alert : creates
User "1" -- "*" Notification : receives
User "1" -- "*" Device : owns
User "1" -- "*" Suggestion : proposes
Alert "1" -- "*" Notification : triggers
Alert "1" -- "*" Suggestion : receives
@enduml
```

**Explanation:**  
This class diagram represents the database schema and object-oriented model. The **User** class serves as the central entity with one-to-many relationships to **UserProfile** (storing role and contact info), **Alert** (emergency messages with location), **Notification** (push messages), **Device** (FCM tokens for push delivery), and **Suggestion** (ML-generated or manual action recommendations). Each **Alert** can trigger multiple **Notifications** and receive multiple **Suggestions**, supporting comprehensive tracking and automated response workflows.

---

## 4. Sequence Diagram

Shows interaction flow between mobile app, backend, and dashboard.

```plantuml
@startuml Sequence_AlertDelivery
!theme plain
skinparam backgroundColor #FEFEFE

actor Student
participant "Mobile App\n(Flutter)" as MobileApp
participant "Django API\nBackend" as Backend
database "MySQL DB" as DB
participant "Firebase\nCloud" as Firebase
actor Teacher
participant "Dashboard\n(React)" as Dashboard

Student -> MobileApp: Tap alert button
MobileApp -> MobileApp: Request location
MobileApp -> Backend: POST /api/alerts/\n{type, lat, lng, token}
Backend -> DB: Store alert record
DB --> Backend: Alert ID
Backend -> Firebase: Send FCM notification
Firebase -> MobileApp: Push notification (ACK)
Firebase -> Dashboard: Real-time update
Backend --> MobileApp: 201 Created
MobileApp -> MobileApp: Show confirmation
Dashboard -> Dashboard: Refresh alerts list
Dashboard -> Dashboard: Display suggested action
Teacher -> Dashboard: Click acknowledge button
Dashboard -> Backend: PATCH /api/alerts/{id}/\n{acknowledged: true}
Backend -> DB: Update alert status
DB --> Backend: Success
Backend -> Firebase: Send confirmation notification
Firebase -> MobileApp: Notification received
MobileApp -> Student: "Alert acknowledged"
@enduml
```

**Explanation:**  
This sequence diagram shows the chronological message flow across system components. When a student taps an alert button, the mobile app requests location, then sends an HTTP POST to the Django backend with authentication. The backend stores the alert in MySQL, sends FCM push notifications through Firebase (reaching both the student's device for confirmation and the dashboard for real-time updates), and returns a success response. Teachers view the alert with suggested actions, acknowledge it via the dashboard, which triggers a database update and confirmation notification back to the student—demonstrating the real-time, bidirectional communication architecture.

---

## 5. State Diagram

Shows alert lifecycle states.

```plantuml
@startuml State_AlertLifecycle
!theme plain
skinparam backgroundColor #FEFEFE

[*] --> Created
Created --> Queued : Enqueue for delivery
Queued --> Sent : Successfully transmitted\n(online)
Queued --> Offline : Network unavailable
Offline --> Queued : Connection restored
Sent --> NotificationSent : Push sent to teacher
NotificationSent --> Acknowledged : Teacher responds
NotificationSent --> Unacknowledged : No response (timeout)
Acknowledged --> Archived : Log action
Unacknowledged --> Archived : Escalate or timeout
Archived --> [*]

Offline --> Failed : Max retries exceeded
Failed --> [*]
```

**Explanation:**  
This state diagram models the lifecycle of an alert from creation to archival. An alert begins in the **Created** state, moves to **Queued** for delivery, then either transitions to **Sent** (online) or **Offline** (network unavailable). Offline alerts retry when connectivity is restored. Successfully sent alerts become **NotificationSent** and await teacher response—either **Acknowledged** (normal flow) or **Unacknowledged** (timeout). Both paths lead to **Archived** for record-keeping. Alerts that exceed retry limits enter the **Failed** state. This diagram ensures all alerts reach a terminal state with proper tracking.

---

## 6. Entity Relationship Diagram (ERD)

Database schema relationships and constraints.

```plantuml
@startuml ERD_EmergencyAlertSystem
!theme plain
skinparam backgroundColor #FEFEFE

entity auth_user {
  *id : INT
  --
  username : VARCHAR(150) [UNIQUE]
  email : VARCHAR(254)
  password : VARCHAR(128)
  is_staff : BOOLEAN
  is_superuser : BOOLEAN
  date_joined : DATETIME
}

entity UserProfile {
  *id : INT
  --
  user_id : INT [FK]
  user_type : VARCHAR(20)
  phone_number : VARCHAR(15)
  emergency_contact : VARCHAR(100)
  created_at : DATETIME
}

entity Alert {
  *id : INT
  --
  user_id : INT [FK]
  type : VARCHAR(50)
  message : TEXT
  latitude : FLOAT
  longitude : FLOAT
  timestamp : DATETIME
  acknowledged : BOOLEAN
}

entity Notification {
  *id : INT
  --
  user_id : INT [FK]
  alert_id : INT [FK]
  message : TEXT
  created_at : DATETIME
  read : BOOLEAN
  type : VARCHAR(32)
}

entity Device {
  *id : INT
  --
  user_id : INT [FK]
  fcm_token : VARCHAR(256)
  created_at : DATETIME
}

entity Suggestion {
  *id : INT
  --
  alert_id : INT [FK]
  user_id : INT [FK]
  suggestion : TEXT
  created_at : DATETIME
}

auth_user ||--o{ UserProfile : has
auth_user ||--o{ Alert : creates
auth_user ||--o{ Notification : receives
auth_user ||--o{ Device : owns
auth_user ||--o{ Suggestion : proposes
Alert ||--o{ Notification : triggers
Alert ||--o{ Suggestion : receives
@enduml
```

**Explanation:**  
This ERD provides a detailed database schema with entity relationships and cardinalities. **auth_user** (Django's built-in user table) has one-to-many relationships with **UserProfile**, **Alert**, **Notification**, **Device**, and **Suggestion**. Primary keys (marked with `*`) and foreign keys (marked `[FK]`) enforce referential integrity. The **Alert** entity acts as a hub, triggering **Notifications** and receiving **Suggestions**. Field types (INT, VARCHAR, TEXT, FLOAT, BOOLEAN, DATETIME) and constraints (UNIQUE on username) define the physical schema, supporting efficient queries and data consistency for production deployment.

---

## 7. System Architecture Diagram

Three-tier architecture with all components.

```plantuml
@startuml Architecture_EmergencyAlertSystem
!theme plain
skinparam backgroundColor #FEFEFE

package "Client Layer" {
  component "Mobile App\n(Flutter)" as Mobile {
    port "Alerts API" as MobileAPI
    port "Firebase Auth" as MobileAuth
  }
  
  component "Web Dashboard\n(React)" as WebDash {
    port "REST API" as DashAPI
    port "WebSocket" as DashWS
  }
  
  component "Wear OS App\n(Flutter)" as WearOS {
    port "Alerts API" as WearAPI
  }
}

package "API Gateway & Auth" {
  component "Django REST Framework" as DRF {
    port "HTTP/HTTPS" as HTTP
  }
  
  component "Token Auth\nDjango + JWT" as Auth {
    port "Auth Tokens" as AuthPort
  }
}

package "Business Logic Layer" {
  component "Alert Service" as AlertService
  component "Notification Service" as NotifService
  component "Dashboard Service" as DashService
  component "Suggestion Engine" as SuggEngine
}

package "Data Layer" {
  database "MySQL Database" as DB {
    folder "Users" as Users
    folder "Alerts" as Alerts
    folder "Notifications" as Notifs
    folder "Devices" as Devices
  }
}

package "External Services" {
  cloud "Firebase\n(Auth, FCM, Firestore)" as Firebase {
    port "Push Notifications" as FCM
  }
  
  cloud "Maps API\n(Geolocation)" as Maps {
    port "Location Services" as GeoAPI
  }
}

package "Analytics & ML" {
  component "Jupyter Notebooks" as Analytics
  component "ML Models\n(Random Forest)" as ML
  component "Data Pipeline" as DataPipe
}

' Connections - Client to API
MobileAPI --> HTTP
DashAPI --> HTTP
WearAPI --> HTTP

' Auth connections
MobileAuth --> Firebase
MobileAPI -.-> AuthPort
DashAPI -.-> AuthPort
WearAPI -.-> AuthPort

' API to Services
HTTP --> AlertService
HTTP --> NotifService
HTTP --> DashService

' Services to Data
AlertService --> DB
NotifService --> DB
DashService --> DB
SuggEngine --> ML

' Services to External
AlertService --> FCM
AlertService --> GeoAPI
NotifService --> FCM

' Analytics
DataPipe --> DB
Analytics --> DataPipe
ML --> Analytics

' Real-time (optional)
DashWS -.-> NotifService
@enduml
```

**Explanation:**  
This component diagram illustrates the three-tier architecture with clear separation of concerns. The **Client Layer** includes Flutter mobile/Wear OS apps and a React web dashboard, all authenticating via Firebase and consuming REST APIs. The **API Gateway & Auth** layer (Django REST Framework with token-based authentication) routes requests to the **Business Logic Layer** containing microservices for alerts, notifications, dashboards, and ML-powered suggestions. The **Data Layer** (MySQL) persists all entities. **External Services** (Firebase for auth/push, Maps API for geolocation) integrate seamlessly, while the **Analytics & ML** layer processes data through Jupyter notebooks, trains Random Forest models, and feeds insights back into the suggestion engine—demonstrating a scalable, modular, production-ready architecture.

---

## Diagram Legend & Notes

| Diagram | Type | Use |
|---------|------|-----|
| **Use Case** | Functional | Shows what actors do with the system |
| **Activity** | Behavioral | Details step-by-step workflow |
| **Class** | Structural | Database models and relationships |
| **Sequence** | Behavioral | Message flow and timing |
| **State** | Behavioral | Alert lifecycle and transitions |
| **ERD** | Data | Database schema with constraints |
| **Architecture** | Structural | System layers and integration |

---

## How to Use

1. **Copy the PlantUML code** from any diagram above
2. **Paste into** [PlantUML Online Editor](http://www.plantuml.com/plantuml/uml/) or your IDE plugin
3. **Render** to see the diagram
4. **Export** as PNG, SVG, or PDF

### Quick Links (PlantUML Server)

Replace `<DIAGRAM_CODE>` with URL-encoded PlantUML source:

- Use Case: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- Activity: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- Class: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- Sequence: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- State: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- ERD: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`
- Architecture: `http://www.plantuml.com/plantuml/png/<ENCODED_CODE>`

---

**Last Updated:** December 25, 2025  
**System:** Emergency Alert System for Non-Verbal Students
