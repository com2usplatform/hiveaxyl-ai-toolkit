# <Game Name> Analytics Event Development Specification

## Document Information

| Item | Content |
|------|------|
| Intended readers | Developers |
| Game | <game name> |
| SDK | <Hive SDK v4 or Hive Axyl> |
| Implementation platform | <SDK v4 environment / Axyl Unity / Axyl browser JavaScript or TypeScript> |
| SDK installation and version | <SDK v4: per-environment dependencies/plugins and versions; Axyl Unity: UPM source (scoped registry / developer-supplied local file:) and resolved version, or `unconfirmed`; Axyl JavaScript: npm (registry or release .tgz) or script bundle and its exact version; or `unsupported installation source` with the source (for example a Git URL) when the gate failed> |
| Target AppIDs | <AppID list> |
| As-of date | <YYYY-MM-DD> |
| Implementation scope | <recommendation only / selected implementation / full implementation> |

## Event Status

Show every event template in the lists below. Record AUTO events in their dedicated list with only the event name, description, and
collection ownership. Record the design judgment and implementation status for GAME and custom events, and regroup the GAME events
you will not implement by reason under `Events not implemented and why`.

| Total event template candidates | SDK automatic collection | Total GAME | Implementable | Existing send confirmed | Not currently implementable | Needs further review |
|----------------|----------------|-----------|-----------|----------------|------------------|----------------|
| <count> | <count> | <count> | <count> | <count> | <count> | <count> |

Total event template candidates = `SDK automatic collection + total GAME`, and total GAME must equal the sum of the four statuses
that follow. When AUTO enrichment was reviewed, show the original `SDK automatic collection` status together with `AUTO enrichment exception`.

### SDK auto-collected events

| eventName | Description | Collection ownership |
|-----------|------|-----------|
| `<event_name>` | <description_ko> | SDK automatic collection |

Collection ownership comes from the shared event definition. Separately note target-platform applicability and actual ingestion
status for unsupported/unconfigured or unverified AUTO events; this list alone is not proof that they are collecting.

### GAME and custom events

| eventName | Kind | Category | Description | Trigger | Design judgment | Implementation status |
|-----------|------|----------|------|--------|-----------|-----------|
| `<event_name>` | <event template / company-specific custom / repository-unique custom> | <category> | <description_ko> | <occurrence condition> | <implementable / existing send confirmed / not currently implementable / needs further review> | <not implemented / implemented / no additional implementation / deferred> |

## Common Send Rules

- payload structure: flat JSON
- Required properties sent directly by the SDK integration: <required properties per SDK>
- Runtime diagnostics: trace the SDK call and actual ingestion by `eventName` and `guid`
- Expected `_dataSource`: <custom_sdk or axyl_custom_sdk>
- Analytics eventTime ingestion range: past 10 years through future 1 year; HTTP simulation has its own narrower input limit

### SDK auto-collected properties

| Property | SDK value source | Included in the game payload | Verification status |
|------|-------------|------------------------|-----------|
| `<attribute>` | <SDK configuration, header, session, and so on> | <omitted by default / included by per-SDK send rules / included by explicit user choice> | <confirmed / unconfirmed> |

Axyl records the top-level columns `appId` and `userId`, plus `deviceId`, `aud`, `subjectType`, `clientIp`, `country`,
`os`, `sdkVer`, `osVer`, `lang`, `userAgent`, `traceparent`, and `sessionId` in hiveAttributes, as the headers sent them. The
pipeline adds `_dataSource`, `_geoIpCountry`, `_clientIp` (last octet masked to 0), `_market`, and `_os` on top. When the definition requires `os`, `lang`, or `country`, record which
the user chose: the hiveAttributes value, or a direct send from the game into eventAttributes.
For v4, write this based on the
auto-collected properties in the SDK v4 flow <!-- references/flow_sdk_v4.md of axyl-integrate-analytics-log -->. In JavaScript,
X-Platform is fixed to `WebGL` and the SDK sends no market. Direct enrichment, if chosen, uses `os: "WebGL"`, `market: "DIRECT"`.
Do not assert that every optional Unity header exists in JavaScript; fill the table from confirmed sources/ingestion.
For an AUTO property explicitly chosen for direct sending, record that choice, the confirmed game value source, and the
SDK overwrite/source behavior. Include the property in the payload example when the game actually sends it; omit properties
left to automatic collection. Keep the selected SDK's required-property handling unchanged, including no direct duplication
of SDK-managed required identifiers. Describe the implemented payload rather than marking every automatic property as omitted.

