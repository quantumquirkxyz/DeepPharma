# Initial RBAC matrix

**Status:** Proposal pending validation with stakeholders
**Version:** 0.1
**Source:** Catalog of actors and decisions confirmed in grill-with-docs

## 1. Purpose

Provisionally define which capabilities each human actor may exercise. This matrix guides requirements, use cases, and security; it does not replace validation of organization-provided permissions.

## 2. Capabilities matrix

| Capacity | ACT-01 System Administrator | ACT-02 Pharmacist | ACT-03 ML Engineer | ACT-04 SUS Evaluator | ACT-05 Pharmacy Manager |
| --- | ---: | ---: | ---: | ---: | ---: |
| Load historical data | Yes | No | Yes | No | No |
| Train models | No | No | Yes | No | No |
| Evaluate and register models | No | No | Yes | No | No |
| Check predictions | Yes | Yes | Yes | No | Yes |
| Update inventory | Configurable | Yes | No | No | Yes |
| Check inventory | Yes | Yes | Yes | No | Yes |
| Manage alerts | Yes | Yes | No | No | Yes |
| Run prediction on demand | Yes | Configurable | Yes | No | Configurable |
| Set up integrations | Yes | No | No | No | No |
| Manage users | Yes | No | No | No | No |
| Evaluate usability | No | Participate | No | Yes | Participate |

## 3. Provisional rules

- `ACT-01` manages configuration, users, and integrations, but is not responsible for scientific model training.
- `ACT-03` manages the model training and evaluation cycle, but does not modify operational inventory.
- `ACT-02` is the primary value actor and can update inventory, query risks, and manage alerts.
- `ACT-05` manages inventory and alerts within its pharmacy scope.
- `ACT-04` coordinates the SUS assessment; administering the survey remains an external activity unless a specific module is defined.
- Capacities marked as `Configurable` require an authorization decision before becoming regulatory requirements.

## 4. Pending validation

- Confirm real permissions by role with stakeholders.
- Determine if manual execution of predictions is allowed for the pharmacist.
- Define the pharmacy scope for `ACT-02` and `ACT-05`.
- Define segregation of duties for data, models and inventory.
- Derive authorization requirements and security test cases.

## 5. Accepted security principle

All data endpoints require authentication and authorization. Only
health/readiness and token are outside data authorization. Roles and
scopes are enforced in the backend and access is denied by default.

The audit query is also protected by role and scope. Operational users
may only view authorized operations; the complete audit remains
reserved for administrative or audit roles.
