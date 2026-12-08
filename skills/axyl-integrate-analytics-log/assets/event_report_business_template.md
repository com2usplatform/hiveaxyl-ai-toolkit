# <Game Name> Analytics Event Usage Guide

## Document Information

| Item | Content |
|------|------|
| Intended readers | Business, operations, and marketing staff |
| Game | <game name> |
| Target AppIDs | <AppID list> |
| As-of date | <YYYY-MM-DD> |
| Document scope | <recommendation / implementation complete / in operation> |

## At a Glance

| Events in this document | Usable | In preparation | Excluded | Needs confirmation |
|------------------|-----------|---------|------|-----------|
| <count> | <count> | <count> | <count> | <count> |

- Core collection purpose: <the user behavior or operational goal the event design makes visible>
- Currently usable scope: <the scope actually collected and verified>
- Check first: <items to confirm before making decisions or operating on this>

### Base design review

Aggregate every event template, and separate AUTO as `SDK automatic collection`.

| Total event template candidates | SDK automatic collection | Total GAME | Implementable | Existing send confirmed | Not currently implementable | Needs further review |
|----------------|----------------|-----------|-----------|----------------|------------------|----------------|
| <count> | <count> | <count> | <count> | <count> | <count> | <count> |

Total event template candidates = `SDK automatic collection + total GAME`, and total GAME must equal the sum of the four statuses that follow.

## Event Status

Record AUTO events in their dedicated list with only the event name, description, and collection ownership. Show the GAME and custom
events that are implementable or already being collected in a separate table, and group the events not implemented by reason in the
next section.

### SDK auto-collected events

| Event | Description | Collection ownership |
|--------|------|-----------|
| `<event_name>` | <event description> | SDK automatic collection |

This is collection ownership, not a guarantee of collection on every platform. Note unavailable features, missing setup, and
unverified collection separately without changing AUTO ownership or claiming those events are usable.

### GAME and custom events

| Event | User behavior or situation | Purpose | Related metrics and analyses | Collection status |
|--------|------------------|-----------|----------------|-----------|
| `<event_name>` | <when the event occurs> | <why it is needed> | <the metrics, segments, and funnels it makes visible> | <usable / in preparation / excluded / needs confirmation> |

## Events Not Implemented and Why

Do not drop AUTO events from the overall list — show them in the dedicated list in the previous section. Do not duplicate them among
the GAME non-implementation reasons here. Group the GAME events not implemented by reasons a reader can follow, rather than technical
code details, but record every eventName.

The reason categories to use are: `existing send confirmed`, `the game has no such system`, `there is no process that produces the
event`, `the send timing cannot be determined`, `the required information cannot be provided`, `SDK constraint`, `a scope decision is
needed`, `duplication risk on some AppIDs or with ingestion unconfirmed`, `additional information needs confirming`, and `deferred out of this scope at the user's request`.

### <reason category> — <count>

| Event | Status | Reason |
|--------|------|------|
| `<event_name>` | <existing send confirmed / not currently implementable / needs further review> | <why it is not implemented> |

## Per-Event Usage Guide

Write these only for GAME and custom events. For an ordinary AUTO event, record only the event name, description, and
`SDK automatic collection` ownership in the dedicated list above — do not write individual details or an information table.

### <display name> (`<event_name>`)

| Item | Content |
|------|------|
| Event description | <the user behavior and when it occurs, in non-technical terms> |
| Collection purpose | <the question this event is meant to answer> |
| Occurrence condition | <the exact occurrence condition> |
| Usage examples | <metrics, funnels, segments, campaigns, or operational analyses> |
| Collection status | <usable / in preparation / excluded / needs confirmation> |
| Target AppIDs | <break it out if the status differs by AppID> |

#### Information provided

| Information | Meaning | Data type | Example value | Analytical use | Availability |
|------|------|--------|---------|-----------|-----------|
| `<attribute>` | <the property's business meaning> | <number / string / date-time> | `<example>` | <how to classify, filter, or aggregate by it> | <provided / in preparation / not provided / needs confirmation> |

#### Cautions when interpreting

- <the possibility of duplicate occurrences, the aggregation unit, conditions under which a value is not provided, or data lag>
- For web concurrent-user heartbeats, state that browser suspension can delay sends and undercount users. Hidden tabs are not
  deliberately treated as disconnected, and missed heartbeats are not backfilled. Preserve the existing metric's user/device
  deduplication definition; do not present client heartbeats as exact server connection counts.

## Usage Scenarios

| Purpose | Events and information to use | How to check it | Assumptions and cautions |
|------|--------------------|-----------|----------------|
| <for example: find where users drop out of the tutorial> | <the eventName and its properties> | <how to build the metric, funnel, or segment> | <the collection status and interpretation conditions> |

## Items for the Owner to Confirm

- <items to decide on metric definitions, operational policy, campaign conditions, or data verification>
- <HTTP sample and actual SDK test logs, separately: report each key/period's protection verdict, basis, missing evidence,
  and remaining risk; use mixed for differing verdicts and not performed with the reason for a skipped path>
- <report ingestion separately, including logs without a guid, lookup recovery, and intentionally skipped sends>
- <test send history, cumulative (keep earlier entries): kind (HTTP sample / actual SDK run), AppIDs, eventNames sent,
  KST event-time dates, and whether the eventName list is complete>
- <record configuration choice and registration/administrator progress separately from the protection verdict;
  use the same decision table for later updates and disclosure before another run, and use aliases only>

<!-- Authoring instructions only; omit this comment from customer deliverables.
Use ../references/sample_validation.md sections 1–3 for HTTP samples and section 5 for SDK runs.
Apply its Metric protection decision to either path. Keep this skill-internal reference out of customer documents;
write only the resulting verdicts and evidence in the items above.
-->
