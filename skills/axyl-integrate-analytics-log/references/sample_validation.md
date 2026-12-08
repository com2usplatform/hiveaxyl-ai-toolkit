# Sample Send Verification

This document defines the procedure for verifying the send contract with `run_etl_simulation` after the code review, and for
preventing the sample data from contaminating metrics. This tool uses the HTTP receiving path and does not verify the game SDK's
actual execution.

This distinction also applies to browser JavaScript/TypeScript. The SDK ingestion eventTime range (past 10 years through
future 1 year) does not widen this HTTP tool's documented ±31-day input limit. Keep the tool contract unchanged.

## 1. Dry-run

1. Confirm an `org_idx` that can access the target project through PROJECT_ID_GATE, and build the final sample payload with
   `run_etl_simulation(org_idx, dry_run=true)`. The server checks the real `app_id`'s `appid_group`, so company permissions alone
   cannot send to another project.
2. If there are several samples or several AppIDs, reuse the first dry-run's `userId` and `deviceId` in the later calls.
3. Put the event definition's properties and the diagnostic `guid` in `event_attribute`. Do not duplicate required properties or reserved words.
4. Generate the `guid` as a test UUID string once and use the same one for both the dry-run and the actual send.

The sample payload's required properties follow these rules.

| Property | Sample value rule |
|------|-------------|
| userId | A test value the tool generates: `user_` and a unique UUID as 32 lowercase hex digits without hyphens |
| deviceId | A test value the tool generates: `device_` and the same 32 hex digits as userId |
| identifierProvider | Fixed to `hive` |
| appId | The real AppID confirmed in the organization and project context. No dummies or placeholders |
| eventTime | The current time the tool generates in RFC 3339, including the time zone |
| eventName | The real event name to verify. No dummies or placeholders |

## 2. Preventing sample metric contamination

After obtaining the dry-run's test identifiers, query the current configuration with `list_except_users` and `list_start_dates`.
Query them regardless of administrator status, and first report whether the test identifier or the target project is already protected.

Present the following options before the actual send.

1. A released, live project: register the test identifier as a user excluded from metrics
2. A pre-launch project: register the actual metric aggregation start date
3. Proceed without a configuration change

If the user has not stated the project's status, do not guess whether it has launched.

### Users excluded from metrics

- First check whether the same project and identifier are already registered.
- Registering either `userId` or `deviceId` excludes the user from every metric, so by default propose just the test `userId`.
  For an actual game SDK run (v4 or Axyl) this default does not cover pre-login events; follow section 5 instead.
- Use `appid_group`, not the AppID, for the project value in the configuration.
- An administrator shows the retroactive impact and the value to register, obtains separate approval, and then calls `regist_except_users`.
- After registering, confirm it took effect with `list_except_users`. Do not retry automatically.
- A non-administrator can hand an administrator an exclusion CSV made with this skill's generation script and CSV template
  (`scripts/create_exclude_user_csv.py`, `assets/exclude_user_template.csv`). Repeat `--identifier-value` to write several
  identifiers of the same type into one file, such as every test deviceId from an actual SDK run (section 5).
  **Ask first:** show the test identifier to be written and the output path, and create the file only after the user agrees.
  Without agreement, give the same values in the reply for the user to pass on. Do not use an existing file or real user identifiers.
- The default path is `docs/analytics/exclude_users_<timestamp>.csv`, but it is a hand-off file, not part of the code change:
  tell the user not to commit it (add it to `.gitignore` or delete it after handing it over), and offer another path under
  the working directory if they prefer.
- Run the script from the client repository root. It allows only `.csv` output below the current working directory, never
  overwrites an existing file or symlink, and rejects spreadsheet-formula prefixes, control characters, the shared fallback
  deviceIds `"0"` and `"unknown"`, and the pre-login userId `"0"`.
- A valid identifier can start with a rejected prefix (for example a base64 DeviceKey starting with `+` or `-`). Do not alter
  the value to get past the check; give that value in the reply for the user to pass to the administrator instead. The
  script writes no file if any value is rejected, so regenerate the CSV with the remaining values, again after the user
  agrees to its content and path, and make sure every valid identifier reaches the administrator through one of the two
  routes. A shared fallback deviceId (`"0"` or `"unknown"`) or the pre-login userId `"0"` is rejected on purpose: do not pass
  it to the administrator; use a confirmed QA project or disclose the risk with the Metric protection decision below.

