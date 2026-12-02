# Catalog of scenarios

**Version:** 0.1
**Status:** Initial traceability catalog
**Source:** specifications`CU-01`to`CU-19`and`SRC-06`

| ID | Use case | Type | Description | Test |
|---|---|---|---|---|
|ESC-CU01-01|CU-01| Main | Register a valid history file |CP-CU01-01|
|ESC-CU01-02|CU-01| Exception | Reject unsupported format |CP-CU01-02|
|ESC-CU01-03|CU-01| Alternate | Record data from external source available |CP-CU01-03|
|ESC-CU01-04|CU-01| Exception | Manage external source not available |CP-CU01-04|
|ESC-CU02-01|CU-02| Main | Reproducible training with valid data |CP-CU02-01|
|ESC-CU02-02|CU-02| Exception | Reject information leak |CP-CU02-02|
|ESC-CU02-03|CU-02| Exception | No model meets the minimum criterion |CP-CU02-03|
|ESC-CU02-04|CU-02| Alternate | Register recommended model pending approval |CP-CU02-04|
|ESC-CU03-01|CU-03| Main | Successful scheduled generation |CP-CU03-01|
|ESC-CU03-02|CU-03| Alternate | Authorized manual execution |CP-CU03-02|
|ESC-CU03-03|CU-03| Exception | Insufficient data for an entity |CP-CU03-03|
|ESC-CU03-04|CU-03| Exception | Lack of approved model |CP-CU03-04|
|ESC-CU03-05|CU-03| Exception | Failure with previous prediction available |CP-CU03-05|
|ESC-CU04-01|CU-04| Main | Consult critical alerts |CP-CU04-01|
|ESC-CU04-02|CU-04| Alternate | Check without results |CP-CU04-02|
|ESC-CU04-03|CU-04| Alternate | Review alert detail |CP-CU04-03|
|ESC-CU04-04|CU-04| Alternate | Acknowledge an alert |CP-CU04-04|
|ESC-CU04-05|CU-04| Exception | Check outdated prediction |CP-CU04-05|
|ESC-CU04-06|CU-04| Alternate | Export filtered alerts |CP-CU04-06|
|ESC-CU05-01|CU-05| Main | Register valid update |CP-CU05-01|
|ESC-CU05-02|CU-05| Exception | Reject negative amount |CP-CU05-02|
|ESC-CU05-03|CU-05| Alternate | Consult inventory by center and medication |CP-CU05-03|
|ESC-CU05-04|CU-05| Exception | Resolve concurrency conflict |CP-CU05-04|
|ESC-CU05-05|CU-05| Alternate | Receive data via external adapter |CP-CU05-05|
|ESC-CU06-01|CU-06| Main | SUS assessment completed |CP-CU06-01|
|ESC-CU06-02|CU-06| Exception | Incomplete answers |CP-CU06-02|
|ESC-CU06-03|CU-06| Exception | Insufficient sample |CP-CU06-03|
|ESC-CU06-04|CU-06| Alternate | Finding associated with a screen |CP-CU06-04|
|ESC-CU07-01|CU-07| Main | Successful validation |CP-CU07-01|
|ESC-CU07-02|CU-07| Exception | Missing required columns |CP-CU07-02|
|ESC-CU07-03|CU-07| Exception | Duplicate and null data |CP-CU07-03|
|ESC-CU07-04|CU-07| Alternate | Revalidation of corrected version |CP-CU07-04|
|ESC-CU08-01|CU-08| Main | Successful reproducible preprocessing |CP-CU08-01|
|ESC-CU08-02|CU-08| Exception | Unvalidated set lock |CP-CU08-02|
|ESC-CU08-03|CU-08| Exception | Rejection due to information leak |CP-CU08-03|
|ESC-CU08-04|CU-08| Alternate | Reprocessing with new version |CP-CU08-04|
|ESC-CU09-01|CU-09| Main | Complete sync successful |CP-CU09-01|
|ESC-CU09-02|CU-09| Alternate | Incremental synchronization |CP-CU09-02|
|ESC-CU09-03|CU-09| Alternate | Using the mock adapter |CP-CU09-03|
|ESC-CU09-04|CU-09| Exception | External source not available |CP-CU09-04|
|ESC-CU09-05|CU-09| Exception | Incompatible response |CP-CU09-05|
|ESC-CU10-01|CU-10| Main | Successful evaluation of a model |CP-CU10-01|
|ESC-CU10-02|CU-10| Alternate | Comparison of candidate models |CP-CU10-02|
|ESC-CU10-03|CU-10| Exception | Information leak detection |CP-CU10-03|
|ESC-CU10-04|CU-10| Exception | Underperformance |CP-CU10-04|
|ESC-CU10-05|CU-10| Alternate | Metrics by segment |CP-CU10-05|
|ESC-CU11-01|CU-11| Main | Approve evaluated model |CP-CU11-01|
|ESC-CU11-02|CU-11| Exception | Incomplete report |CP-CU11-02|
|ESC-CU11-03|CU-11| Alternate | Remove current model |CP-CU11-03|
|ESC-CU11-04|CU-11| Alternate | Replace model preserving history |CP-CU11-04|
|ESC-CU12-01|CU-12| Main | Consult local explanation |CP-CU12-01|
|ESC-CU12-02|CU-12| Alternate | Consult model metadata |CP-CU12-02|
|ESC-CU12-03|CU-12| Alternate | Consult prediction with retired model |CP-CU12-03|
|ESC-CU12-04|CU-12| Exception | Explanation not available |CP-CU12-04|
|ESC-CU13-01|CU-13| Main | Consultation by center and medication |CP-CU13-01|
|ESC-CU13-02|CU-13| Alternate | Query without results |CP-CU13-02|
|ESC-CU13-03|CU-13| Exception | Outdated data query |CP-CU13-03|
|ESC-CU13-04|CU-13| Alternate | History query |CP-CU13-04|
|ESC-CU13-05|CU-13| Exception | Unauthorized scope |CP-CU13-05|
|ESC-CU14-01|CU-14| Main | Detail with complete evidence |CP-CU14-01|
|ESC-CU14-02|CU-14| Exception | Outdated prediction |CP-CU14-02|
|ESC-CU14-03|CU-14| Alternate | Linked explanation |CP-CU14-03|
|ESC-CU14-04|CU-14| Exception | Unauthorized access |CP-CU14-04|
|ESC-CU15-01|CU-15| Main | Acknowledge alert |CP-CU15-01|
|ESC-CU15-02|CU-15| Alternate | Escalate alert |CP-CU15-02|
|ESC-CU15-03|CU-15| Alternate | Register external replacement action |CP-CU15-03|
|ESC-CU15-04|CU-15| Alternate | Resolve alert |CP-CU15-04|
|ESC-CU15-05|CU-15| Exception | Invalid transition |CP-CU15-05|
|ESC-CU16-01|CU-16| Main | Critical notification delivered |CP-CU16-01|
|ESC-CU16-02|CU-16| Alternate | Alert visible on dashboard |CP-CU16-02|
|ESC-CU16-03|CU-16| Exception | External service not available |CP-CU16-03|
|ESC-CU16-04|CU-16| Alternate | Retry without duplication |CP-CU16-04|
|ESC-CU16-05|CU-16| Exception | Recipient not configured |CP-CU16-05|
|ESC-CU17-01|CU-17| Main | Alert report by center |CP-CU17-01|
|ESC-CU17-02|CU-17| Main | Inventory report by period |CP-CU17-02|
|ESC-CU17-03|CU-17| Exception | Report without data |CP-CU17-03|
|ESC-CU17-04|CU-17| Alternate | Authorized export |CP-CU17-04|
|ESC-CU17-05|CU-17| Exception | Rejection by area |CP-CU17-05|
|ESC-CU18-01|CU-18| Main | Create pharmacist user |CP-CU18-01|
|ESC-CU18-02|CU-18| Alternate | Assign scope by center |CP-CU18-02|
|ESC-CU18-03|CU-18| Alternate | Deactivate user |CP-CU18-03|
|ESC-CU18-04|CU-18| Exception | Reject elevation of privileges |CP-CU18-04|
|ESC-CU19-01|CU-19| Main | Configure mock adapter |CP-CU19-01|
|ESC-CU19-02|CU-19| Alternate | Test source without activating it |CP-CU19-02|
|ESC-CU19-03|CU-19| Main | Activate authorized source |CP-CU19-03|
|ESC-CU19-04|CU-19| Alternate | Rotate credentials |CP-CU19-04|
|ESC-CU19-05|CU-19| Exception | Incompatible contract |CP-CU19-05|

## 2. Rules

- A scenario describes a specific path, not the entire use case.
- Main, critical and exception scenarios have priority for testing.
- Each scenario must derive from a numbered flow of its use case.
- Identifiers are stable and are not reused.
