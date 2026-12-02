# VOPC-CU05-01 — Record Valid Inventory Update

**Scenario:** `ESC-CU05-01`
**Use case:** `CU-05`
**Status:** Preliminary analysis model

## Participants

| Participant | Stereotype | Responsibility |
|---|---|---|
| `Pharmacist` | Actor | Initiate the update and provide the data |
| `InventoryUpdateScreen` | Boundary | Capture data and display validation results |
| `InventoryManagementControl` | Control | Coordinate validation, recording, and updating |
| `Medicine` | Entity | Provide medicine identity and rules |
| `HealthCenter` | Entity | Provide center identity and scope |
| `CurrentInventory` | Entity | Maintain the current quantity and inventory status |
| `InventoryRecord` | Entity | Represent the historical update |

## Responsibilities and constraints

- The actor interacts with the boundary, not directly with entities.
- The boundary captures and presents; it does not contain business rules.
- The control coordinates the use case.
- Entities represent domain information and rules.
- Technical persistence and adapters will be introduced in design, not in this VOPC.