By default, a non-administrator holds the actual sample send until an administrator's change is confirmed. It can proceed if the
user understands the remaining contamination risk and approves separately; note that an exclusion setting applies retroactively
even if registered afterwards.

### Metric start date

- Propose this only for a pre-launch project. If it is released and live, point to users excluded from metrics instead.
- Do not use the current time or the sample send time as the start date.
- Have the actual launch or aggregation start time confirmed in `YYYY-MM-DDTHH:mm:ss` format in the company's time zone.
- An administrator shows the existing value, the new value, and the project-wide metric impact, obtains separate approval, then
  calls `regist_start_dates` and re-queries.
- A non-administrator compiles the organization name, project name, `appid_group`, current value, requested start date, and time
  zone, and asks an administrator. Do not create a CSV for start-date registration.

## 3. The actual sample send

Show the final payload, the configuration result, and any remaining contamination risk, and obtain separate approval for a
`dry_run=false` send. Approval of a configuration change does not stand in for approval to send.

After approval, send only 1–2 samples. Reuse the dry-run's `userId`, `deviceId`, `eventTime`, `guid`, and `confirmation_token`
exactly as given, and pass the same `org_idx`. Do not display the token to the user, and if the payload, organization, project, or
environment changes, or the token expires, start again from the dry-run. When an exclusion was already registered or handed over
for the earlier test `userId`/`deviceId`, pass those same values into the new dry-run so the exclusion still covers the sample; if the
new payload's identifiers differ from the excluded ones, stop and redo the exclusion step.
To check ingestion of the HTTP sample (including after `row=null`), query `query_adhoc` with the AppID, eventName, and
`filters` set to the dry-run's test `userId` (or `deviceId`) with `limit=100`. Those test identifiers are unique, so the
sample's rows are found even for a high-volume live event.
Report the results with these distinguished.

For the HTTP sample, report `quarantine suspected` only when a successful `query_adhoc` lookup by the test `userId` (or
`deviceId`) returned no row and the dry-run payload matches a quarantine reason in
`send_event_rule.md` section 7. The send response has no quarantine indicator,
the MCP tools cannot query quarantined rows, and a rejection code or `row=null` alone does not establish it; a failed lookup
is `ingestion unconfirmed (lookup failed)`. For an actual SDK run, follow section 5. Otherwise keep the send response separate
from ingestion unconfirmed.