## Event Details

Write these only for GAME, company-specific custom, repository-unique custom, and AUTO enrichment exceptions. For an ordinary AUTO
event, record only the eventName, description, and `AUTO` collection ownership in the status list above — do not write detailed
properties, example values, or a payload.

### `<event_name>`

| Item | Content |
|------|------|
| Kind | <event template / company-specific custom / repository-unique custom> |
| Category | <category> |
| Description | <description_ko, or a description based on repository evidence> |
| Collection ownership | <GAME / AUTO / AUTO enrichment exception> |
| Baseline event | <whether it is baseline> |
| Trigger | <the exact occurrence condition and send timing> |
| Insertion point | `<repo-relative-path>:<line> - <function>` |
| Design judgment | <SDK automatic collection / implementable / existing send confirmed / not currently implementable / needs further review> |
| Implementation status | <automatically collected / not implemented / implemented / no additional implementation / deferred> |

#### Properties

| Property | Data type | Collection ownership | Description and value convention | Example value | Value source | Implementation status |
|------|--------|-----------|--------------|---------|---------|-----------|
| `<attribute>` | <INT / STRING / TIMESTAMP> | <GAME / AUTO> | <desc_ko> | `<example>` | `<path>:<line> - <variable/function>` | <connected / unconnected / not applicable> |

#### Payload example

Write this only for GAME or an AUTO enrichment exception. Mark an ordinary AUTO event as SDK automatic collection and do not build a
game payload. For Axyl, also include the required properties the integration sends directly (`deviceId`, `eventTime`,
`identifierProvider`; see Common Send Rules) with example values. Omit the lines marked Axyl only for v4.

```json
{
  "eventName": "<event_name>",
  "guid": "<uuid>",
  "eventTime": "<RFC 3339; Axyl only>",
  "deviceId": "<device id; Axyl only>",
  "identifierProvider": "<hive; Axyl only>",
  "<attribute>": "<example>"
}
```

#### Duplicate and ingestion check

| AppID | Existing code | Recent ingestion | Judgment |
|-------|-----------|-----------|------|
| `<app_id>` | <present / absent / unconfirmed> | <present / absent / unconfirmed (own test sends excluded) / unconfirmed (lookup failed) / not performed> | <new / new (user confirmed no existing send) / duplicate / partially collected / needs further review / additional send (user-specified) / not performed (code-only check)> |

When the range was shortened for this skill's own test sends, state the covered and excluded dates next to the value.
If recent ingestion is unconfirmed (own test sends excluded or lookup failed) and no active send code is found, record `needs further review` for duplication risk
and the missing evidence, unless the user confirmed there is no existing send (then `new (user confirmed no existing send)`, with the unconfirmed
dates) or explicitly chose an additional send (then `additional send (user-specified)`, classified `implementable` with the
disclosed duplication); do not mark the pair `new` merely because the repository has no sender.

#### Runtime check

- Send attempt log: `[HiveAnalytics] stage=attempt eventName=<event_name> guid=<guid>`
- SDK result log: <the log to check, or the SDK result contract>
- Actual ingestion check: query by AppID, eventName, and time, then match `eventAttributes.guid`

#### Items needing further review

- <value sources, SDK APIs, call timing, or items to check after the build>

## Events Not Implemented and Why

Group them by reason and record every event in each group, with none omitted. Classify anything you could not confirm in the code as
`needs further review`, and do not conclude that a system or flow does not exist.

The reason categories to use are: `existing send code confirmed`, `recent actual ingestion confirmed`, `existing send confirmed by the user (deployed or server path)`, `no target system`, `no event
occurrence flow`, `no available send point`, `no way to obtain a required value`, `SDK constraint`, `a policy or scope decision is
needed`, `duplication risk on some AppIDs or with ingestion unconfirmed`, `system, flow, insertion point, value source, or SDK API to be confirmed`, and
`deferred out of this scope at the user's request`.

### <reason category> — <count>

