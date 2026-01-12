import zlib

alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"

def encode6bit(b: int) -> str:
    return alphabet[b & 0x3F]

def append3bytes(b1: int, b2: int, b3: int) -> str:
    c1 = b1 >> 2
    c2 = ((b1 & 0x3) << 4) | (b2 >> 4)
    c3 = ((b2 & 0xF) << 2) | (b3 >> 6)
    c4 = b3 & 0x3F
    return "".join((encode6bit(c1), encode6bit(c2), encode6bit(c3), encode6bit(c4)))

def encode64(data: bytes) -> str:
    res = []
    i = 0
    ln = len(data)
    while i < ln:
        b1 = data[i]
        b2 = data[i + 1] if i + 1 < ln else 0
        b3 = data[i + 2] if i + 2 < ln else 0
        res.append(append3bytes(b1, b2, b3))
        i += 3
    return "".join(res)

diagram = """@startuml
title Emergency Alert System ER Diagram

skinparam linetype ortho
skinparam packageStyle rectangle
skinparam shadowing false

entity "User" as User {
  + id : bigint <<PK>>
  --
  username : varchar
  email : varchar
  password : varchar
  first_name : varchar
  last_name : varchar
  is_staff : boolean
  is_active : boolean
  date_joined : datetime
}

entity "Alert" as Alert {
  + id : bigint <<PK>>
  --
  type : varchar(20)
  severity : varchar(10)
  description : longtext
  location : varchar(255)
  latitude : double
  longitude : double
  timestamp : datetime
  created_by_id : bigint <<FK User.id>>
  student_name : varchar(100)
  is_acknowledged : boolean
  acknowledged_at : datetime
  acknowledged_by_id : bigint <<FK User.id>>
  response_time : interval
  resolved : boolean
  resolved_at : datetime
  resolution_notes : longtext
}

entity "Notification" as Notification {
  + id : bigint <<PK>>
  --
  alert_id : bigint <<FK Alert.id>>
  user_id : bigint <<FK User.id>>
  sent_at : datetime
  is_read : boolean
  read_at : datetime
  delivery_method : varchar(20)
  delivery_status : varchar(20)
}

/'
Crow’s foot cardinalities:
- One User creates many Alerts
- One Alert triggers many Notifications
- One User receives many Notifications
- One User may acknowledge many Alerts (optional relationship)
'/

User ||--o{ Alert : creates
Alert ||--o{ Notification : triggers
User ||--o{ Notification : receives
User ||--o{ Alert : acknowledges

@enduml"""

co = zlib.compressobj(level=9, wbits=-15)
compressed = co.compress(diagram.encode('utf-8')) + co.flush()
encoded = encode64(compressed)
print("https://www.plantuml.com/plantuml/uml/" + encoded)