- The send API response
- Confirmation of normal ingestion
- The possibility of quarantine
- Ingestion lag or a verification failure
- The validity of the target dimensions
- Metric-protection status, evidence, and remaining contamination risk from the
  [Metric protection decision](#metric-protection-decision), using the exact dry-run identifiers and eventTime.
  For a skipped sample, report `not performed` with the reason; keep configuration progress separate.

`run_etl_simulation` does not verify the SDK's auto-collected properties or the real SDK `dataSource`. The expected `dataSource` to
check with `query_adhoc` after an actual game SDK send is `custom_sdk` for v4 and `axyl_custom_sdk` for Axyl. If there is no row,
do not conclude failure immediately — distinguish the send response, the possibility of quarantine, and ingestion lag.

Do not judge whether AUTO events and the SDK's auto-collected properties are actually collected from this HTTP sample result.
Record a confirmed status only when `query_adhoc` was queried against the actual game client's execution time and AppID.

For real SDK logs, query by AppID and eventName for each KST date of the run separately (`start_date` = `end_date`; both
dates when the run crosses midnight KST) with `limit=100` (the default is 10, which can hide the test rows), then match the
returned rows' `eventAttributes.guid` against the guid in the client log. `query_adhoc.filters` supports only top-level
columns, so do not put the guid directly in the filters. If the event can have more than 100 rows on a single KST date, use
the `filters.deviceId` lookup in section 5.

## 4. When no send is made

The verification step can end even if the user does not approve the actual send or it cannot be performed due to permission or
environment problems. Record `not performed` with the reason, the scope of the static verification, and the remaining actual SDK
verification items in the result document.

## 5. Actual SDK verification

The HTTP sample (and, for JavaScript, typecheck/build) does not exercise the SDK's auto-collected values, session attribution, or
the client runtime. Use the actual client/AppID when SDK runtime verification is in scope; real test event sending requires the
same explicit contamination assessment and approval as other actual samples. Running the game client, a browser click, or a test
command that emits real Analytics logs is a send, not a read-only preview. Do not exclude a shared fallback deviceId `"0"` /
`"unknown"` or an anonymous pre-login userId as though it were a unique test identity, since that can exclude unrelated users.
If a unique exclusion cannot isolate the test, use a confirmed QA project or disclose the risk before separate send approval.

### Metric protection decision

Use this table as the sole metric-protection decision rule for an actual SDK run or an HTTP sample from sections 1–3,
including reports, later status updates,
and the disclosure before another run. The configuration choice in section 2 determines which changes are authorized;
`no configuration change` means no new registration, not that existing protection is absent.

For HTTP samples, use the exact dry-run payload's test identifiers and eventTime; the SDK-specific identifier collection
steps below do not apply to HTTP samples. For a skipped send, report `not performed` rather than an actual-run protection verdict.

Decide per test key and event-time period in the confirmed project. Keep protection separate from send disposition and
ingestion: `ingested` does not prove protection, and missing ingestion evidence does not invalidate independently verified
start-date protection. Use actual event occurrence times; use a run interval only when it is known to bound those times.

| Confirmed evidence for the key/period | Protection status | Basis and report detail |
| --- | --- | --- |
| A registered metric start date covers the period: all event times are strictly before it, after conversion using the confirmed company time zone | `protected` | Basis: metric start date; record the covered period and comparison evidence |
| The confirmed test identifier (HTTP: exact dry-run payload; SDK: ingested identifier) is associated with an exclusion shown by `list_except_users` for this project | `protected` | Basis: identifier exclusion; use a local key alias in the report |
| Every applicable protection source is confirmed absent or not covering this key/period | `counted in the metrics` | Basis: no applicable protection; record the configuration checks and any time comparison |
| Neither protection nor absence of all applicable protection can be established | `protection unconfirmed` | State the missing evidence, such as an identifier never obtained, a lost alias association, unknown time zone/event times, or a failed configuration lookup |

A confirmed covering source is sufficient for `protected`, even if the other source cannot be assessed. A start date at or
before an event time does not cover that event; still check identifier exclusion before deciding it is counted. Do not infer
`counted in the metrics` from a missing identifier, unknown time zone, failed lookup, or the configuration choice alone.
CSV hand-off and a prior label without a recoverable identifier association are not confirmation of identifier coverage.
Confirmed absence of exclusion entries for this project can establish absence of that protection even if the test identifier
is unknown; entries for other projects do not cover this run. Entries for this project cannot establish a match or non-match
without the necessary identifier association. Shared fallback identifiers cannot be registered
to isolate a test; assess start-date coverage and the remaining evidence through the same table.

When keys or periods differ, report `mixed` and list each one's status, basis, and evidence. Do not generalize one key's
registration or one protected period to the whole run. Keep registration progress (for example pending administrator action)
as a separate detail, not another protection status. Recheck configuration after an approved change or when the user reports
administrator action, then apply this table again; settings can protect earlier data retroactively. If evidence cannot be
recovered, finish with the supported status and remaining risk rather than waiting indefinitely or rerunning the SDK.

### Excluding the test identifier (all SDKs)

Usually the user runs the built client and copies from the app's own diagnostic log only the values this section needs. When
the agent itself runs an approved test command that sends real logs, read the same values from that command's output. The values
are: each send's diagnostic log lines as the adapter wrote them (eventName, guid, stage, reason, result kind and codes, error
name, traceId, and deviceIdFallback; send_event_rule.md section 6); every identifier the diagnostic below printed (one per
client initialization) when it is used; and the run's start and end time. For a JavaScript browser run, ask the user
beforehand to turn on the console's log preservation (for example Preserve log) or to copy the log before any reload, and
afterwards to say whether the page was reloaded or several tabs were used. A JavaScript key changes on reload only when
browser storage was unavailable, which the agent usually cannot confirm afterwards. If lines from before a reload or from
another tab were not captured, record the missing key evidence and apply the Metric protection decision above to that
part of the run; do not assume it shares another key's registration. Do not
ask for full logs, tokens, or payloads, and do not write them to files.