| eventName | Status | Specific reason | Evidence |
|-----------|------|-----------|------|
| `<event_name>` | <existing send confirmed / not currently implementable / needs further review> | <the specific reason this event is not implemented> | <the query result or code location> |

## Verification Results

| Verification item | Result | Evidence and how it was checked |
|-----------|------|----------------|
| Static checks and compilation | <passed / failed / not performed> | <the command, or why it was not performed> |
| SDK call diagnostics | <implemented / not implemented> | <the log location and how to check it> |
| Sample configuration plan and progress | <metric exclusion / metric start date / no configuration change / not performed> | <target project, approved changes, registered settings, CSV hand-off or administrator action pending; or why no configuration plan was selected> |
| Sample send | <ingested / quarantine suspected (no row in a successful lookup; payload matches a known quarantine reason) / ingestion unconfirmed (lag and quarantine not distinguished) / ingestion unconfirmed (lookup failed) / send failure / not performed> | <AppID, eventName, KST event-time date, the guid and the send response; the matched quarantine reason if used; or why it was not performed> |
| HTTP sample: metric protection | <protected / counted in the metrics / protection unconfirmed / mixed / not performed> | <per-sample alias and event-time period, basis, evidence or missing evidence, and remaining risk> |
| Actual game build | <performed / not performed> | <the result, or how to check it on the built client> |
| Actual SDK run: ingestion | <ingested / ingestion unconfirmed (lag and quarantine not distinguished) / ingestion unconfirmed (lookup unavailable) / ingestion unconfirmed (lookup failed) / ingestion unconfirmed (run not isolated) / ingestion unconfirmed (result truncated) / skipped (session changed; not sent) / skipped (adapter retired; not sent) / send failure / not performed / mixed: list each guid's and each date, key alias, and event scope's status and reason> | <target AppIDs, KST event-time dates (or run dates confirmed to bound them), and eventNames sent (from the diagnostic lines); per guid: stage, result kind and code; unmatched guids; missing/failed lookup when applicable; matched quarantine reason if any> |
| Actual SDK run: metric protection | <protected / counted in the metrics / protection unconfirmed / mixed / not performed> | <per-key alias and event-time period, basis, evidence or missing evidence, and remaining risk> |
| Browser runtime (JavaScript only) | <passed / failed / not performed / not applicable> | <initialization/SSR, session attribution, CSP, app guid diagnostics, storage fallback, heartbeat hidden/resume and multi-tab checks> |
| Adapter lifecycle wiring (JavaScript only) | <verified / wiring defect / unconfirmed / not performed / not applicable / mixed: list each path's verdict> | <affected path/guid; caller, listener cleanup and replacement evidence; an adapter_retired skip establishes no send, not correct wiring; missing evidence or defect impact> |

For the HTTP sample protection and actual SDK run rows, when keys or guids differ in status write `mixed` and list each one; do not write a single
`ingested` or `protected` while any key, period, or guid is in another state.
Use local aliases such as `QA device A` for keys. Never write actual deviceIds, partial identifiers, hashes, or an
alias-to-identifier mapping into this report. Actual device/account identifiers may be saved only in the separately approved exclusion CSV.
Per-event diagnostic guids may still be recorded in the ingestion row; they are not device aliases.
<!-- Authoring instructions only; omit this comment from customer deliverables.
Use ../references/sample_validation.md sections 1–3 for HTTP samples and section 5 for SDK diagnostic tracking,
lookup recovery, and guid-less ingestion evidence; quarantine reasons are in ../references/send_event_rule.md section 7. Derive protection for either path only from its Metric protection
decision, including updates and re-run disclosures. For a skipped path, use not performed with the reason, and keep
any configuration progress separate. Record the verdict and evidence in the rows above; do not copy skill-internal
links or these instructions into the customer document.
-->

### Test send history

Cumulative across runs: when updating this document, keep every earlier row and append new ones; never overwrite or delete them.

| Kind | AppIDs | eventNames sent | KST event-time dates | eventName list complete |
|------|--------|-----------------|----------------------|-------------------------|
| <HTTP sample / actual SDK run> | <AppIDs> | <eventNames> | <first–last date> | <yes / partial (diagnostic lines missing, for example after a reload)> |

## Remaining Items to Confirm

- <items that development or QA must confirm or decide>
