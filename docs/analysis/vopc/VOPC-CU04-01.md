# VOPC-CU04-01 — View Critical Alerts

**Scenario:** `ESC-CU04-01`
**Use case:** `CU-04`
**Status:** Preliminary analysis model

## Participants

| Participant | Stereotype | Responsibility |
|---|---|---|
| `Farmacéutico` | Actor | Request and review alerts within their scope |
| `PantallaAlertasPriorizadas` | Boundary | Receive filters and present results |
| `ControlConsultaAlertas` | Control | Coordinate permissions, querying, and prioritization |
| `AlertaDesabastecimiento` | Entity | Represent an alert's status and priority |
| `PrediccionRiesgo` | Entity | Represent the associated predictive result |
| `InventarioActual` | Entity | Provide inventory status and coverage |
| `Medicamento` | Entity | Identify the medicine |
| `CentroSalud` | Entity | Identify the center and scope |

## Responsibilities and constraints

- The actor interacts with the boundary.
- The boundary does not decide priority or execute business rules.
- The control verifies permissions and coordinates the query.
- The alert retains references to the prediction and inventory.
- The operational classification is not confused with the model's original output.
