# Business rules

**Version:** 0.1
**Status:** Baseline proposal
**Source:** DeepPharma context, use cases and glossary

| ID | Rule | Status |
|---|---|---|
|RN-01| Only authorized sources are incorporated. | Accepted for MVP;ADR-021|
|RN-02| Each set preserves origin, version and date. | Accepted for MVP;ADR-002/008|
|RN-03| An unvalidated set cannot be used for training. | Accepted for MVP;ADR-002|
|RN-04| Data corrections create a new version. | Accepted for MVP;ADR-008|
|RN-05| A trained model is not automatically an approved model. | Accepted for MVP;ADR-009|
|RN-06| The evaluation must respect the temporal order of the data. | Accepted for MVP;ADR-017|
|RN-07| A prediction and an operational alert are different concepts. | Accepted for MVP;ADR-003|
|RN-08| Absence of data does not equal zero risk. | Proposal |
|RN-09| The thresholds of 10 and 20 days are hypotheses until they are validated. | Hypothesis |
|RN-10| An inventory update preserves history and provenance. | Accepted for MVP;ADR-002|
|RN-11| Negative quantities are not valid. | Accepted for MVP;ADR-002|
|RN-12| Alert transitions must follow an approved state machine. | Accepted for MVP;ADR-018|
|RN-13| Acknowledging an alert is not equivalent to resolving it. | Accepted for MVP;ADR-018|
|RN-14| A notification sent is not equivalent to an alert attended to. | Accepted for MVP;ADR-019|
|RN-15| SALMI is integrated using an authorized adapter and contract. | Accepted for MVP;ADR-004|
|RN-16| Simulated data must be identified as simulated. | Accepted for MVP;ADR-021|
|RN-17| Permissions are applied by role and scope. | Accepted as principle;ADR-006|
|RN-18| A user cannot elevate his or her own privileges. | Accepted as principle;ADR-020|
|RN-19| Retired versions of models retain their history. | Accepted for MVP;ADR-009|
|RN-20| Historical results are not silently changed when you change a model. | Accepted for MVP;ADR-009|
|RN-21| Public, synthetic and institutional data are distinguished. | Accepted for MVP;ADR-021|
|RN-22| An ML explanation does not prove causality. | Accepted for MVP;ADR-003|

Rules marked as proposal require stakeholder review before becoming baseline.