- The account userId is not known before login (Axyl fills `"0"`; v4 fills it in the SDK), so section 2's default userId-only
  exclusion does not cover pre-login events. Exclude the QA device's deviceId instead. Post-login events carry the same
  deviceId; do not also register the userId.
- Register the deviceId taken from the ingested rows. A value read on the client is never registered directly; it is only a
  lookup key (below). An exclusion applies retroactively (section 2), and the ingested top-level deviceId is exactly the value
  the exclusion matches. After the run, find the test rows by matching the client log's guids (section 3) and register
  every distinct deviceId among them. This also covers a key that changed during the run, such as a JavaScript in-memory key
  after reload, but only once the rows for each key have arrived: track which guids are still unmatched (see the pending
  rule below).
- When guid matching cannot find the rows, narrow the lookup with `filters.deviceId` instead. This applies to a high-volume
  event whose test rows can fall outside query_adhoc's 100-row, date-only result, and to a send without a game guid (v4
  `sendUserEntryFunnelsLogs`). Use the identifier the client exposes, read through a temporary QA diagnostic, and only through
  an API confirmed in the installed SDK's declarations or official documentation; do not guess an API. Examples: Axyl Unity's
  app-managed DeviceKey, JavaScript `axyl.auth.deviceKey()`, or v4 `AuthV4.getPlayerInfo()`'s `did` (the same value the v4 SDK
  ingests as the top-level deviceId). It is only a lookup key: register the top-level deviceId of the rows the lookup returns
  over the run's KST date range, including both dates if the run crosses midnight KST. When the test event's rows exist
  under that key, query with that eventName, `filters.deviceId`, and `limit=100` for each KST date of the run separately
  (`start_date` = `end_date`), and match by guid where the send carries one. If a single date returns 100 rows and the
  required test row is not found, apply "Status for a 100-row result" below. Record the possible 100-row cutoff; do not
  infer lag or quarantine from the missing row alone. Keep individually confirmed ingestion evidence for rows already matched. When the key may have
  no rows of the test event (every test send under it failed, or it sent only AUTO, module, and existing game logs), omit
  `event_name` and use `dimension_names=["deviceId"]` with `filters.deviceId` (range at most 14 days including the end date):
  `event_rows` above 0 confirms that the key has ingested rows in that range, not that this run's logs arrived; the
  returned deviceId value is the one to register, and each
  value lists up to 10 event names it appeared in. This is an ingestion check for the exclusion, not evidence that an event
  is implemented. An empty result for the test eventName under such a key is not evidence of ingestion lag. The diagnostic prints the identifier at every
  client initialization, because a JavaScript in-memory key can change on reload; look up each identifier printed. If the
  filter returns no rows yet, apply the pending rule below. If no confirmed client source exposes the identifier, decide
  this before the run (next item): use a confirmed QA project or disclose the remaining metric-contamination risk using
  the Metric protection decision above.
- Decide before the run whether guid matching will fail: a send without a game guid, an event already live whose rows on a
  single KST date can exceed 100 (check with query_adhoc before the run), or a JavaScript run whose key can change without a
  guid-carrying send under the new key (non-persistent storage after reload, or multiple tabs). For a JavaScript run, treat
  storage as non-persistent unless `session.isStoragePersistent() === true` was confirmed before the run for the same QA
  browser profile. A `storagefallback` event is evidence of non-persistent storage, not persistence; not observing that
  event does not prove persistence. The agent cannot establish the pre-run state from a check made afterwards.
  If guid matching will fail, add the temporary QA
  diagnostic before the run so a single run suffices, and include it in the send approval. The diagnostic is a code change
  made after the Phase 6 review: show the change and obtain the user's agreement before adding it, and print the identifier only behind the
  repository's existing QA/development build flag (or an equivalent debug-only condition) so a release build never logs it.
  If no such condition can be confirmed, do not add the diagnostic; use a confirmed QA project or report the limitation.
  Reading the key after the run would need another run, which is another real send. After the lookup, remove the
  diagnostic code, confirm it is not left in the reviewed code change, and report the removal.
