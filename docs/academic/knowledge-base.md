# Applied academic knowledge base

**Consumers:** students, instructor, AI agents, and future implementers.  
**Source of truth:** `SRC-*` sources, the rubric, and instructor instructions.  
**Status:** operational summary; it does not replace the original sources.

## 1. Authority rule

Authority is applied in this order:

1. assignment statement and rubric;
2. explicit instructor instructions;
3. official course material;
4. RUP templates;
5. approved DeepPharma documentation;
6. bibliography;
7. external standards;
8. technical proposals from the team or agents.

If a code decision contradicts an academic instruction, the academic instruction
prevails for the submission, and the technical decision is recorded as a
separate extension.

## 2. Operational theory for this project

### Requirements and use cases

- An actor is external to the system boundary and has a goal.
- A use case expresses observable value for an actor; it is not a table, class,
  database, or internal task.
- A specification must state the goal, actors, trigger, preconditions,
  postconditions, main flow, alternates, exceptions, rules, and scenarios.
- Flows are numbered, and each alternate states the condition that activates it.

Application: the pharmacist is the primary value actor; inventory, prediction,
and alerting are internal responsibilities. The external source is a system
actor only when it interacts through a contract.

### Scenarios

A scenario is a concrete path through a use case. It must identify:

- actor;
- initial state;
- trigger;
- steps;
- data used;
- result;
- exceptions;
- applied rules.

The complete use case must not be presented as if it were a scenario.

### Object-oriented analysis and design

The realization uses explicit responsibilities:

- `<<boundary>>`: interaction with an actor;
- `<<control>>`: use-case coordination;
- `<<entity>>`: domain information and rules;
- `<<service>>`: reusable application operation;
- `<<repository>>`: access to persistence, if modeled.

The temporal sequence and communication must represent the same scenario and
equivalent messages. Under this project's convention, sequence diagrams do not
draw returns or backward arrows; responses are documented in postconditions or
in the textual flow.

### RUP architecture

The architecture separates views with distinct purposes:

- logical: responsibilities and organization;
- process: dynamic behavior and coordination;
- deployment: nodes and connections;
- data/implementation: persistence and artifacts.

A view must not mix actors with tables or confuse logical modules with physical
servers.

### Quality and testing

Test cases must derive from requirements and scenarios. A designed case is not
an executed test. Results require a date, environment, input, output, status,
and evidence. If no platform exists because none was requested, provide the
test design and expected evidence, not fabricated results.

## 3. Translation to the final project

| Concept | DeepPharma |
|---|---|
| Primary actor | Pharmacist |
| Problem | Operational stockout risk |
| Priority use case | `CU-04` View and review prioritized alerts |
| Preceding use case | `CU-03` Generate operational-risk predictions |
| External data | SALMI or public source through an adapter |
| Result | Deterministic operational-risk baseline, not a clinical decision |
| Evidence | Synthetic, public, or authorized data, always labeled |

## 4. Deliverables by follow-up

| Follow-up | Product |
|---|---|
| 1 | Use cases, six specifications, scenarios, prototypes, and traceability |
| 2 | Two realizations of CU-04, sequence, communication, classes, and responsibilities |
| 3 | Logical, deployment, and process views, and applicable patterns |

The complete documents are located in [`../Follow-ups/`](../Follow-ups/).

## 5. Maintenance rules

- Owner: DeepPharma team.
- Review: on every requirements change or instructor feedback.
- If an `SRC-*` source changes, update this summary and the register.
- If an actor, requirement, or scenario changes, review traceability and follow-ups.
- If an established technical decision changes, create or update an ADR.
- Do not copy books or convert them to Markdown; link to them from the catalog.
