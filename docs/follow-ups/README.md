# Academic Deliverables — Follow-ups

This directory contains the three follow-ups for the DeepPharma project. The
documents describe the project as a conceptual academic model. Follow-up 1
contains six academic specifications (`CU-01`–`CU-06`); `CU-03` and `CU-04`
are the refined continuity cases for Follow-ups 2–3. The repository's code
implementation is an independent initiative and is not used as a substitute
for the course deliverables.

## Deliverables

| Follow-up | Document | Content |
|---|---|---|
| 1 | [`seguimiento-1-casos-de-uso.md`](seguimiento-1-casos-de-uso.md) | Problem, positioning, canonical actors, one general model, six academic specifications, complete scenarios, CU-03/CU-04 prototypes, and traceability; structure complete, operational validation pending |
| 2 | [`seguimiento-2-diagramas-interaccion.md`](seguimiento-2-diagramas-interaccion.md) | CU-04, `ESC-CU04-01`/`ESC-CU04-02`, composite trace to independent `ESC-CU04-03`/`ESC-CU04-04`, interaction, sequence, communication, design classes, and screens |
| 3 | [`seguimiento-3-vistas-arquitectura.md`](seguimiento-3-vistas-arquitectura.md) | Logical, deployment, and process views, and applicable patterns |

## Diagram Conventions

- Diagrams are expressed in PlantUML (`.puml`) and accompanied by their
  compiled SVG.
- Actors remain outside the system boundary.
- `<<boundary>>` represents the interface, `<<control>>` coordination,
  `<<service>>` application logic, `<<repository>>` persistence access, and
  `<<entity>>` domain information.
- Sequence and communication diagrams use the same semantic order and numbering.
  UML dashed returns are limited to list, empty, detail and persistence confirmation/error; they are not business actions.
- Entities do not communicate directly: coordination passes through
  controllers and services.

## Prototypes

The CU-03 and CU-04 SVG prototypes are conceptual visuals:

- [`prototipo-cu03.svg`](prototipos/prototipo-cu03.svg)
- [`prototipo-cu04.svg`](prototipos/prototipo-cu04.svg)

They do not represent implemented screens or real institutional data. Each links its case, scenario IDs, flow steps, rules/criteria and requirements; state names follow the canonical requirements glossary.

## Academic Sources

The instructional source available in the repository is
[`docs/academic/`](../academic/). Original binary sources referenced by the
source register are unavailable in this checkout; the source register,
consolidated requirements, use cases, traceability matrix, and feedback embedded
in the original PDFs were also used.