- For Unity, if this work added the Analytics package, confirm before the run that it resolved and compiles at core's version
  (lock entry, a compile, or the user's confirmation; flow_axyl.md section 1.1). Do not run until then.
- Before the send, check whether the integration can send the `"0"` / `"unknown"` fallback: there is no device identifier
  source, or the source can be empty when an event is sent (for example events on a first run before the key is created).
  That shared value cannot be excluded; use a confirmed QA project or disclose the risk before separate send approval.
- Before the send, confirm with the user that the test device or browser profile is dedicated to QA (a fresh install, a new
  profile, an emulator, or a device never used for real play). Excluding a deviceId removes every metric for that device
  retroactively, so a personal device used for real play would also lose its earlier real activity. If this is not confirmed,
  use a confirmed QA project, or disclose this risk before separate send approval.
- Running the actual client emits every log that client produces, not only the event under test: SDK AUTO events (most core
  events in v4, see flow_sdk_v4.md section 3), Axyl module collection, and existing game sends. State this send scope when
  asking for approval; do not describe the run as a single event. Those rows carry the same deviceId, so the deviceId
  registration covers them, but they carry no test guid and are found only through the deviceId.
- Approvals come in two steps. Before the send, present the plan (send, then exclude the ingested deviceId) with the
  section 2 configuration options and obtain separate send approval; this is agreement to the plan, not WRITE_APPROVAL for
  the registration, because the value does not exist yet. After the run, check for duplicates with `list_except_users`, show
  the actual deviceIds, the target project, and the retroactive impact, and only then obtain WRITE_APPROVAL (one batch
  approval may cover several deviceIds; still one `regist_except_users` call per value). A non-administrator instead
  obtains agreement to the CSV content and path at that point and hands it over.
- For a non-administrator, section 2's pre-send hold cannot be met because the deviceId exists only after the send: proceed
  only with separate send approval that accepts the risk until an administrator applies it. Without that approval, do not
  run the client; record `not performed` (section 4).
- Registration steps apply only when the user chose metric exclusion in section 2. With a metric start date or no
  configuration change, register no identifiers. For every choice, query `list_except_users` and `list_start_dates` and use
  the Metric protection decision above. Check the start date before and after the run; obtain the company's time zone
  (UTC offset) and the event/run times with their time zone when comparison is needed. No tool returns the company time
  zone: do not infer it from query_adhoc's KST date handling. Recheck reported administrator changes with the relevant list tool.
- Keep the first run minimal. When metric exclusion was chosen, do not start another run until its deviceIds are
  registered, or for a non-administrator handed over to an administrator (registration still pending; disclose that),
  except as described in the "try again" item below. When a start date or no configuration change was chosen, there is no
  deviceId to register. For any choice, disclose the earlier run's per-key/period protection status and remaining risk from
  the Metric protection decision above, and obtain new send approval before another run.
- Record CSV hand-off as registration requested/pending administrator action. Verify application with `list_except_users`;
  determine protection with the Metric protection decision above rather than inferring it from hand-off progress.
- Classify each guid from its diagnostic log lines. Untrack only a guid that certainly produced no stored log:
  `stage=build` (no request was made), `stage=exception` whose error name is AxylUsageError (JavaScript; the SDK documents
  it as raised before any request), or a failure whose code is InvalidArgument (the SDK refused the request before
  sending, or the server rejected it with HTTP 400/422). For `stage=build, reason=session_changed`, report
  `skipped (session changed; not sent)`: this is intentional protection, not a code/environment defect or send failure.
  This also applies when an attempt diagnostic is followed by this final pre-dispatch guard; the SDK was not called.
  For `stage=build, reason=adapter_retired`, report `skipped (adapter retired; not sent)` and untrack that guid: this
  records only that the SDK was not called, not that the app's lifecycle wiring is correct. The initial and final guards
  use the same reason, and even an `attempt` line does not establish why retirement occurred.
  Separately assess adapter lifecycle wiring from the caller, listener cleanup, and replacement path in the code or a
  controlled runtime check. Report `verified` only with evidence that the call belonged to an intentionally retiring
  callback and that the active send path uses the current adapter. Report `wiring defect` if the active game send path
  still calls a retired adapter after replacement, with the affected call site and impact. If neither is established,
  report `unconfirmed` with the missing evidence; do not infer normal retirement or a defect from `adapter_retired` alone.
  Keep this verdict separate from the ingestion status in the report's adapter lifecycle row; a skipped send does not
  make that row pass. Do not recreate the client or resend the event automatically.
  Report the other cases above as send failures with their codes (a code/environment problem to fix, not a log to exclude).
  Keep tracking every other guid: success, SDK call completed, unknown outcome, any other failure or
  exception (in JavaScript `Cancelled` and `DeadlineExceeded` may have reached the server), and a guid whose last line is
  `stage=attempt`. When unsure, keep tracking.
- Ingestion verification applies to every configuration choice. If no tracked guid remains but the client ran, its
  AUTO events, module collection, and existing game sends may still have arrived. Use the `filters.deviceId` lookup
  without `event_name` above when the diagnostic is present. If neither a confirmed identifier nor another confirmed
  lookup can identify those logs, report `ingestion unconfirmed (lookup unavailable)` for every configuration choice. State
  which identifier or lookup is missing; do not label an unperformed lookup as ingestion lag or quarantine. Report metric
  protection separately using the Metric protection decision above. Do not end with a send-failure report alone.
  Confirm this run's ingestion only from individual rows: query with a specific `event_name` and match by guid. Match a
  row without a guid by `dateTime` (UTC; convert the run's start and end to UTC first) within the run's time window only
  when the user confirms that no other run (another tab or another run on the same QA profile) sent
  under the same key in that window; otherwise report `ingestion unconfirmed (run not isolated)`. Lookups without
  `event_name` return aggregates only (`dimension_names` mode), which cannot separate this run from earlier ones under the
  same key. Use event names confirmed by the run's diagnostics or other verified evidence to query individual rows, even
  if those names are absent from the aggregate list. Otherwise use the listed names for discovery. The list holds at most
  10 names per value and is not a complete inventory: if it holds 10, the listed-event lookups do not identify this run,
  and no other verified evidence identifies the missing target events, report the unresolved discovery scope as
  `ingestion unconfirmed (run not isolated)`, not lag or quarantine. Use the same status when no event name can be
  specified. Do not change the status of an already scoped event/guid lookup merely because the aggregate list holds 10
  names. Status for a 100-row result: For a successful guid-less lookup without user-confirmed run isolation, report
  `ingestion unconfirmed (run not isolated)` even if it also returns 100 rows, and record the 100-row limit as a secondary
  reason. Otherwise, if a lookup returns 100 rows without the required row, report `ingestion unconfirmed (result truncated)`.
  For incomplete event-name discovery, report `run not isolated` for the unidentified scope. Keep confirmed guid matches
  separate.
- If the lookup itself fails, follow the common access/connection gates as applicable and report
  `ingestion unconfirmed (lookup failed)` with the masked cause. A failed lookup is not an empty result; do not infer lag,
  quarantine, or absence of collection. Use `lookup unavailable` only when no confirmed lookup can be performed.
  Once recovery is confirmed and the common gates permit another call, repeat the same lookup in the confirmed scope and
  update each tracked guid or guid-less key/event lookup from that result. For guid-less AUTO/module logs, keep the same
  identifier, project, time range, and event filter (or all-events mode); a match of individual rows (by guid, or by
  `dateTime` in UTC within the run's time window when no other run sent under the same key in that window, as above) confirms ingestion only in that scope, not implementation of a particular event.
  An aggregate-only match leaves the lookup `ingestion unconfirmed (run not isolated)`. Keep already-confirmed `ingested`
  evidence; a later failed lookup does not undo it.
  For an unresolved guid or guid-less lookup, a failed latest lookup means `lookup failed` even if an earlier successful lookup found no match;
  retain the earlier observation as evidence. A later successful lookup of the same scope with no match returns it to
  `ingestion unconfirmed (lag and quarantine not distinguished)`, or to the result-truncated or run-not-isolated status
  when that case applies to the lookup; a match of individual rows makes it `ingested`. Do not retry unchanged denied
  calls, start another SDK run, or wait indefinitely to recover a lookup.
- Pending ingestion after a successful lookup: while any tracked guid is unmatched, or a deviceId lookup has no rows, query
  again later using the same lookup and confirmed scope. Report unresolved guids or guid-less key/event lookups as
  `ingestion unconfirmed (lag and quarantine not distinguished)`, except the result-truncated and run-not-isolated cases
  above; apply each exception only to the affected lookup or discovery scope. The current MCP tools
  cannot distinguish ingestion lag from quarantine. Do not infer identifier coverage for unmatched logs from another
  key's registration; assess protection separately with the Metric protection decision above. Do not wait indefinitely.
  When rows appear later, check their deviceId against the registered ones. Track each lookup scope (confirmed project,
  AppID, test-key alias, event or all-events mode, and KST query date) separately, with each guid's own result. A later
  lookup updates only the scope it repeats: a success, empty result, or match on another date does not replace an earlier
  date's `lookup failed`, `result truncated`, or `run not isolated`, and a later failure does not remove confirmed
  `ingested` evidence. A guid's match confirms only that send, not other dates or the run's guid-less logs. When statuses
  differ across scopes, report the run as `mixed` and list each scope's status and reason; when they are the same, report
  that status and keep each scope's evidence.
- Metric exclusion only: register (or hand over) the deviceIds already found, and repeat the duplicate check,
  WRITE_APPROVAL, and registration (or CSV hand-off) for any new deviceId found later. For each key not confirmed
  registered, use the Metric protection decision above for its AUTO, module, and existing game logs even when no guid
  remains tracked. Record registration progress and missing evidence as details alongside that status.
  Use the diagnostic's key lookup first when available. Show identifiers for approval or hand-off in the conversation;
  saved reports use only per-key aliases and statuses, never actual identifiers or alias mappings.
- When identifier-based metric exclusion must be verified on resuming in a new session, if the conversation or the user-retained approved CSV no longer establishes which
  identifier a reported alias represents, ask the user to re-confirm that association before a deviceId lookup or status
  update. Re-check registration with `list_except_users`; do not infer the association from list order or an alias.
  If the association cannot be recovered, record that reason and use the Metric protection decision above. Do not save
  a new identifier mapping in the report. Ingestion status remains a separate judgment using the lookup evidence.
- With a start date or no configuration change, perform the same ingestion verification but register nothing. Report
  protection with the Metric protection decision above rather than applying the metric-exclusion-only registration steps.
- When the user asks to "try again" in this state, treat it first as another lookup, not another run. Start another run only
  after disclosing the earlier run's protection statuses and remaining risk from the Metric protection decision above and obtaining new send
  approval. If the first run needed the temporary diagnostic, which has since been removed, show the change again and
  include its re-addition explicitly in the new send approval (the first run's agreement does not carry over), keep the
  same build-flag condition, and remove it afterwards.
  If the ingested rows of both runs show the same deviceId (for example Unity's persisted DeviceKey), one registration
  covers the ingested logs of both runs; otherwise each run's deviceIds must be registered.
- If a matched row's deviceId is the shared fallback, do not register it; report the contamination risk instead.

After the authorized SDK run, inspect narrowly scoped ingestion with the diagnostic guid (section 3), or with the
`filters.deviceId` lookup for a send without a guid. For v4, confirm
`_dataSource=custom_sdk`. For Axyl on both platforms, confirm appId/userId mapping, pre-login userId `"0"`, the actual or fallback
top-level deviceId, identifierProvider hive, and `_dataSource=axyl_custom_sdk`; Unity follows the remaining checks in flow_axyl.md
section 8.1.

For JavaScript, also confirm hiveAttributes.os `WebGL`. Direct enrichment, when chosen, must appear as eventAttributes.os `WebGL` and market `DIRECT`.
Check failure/rejection diagnostics, account changes, storage-blocked deviceKey, and heartbeat hidden/resume/multiple-tab cases
from flow_axyl.md. Record optional header values only when observed. Never use an HTTP sample's headers/dataSource as proof.
