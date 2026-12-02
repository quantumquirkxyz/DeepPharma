# Current Inventory and Replenishment Process Audit

**Version:** 0.1
**Status:** Provisionally approved hypothetical academic model
**Date:** 2026-11-25

## 1. Objective

Determine which parts of the current medicine-management process can be
modeled as supported facts and which remain assumptions.

This document precedes approval of `UC-BUSINESS-CURRENT-01.puml`.

## 2. Reviewed Evidence

| Source | Useful evidence | Limitation |
|---|---|---|
| Initial DeepPharma context | Describes the use of Excel, semi-digital systems, SALMI, replenishment, and shortage scenarios | Project document; does not prove the actual institutional procedure |
| `Cap. 1 Refinamiento...pptx` | Defines use cases, actors, flows, and requirements | Methodological material; does not describe MINSA/CSS |
| `Capitulo 2. Análisis y Diseño...pptx` | Defines analysis modeling, BCE, and realization | Methodological material; does not describe the operational process |
| `TrabajoFinal ISA-2s26.docx` | Defines academic deliverables | Does not constitute evidence of the MINSA/CSS process |
| `PlanIS-2sem2026.docx` | Defines the course plan and assessment | Does not constitute evidence of the operational process |

## 3. Currently Supported Facts

- The project problem is medicine stockout risk.
- DeepPharma is intended to work with inventory, predictions, and alerts.
- The project distinguishes historical data from current inventory.
- SALMI appears as an existing system or target integration in the project material.
- The proposed model must distinguish the DeepPharma system from external systems.

## 4. Unapproved Assumptions

The following elements appear in the preliminary diagram but are not supported
by an institutional source or a recorded interview:

- The pharmacist directly records all stock levels.
- The pharmacy administrator has responsibilities distinct from the pharmacist.
- A central warehouse participates in the modeled flow.
- A supplier or procurement process exists with that exact interaction.
- The patient participates directly in the replenishment process.
- SALMI records or queries exactly the operations shown.
- The replenishment request follows the represented flow.
- Procurement approval and physical receipt occur as drawn.

These elements must remain hypotheses rather than business facts.

## 5. Information Gaps

Approval of the current process requires confirmation of:

1. The actual actors and roles that record inventory.
2. The system or document used at each step.
3. The frequency and owner of each record.
4. Required data and current validations.
5. Who detects low stock.
6. Who initiates, reviews, and authorizes replenishment.
7. Central-warehouse participation.
8. Supplier and procurement participation.
9. SALMI's actual participation.
10. Handling of depleted inventory.
11. The receipt and stock-update flow.
12. Evidence available for each step.

## 6. Approval Criterion

The `UC-BUSINESS-CURRENT-01.puml` model may become a baseline only when each
actor, activity, and relationship has:

- a source;
- a confirmed owner;
- an input;
- an output;
- the system or document used;
- a start condition;
- an end condition;
- validation from a stakeholder or institutional source.

## 7. Provisional academic assumptions

| ID | Assumption | Impact |
|---|---|---|
| ASM-01 | The pharmacist records or queries the center's stock | Defines the operational entry point |
| ASM-02 | The pharmacy administrator supervises inventory and replenishment | Defines administrative responsibilities |
| ASM-03 | A central warehouse participates in replenishment | Defines the process output |
| ASM-04 | A supplier or procurement process intervenes when replenishment is requested | Defines an external dependency |
| ASM-05 | SALMI or another existing system may support inventory recording | Keeps the integration as a hypothesis |
| ASM-06 | The patient is affected by stockout but does not manage replenishment | Avoids modeling the patient as an operational actor without evidence |

These assumptions are used only to build and discuss the academic model. Each must be validated or replaced before claiming that the model represents the actual institutional process.

## 8. Replacement conditions

When real evidence becomes available:

1. identify the affected assumption;
2. record the source;
3. update actors and activities;
4. review derived use cases;
5. update requirements and traceability;
6. review diagrams and scenarios;
7. record the change;
8. run the affected tests.

## 9. Current diagram status

`UC-BUSINESS-CURRENT-01.puml` remains:

> **Provisional hypothetical academic model, pending institutional validation.**

It may be used to advance the academic exercise, but it must not be presented as a claim about the actual process.
