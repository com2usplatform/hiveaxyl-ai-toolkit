# Hive Axyl SDK Flow

> Read this only when SKILL.md determined that the repository uses the Hive Axyl SDK. Do not apply it together with the SDK v4 flow.

This document defines the integration gate, auto-collected properties, required property sending, and code generation differences
specific to Axyl. Event design follows the event design and code generation rules, and the send rules follow the SDK log send rules.

Use the shared collection contract below for both Unity and browser JavaScript/TypeScript. Read only the selected platform's
integration and implementation subsections. Both platforms use `sdk_type=axyl`; event definitions are engine-independent.

### Collection contract and documentation differences

The Analytics integration contract is: userId, deviceId, identifierProvider, appId or appIdGroup, eventName, and eventTime
must be populated at ingestion. SDK/gateway collection satisfies appId and userId; before login userId becomes `"0"` at reception. The game always
sends deviceId (real DeviceKey, otherwise `"0"` or `"unknown"`), eventName, occurrence eventTime, and identifierProvider = hive (Unity: `ClientLogEventIdentifierProvider.Hive`; JavaScript: `'hive'`).
SDK automatic/header properties go to hiveAttributes; direct event properties go to eventAttributes. eventTime accepts the
range from 10 years in the past through 1 year in the future. Never substitute a placeholder App ID, eventName, or eventTime.

These confirmed product rules apply even where the JavaScript guide calls deviceId optional, recommends omitting
identifierProvider, or describes a different storage location/time range. Such documentation differences do not authorize
dropping required values, changing storage mapping, or widening the accepted time range. See send_event_rule.md for details.

## 1. Integration gate

### 1.1. Unity

The gate does not verify the Unity version; judge instead on whether the installed Axyl package resolves correctly in the project and
is actually used in the code.

Judgment criteria:

| Item | Check criterion | Required |
|------|-----------|------|
| Game engine | Check ProjectSettings and the Unity project structure | Yes |
| Core package | `com.com2usplatform.hiveaxyl.core` in Packages/manifest.json `dependencies`, installed from a supported source: the scoped registry (the only method the official installation guide supports) or a local `file:` distribution the developer supplies (axyl-setup). A Git URL (the guide says it cannot install the complete SDK) or a package folder embedded under Packages/ (not a documented method) does not pass: report it as an unsupported installation source and recommend reinstalling through axyl-setup | Yes |
| Registry configuration | For a registry core, a `scopedRegistries` entry whose scopes include `com.com2usplatform.hiveaxyl` (official URL `https://package.openupm.com`, or the registry the developer supplies). Not required for a developer-supplied local `file:` core | Conditional |
| Installation resolution | packages-lock.json shows core resolved from that source (`source: registry` for a registry core). If the repository has no lock file (Library/PackageCache is usually not committed either), ask the user to confirm the resolved version and source in the Package Manager window; without that confirmation the gate can still pass on the rows below, but record the resolution as unconfirmed. When adding Analytics, use only the version evidence accepted in Unity package resolution below | Conditional |
| Namespace | Hive.Axyl.Core and Hive.Axyl.Core.Unity types imported or used with fully qualified names | Yes |
| App ID | A non-empty, real Axyl App ID passed to CoreConfig.CreateBuilder | Yes |
| Configuration completion | A Build call on the CoreConfig builder | Yes |
| Global initialization | HiveBootstrap.Initialize called exactly once in the app startup path | Yes |
| Module registration | The modules actually used registered in Initialize's assemble callback | Yes |

Do not use a specific version value in ProjectVersion.txt as an integration success or failure condition. If only the manifest.json
declaration is present, with no packages-lock.json and no Axyl type usage or initialization, report it as "package declaration only"
and do not judge the integration complete.

The initialization chain must connect in this order in the actual code.

    CoreConfig.CreateBuilder(<appId>)
    → Build()
    → HiveBootstrap.Initialize(config, assemble)

`SetXxx()` configuration calls between CreateBuilder and Build are optional and are not a gate criterion. The official
initialization documentation does not require `SetZone`, so do not judge the integration incomplete because there is no `SetZone` call.

Placeholders such as `<appId>`, `{appId}`, or an empty string are not a valid App ID. An Axyl App ID is an identifier created in the
Axyl console per runtime environment and store combination — do not treat it as the Android applicationId or the iOS Bundle
Identifier. Verify that it matches the actual project registration in Phase 3, from the list_projects tool call result.

Example checks:

    rg -n 'com\.com2usplatform\.hiveaxyl' Packages/manifest.json Packages/packages-lock.json
    rg -n 'Hive\.Axyl\.Core|Hive\.Axyl\.Core\.Unity|Hive\.Axyl\.Analytics' Assets -g '*.cs'
    rg -n 'CoreConfig\.CreateBuilder|\.Build\(' Assets -g '*.cs'
    rg -n 'HiveBootstrap\.Initialize\(|AddAnalytics\(' Assets -g '*.cs'

Axyl does not need v4's hive_config.xml, HiveActivity, HIVEAppDelegate, or AuthV4.setup.
Do not report v4 items as missing Axyl items.

Sending Analytics requires the Analytics module.

- Package: `com.com2usplatform.hiveaxyl.analytics`. It works with only the common module (core) and does not need the auth module.
- Registration: `builder.AddAnalytics()` in the assemble callback of `HiveBootstrap.Initialize`. Initialization happens only once per
  app run, so add only `AddAnalytics()` to the existing Initialize call. Do not call Initialize again.
- Usage: get it once with `HiveCore.TryResolve<IAnalyticsService>(out var service)` after Initialize returns, and call
  `CollectClientLogAsync()` through the adapter (section 6.1).

A missing or unregistered Analytics module is not an integration gate failure. Report it as a prerequisite of code generation, and
after the user approves, add the manifest.json dependency and the `AddAnalytics()` registration using the source rules below.

#### Unity package resolution

The official installation guide supports only the scoped registry; axyl-setup also keeps a local `file:` distribution the
developer supplies. A Git URL or an embedded package folder fails the Core package row above, so this section does not apply
to it. All Hive Axyl packages must be the same version; neither the SDK nor UPM checks this.

| Core source | Version evidence | Adding a missing Analytics dependency |
| --- | --- | --- |
| Scoped registry | A registry-source lock entry's version, an exact version in manifest.json, or the user's confirmation in the Package Manager window | Confirm `com.com2usplatform.hiveaxyl.analytics` exists at that exact version in the configured registry (look it up, or use the user's confirmation in Package Manager when the agent cannot reach the registry). Add it at that version |
| Local `file:` (developer-supplied) | The resolved core package's package.json version, or the user's confirmation. A file path is not a version | Add Analytics only from the same developer-supplied distribution at the same version, with a path that exists relative to the manifest. Ask the user for it; do not guess a folder |

After adding Analytics, code may be generated, but record its resolution and compilation as unconfirmed until a lock entry,
a compile, or the user's confirmation shows it resolved at core's version, and confirm this before any actual SDK run (sample_validation.md section 5); the HTTP sample does not depend on it.

If any installed Hive Axyl package, including Analytics, differs from core in version, or comes from a different or
unsupported source (Git URL, embedded), do not generate code: mark the GAME events that would otherwise be implementable `needs further review: a policy or scope decision is needed` and let the user
align the versions through axyl-setup. Do not change the core source or version, or pick another version yourself.
If the core version or Analytics availability cannot be confirmed, hold code generation for the affected events, continue
recommendation and reporting, and mark the GAME events that would otherwise be implementable `needs further review: SDK API to be confirmed`. If Analytics at
that version is confirmed unavailable from that source, mark them `not currently implementable` (SDK constraint). An
unreachable registry or an unverified path is not confirmed absence. Before coding, check the Analytics types and
registration against the installed package when it is available (otherwise against this guide, rechecking after it
resolves); the installed SDK wins over this guide.

Official documentation references:

- [Axyl SDK installation](https://developers.hiveplatform.ai/axyl/en/getting-started/2-sdk-installation/)
- [Axyl module installation](https://developers.hiveplatform.ai/axyl/en/getting-started/3-sdk-module-installation/)
- [Axyl SDK initialization](https://developers.hiveplatform.ai/axyl/en/getting-started/4-initialization/)
- [Creating an Axyl App ID](https://developers.hiveplatform.ai/axyl/en/getting-started/1-create-app-info/)
- [Axyl Analytics module installation and initialization](https://developers.hiveplatform.ai/axyl/en/analytics/init/)

### 1.2. Browser JavaScript / TypeScript

Check installation evidence and its connection to the browser startup path; an import or package declaration alone is insufficient.
Read the installed package version, README/llms.txt when available, and type declarations before coding. For script loading,
check the pinned bundle version. Do not silently upgrade the SDK or install a similarly named package; resolve API/version
differences against installed declarations while keeping the confirmed Analytics ingestion contract.

| Item | Check criterion |
|------|-----------------|
| Installation | npm: `@com2usplatform/hiveaxyl` in package.json from the npm registry or a release `.tgz`, and the resolved package/lockfile when available. Script: the actual loaded HiveAxylSDK bundle at an exact version. A Git URL dependency (the repository has no dist/ folder, so the SDK does not run) or a bundle without an exact version does not pass: report it as an unsupported installation source and recommend reinstalling from npm, a release `.tgz`, or an exact-version bundle |
| App identity | Non-placeholder Web App ID and non-empty Client ID passed to createAxyl. Check App ID registration in Phase 3; do not request or embed Client Secret |
| Initialization | One shared client per intended page startup path from `createAxyl({ appId, clientId, modules })`; branch on its synchronous success/failure result before using `created.client` |
| Browser runtime | HTTPS or localhost, Web Crypto, and a browser-only initialization path. Server rendering must not call createAxyl |
| Module | Import analytics from `@com2usplatform/hiveaxyl/analytics`, or take it from HiveAxylSDK for script installation; register `analytics: analytics()` in the existing modules object |

The package contains all modules; do not install a fictional separate npm analytics package. Analytics works without auth/token.
When login is also needed, auth and token are registered together. A missing Analytics registration is a code-generation
prerequisite to add within the authorized implementation, not grounds to require login or reject an otherwise integrated SDK.
Reuse the existing client instead of creating a second one for Analytics. Do not mix npm and script copies of the SDK.

Keep the client in a module variable or closure, not window, React Context, Vue provide, or store state. For SSR, including
Next.js `use client` components, initialize lazily from a browser effect/event handler and cache the initialization; neither
the server-rendered component body nor a server-evaluated module top level may initialize it. A mock adapter does not turn
this SDK into a server SDK. Run the production SSR build when available, not only the development server.

Review CSP connect-src for the actual Analytics origin (default `https://data-api.hiveaxyl.com`) and any other used modules.
Do not add provider popup/callback requirements to Analytics-only integration. A service worker must not intercept/cache
Axyl API calls. For external script loading follow the installation guide's integrity/crossorigin instructions.

JavaScript references:

- [Installation](https://developers.hiveplatform.ai/axyl/en/javascript/getting-started/2-sdk-installation/)
- [Initialization](https://developers.hiveplatform.ai/axyl/en/javascript/getting-started/4-initialization/)
- [Analytics initialization](https://developers.hiveplatform.ai/axyl/en/javascript/analytics/init/)
- [Analytics sending](https://developers.hiveplatform.ai/axyl/en/javascript/analytics/send-log/)
- [Analytics API](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/analytics/analytics-service/)
- [Auth API and deviceKey](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/auth/auth-service/)
- [Session](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/core/session/)
- [Configuration and logger](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/core/configuration/)
- [Conventions and retries](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/conventions/)
- [Errors](https://developers.hiveplatform.ai/axyl/en/javascript/api-reference/sdk-api-reference/errors/)
- [Web page preparation](https://developers.hiveplatform.ai/axyl/en/javascript/web/web-page-preparation/)
- [Frameworks and game engines](https://developers.hiveplatform.ai/axyl/en/javascript/web/frameworks/)
- [Feature support](https://developers.hiveplatform.ai/axyl/en/javascript/web/feature-support/)

## 2. Properties auto-collected when the Axyl SDK client sends

When an event is sent through the Axyl SDK's client features, the SDK and the gateway fill in the headers below, and the
receiving stage appends the header values to the logBody as JSON. Only headers whose value is not null are added.
This is an ingestion mapping, not proof that every optional header is present on every SDK/platform. Confirm optional
values from the installed SDK and actual ingestion. The Unity User-Agent format below is Unity-specific.

| Send header | Value | Converted key | Ingestion location |
|-----------|-----|---------|-----------|
| X-App-Id | The appId from the SDK initialization configuration | `appId` | Top-level column |
| X-Hive-Player-Id | The Hive PlayerId the gateway parses from the auth token claim | `userId` | Top-level column |
| X-Hive-Device-Key | The DeviceKey the gateway parses from the auth token claim | `deviceId` | hiveAttributes |
| X-Hive-Aud | The Hive token audience `{appIndex}-{gameIndex}-{companyIndex}` | `aud` | hiveAttributes |
| X-Hive-Subject-Type | The Hive Subject type | `subjectType` | hiveAttributes |
| X-Hive-Client-Ip | The client IP | `clientIp` | hiveAttributes |
| X-Hive-Country-Code | The country code the gateway determines. `XX` when undeterminable | `country` | hiveAttributes |
| X-Platform | Platform value from the installed SDK; JavaScript is fixed to `WebGL` | `os` | hiveAttributes |
| X-SDK-Version | The Axyl SDK version | `sdkVer` | hiveAttributes |
| X-OS-Version | The OS version | `osVer` | hiveAttributes |
| Accept-Language | The currently configured language. Reflected immediately on a runtime change | `lang` | hiveAttributes |
| User-Agent | `HiveAxyl/{SDK version} Unity/{engine version} {OS}/{OS version} {bundle ID}/{app version}` | `userAgent` | hiveAttributes |
| traceparent | A W3C Trace Context the SDK generates per request | `traceparent` | hiveAttributes |
| X-Client-Session-Id | A GUID generated per app execution process | `sessionId` | hiveAttributes |

Header values are stored as the header sent them, without a prefix. The pipeline adds `_`-prefixed properties such as
`_dataSource` and `_geoIpCountry` on top of these. For events the Axyl client sends directly, `_dataSource` is
`axyl_custom_sdk`. The pipeline also always generates the appId-based `_market` and `_os`, and `_clientIp`. For privacy, a
client IP is always stored with its last octet set to 0 (`xx.xx.xx.xx` → `xx.xx.xx.0`), even when clientIp is sent.

Do not build these headers yourself in the game code.

JavaScript sends its initialized App ID and configured/browser language automatically, and includes the session token after
login. Its X-Platform is always `WebGL`, including on Android/iOS browsers. It sends no market value. Do not copy Unity's
User-Agent construction or assume a Unity process/session-ID lifecycle for browser tabs. Other optional header values must
be checked rather than invented. Pipeline-derived `_market` and `_os` remain distinct from direct game properties.

### Only appId and userId are satisfied by auto-collection

Two values are ingested as top-level columns: `appId` and `userId`. Every other header is ingested into hiveAttributes
without a prefix, as shown in the table above.

Some of those names are the same as the dimension names `list_dimensions` and `get_event_spec` return — `os`, `lang`,
`country`. When an event definition requires such a property, do not decide on your own. Ask the user whether to use the
value Axyl already collects in hiveAttributes, or have the game send its own value into eventAttributes. The hiveAttributes
value is the header value as it arrived (for example `os` is `android`, not the Hive code value `A`). If the user chooses to
send it, follow section 5 of `send_event_rule` for the value contract.

A name starting with `_` is reserved for properties the analytics pipeline processes. The game does not send a prefixed name
such as `_dataSource` or `_geoIpCountry` as a custom property.

### Difference in collection scope before and after login

Axyl splits the send path by auth state, and the headers the gateway fills differ.

| Path | When | Headers not collected |
|------|------|--------------------|
| Axyl RequestHeader | After login | None |
| AxylPublic RequestHeader | Before login | X-Hive-Device-Key, X-Hive-Player-Id, X-Hive-Aud, X-Hive-Subject-Type |

`appId`, `clientIp`, `country`, and the optional headers are still collected before login. Pre-login events are therefore
valid send targets. Follow section 3 for the detailed handling.

Consolidate the send calls in the repository's existing central wrapper. If there is no central wrapper, create a single adapter
matching the repository's conventions. Do not assume that v4's `Analytics.sendAnalyticsLog` is the Axyl API. The Axyl send API is
`IAnalyticsService.CollectClientLogAsync()` in Unity or `axyl.analytics.collectClientLog()` in JavaScript; follow section 6
for the selected platform's call form and return/error contracts.

## 3. Axyl collection ownership

Interpret the target_collect of the event and of each property separately.

| Definition result | Handling |
|-----------|------|
| Event AUTO | Excluded from ordinary recommendation and creation. Use the existing collection from the SDK or an Axyl module |
| Event GAME | A game send candidate |
| A GAME event's property is AUTO | Check the definition description and the required property policy |
| A GAME event's property is GAME | Find the value source in the game code and send it |

Current handling of Axyl's required properties:

| Property | Handling |
|------|------|
| userId | Auto-collected by the gateway from X-Hive-Player-Id. Do not set `ClientLogEvent.UserId` |
| deviceId | Always send the shared DeviceKey: Unity ClientLogEvent.DeviceId / JavaScript event.deviceId. Use `"0"` or `"unknown"` only when no real source is available |
| identifierProvider | Always set hive: Unity `ClientLogEvent.IdentifierProvider = ClientLogEventIdentifierProvider.Hive` (enum; wire value `hive`) / JavaScript `event.identifierProvider = 'hive'` |
| appId | The SDK passes the CoreConfig/createAxyl initialization value with every request (X-App-Id), collected at reception |
| eventTime | Unity: DateTimeOffset in ClientLogEvent.EventTime. JavaScript: occurrence-time RFC 3339 string in event.eventTime |
| eventName | Use the exact defined name in Unity ClientLogEvent.EventName / JavaScript event.eventName |

There are four required properties the game puts in itself: deviceId, eventTime, eventName, and identifierProvider = hive (Unity: `ClientLogEventIdentifierProvider.Hive`; JavaScript: `'hive'`).
userId and appId are filled by the gateway and the SDK, so the game does not set them.

### Handling a missing required property

If any required property is absent or empty, the entire log is quarantined into the rescue table. Even when a value
cannot be obtained, do not omit the property — fill it with `"0"` or `"unknown"` and send it.

- Fix eventName in the definition and design. If the event name is unknown, do not insert a fallback — do not create the send point.
- Put the actual event occurrence time in eventTime. It is always obtainable, so do not use a fallback.
  In Unity, if `EventTime` is not set, the SDK raises no error and sends the `DateTimeOffset` default
  `0001-01-01T00:00:00.0000000+00:00` as is, so always set it. Even when events are collected and sent later, put in the
  occurrence time, not the send time. JavaScript captures `new Date().toISOString()` where the event happens.
- Always set identifierProvider to hive (Unity: `ClientLogEventIdentifierProvider.Hive`; JavaScript: `'hive'`).
- Obtain deviceId through the DeviceKey rules below. Use `"0"` or `"unknown"` only when it cannot be obtained.
- This rule applies to required properties only. For event properties, do not insert an arbitrary fallback when the value
  is unknown — leave them with the value source unconnected. An empty event property is not a quarantine reason.

### userId auto-collection and pre-login events

The gateway parses userId from the auth token claim and collects it automatically. The game does not read the PlayerId
from the session and put it in the payload.

- Before login and after logout, the X-Hive-Player-Id header is not sent. userId for that window is filled with `"0"`
  at the receiving stage. Do not build a branch in the game that conditionally inserts userId based on login state.
- Pre-login events are valid send targets. Do not classify them as `not currently implementable` on the grounds that
  userId cannot be obtained.
- Send an event that genuinely needs userId, such as login success, only after token issuance and session setup are
  complete. Unity waits for `ISessionManager.SetSession`; JavaScript's `token.issueToken()` installs the session on success
  (there is no SetSession API). If sent earlier, userId is ingested as `"0"`.
- Unity re-establishes its session in the existing auto-login/auth restoration flow. JavaScript tokens live only in memory:
  refresh/reload starts signed out. Do not port Unity token persistence or automatic login into the browser.
- Do not buffer pre-login events and retroactively send them with the userId obtained after login. Earlier anonymous
  behavior could be misattributed to the account that later logged in. Use deviceId to connect users in the pre-login window.
- Do not send a game-specific account ID as userId, and do not build userId by parsing an access token.
- On logout, session expiry, and account switching, confirm that the old session is not still in use.

### Rules for creating, storing, and reusing DeviceKey

#### Unity

deviceKey is not a hardware identifier the SDK looks up for you — it is a value the app creates and passes in the request.
Axyl requires deviceKey on every login request, whether guest, username, or an external auth provider, so the app always
holds this value. Use the same value for the Analytics deviceId.

Official value constraints:

| Item | Rule |
|------|------|
| Creation time | Generated exactly once, on the app's first run |
| Recommended format | UUID v4. Other schemes such as UUID, a hexadecimal string, or base64 are also allowed |
| Length | At least 22 and at most 64 characters |
| Characters | ASCII only, excluding whitespace and control characters. Hangul and emoji are not allowed |
| Storage | Keep it in secure storage and reuse it on every subsequent login request |

- Confirm where the repository creates, stores, and passes deviceKey in the request, whether in guest account creation and login or in another auth flow.
- If an app-managed existing deviceKey is confirmed, do not create a new value — use it for the Analytics deviceId as well.
- If a custom auth implementation owns deviceKey creation and there is no existing value, generate a UUID-based value
  equivalent to `Guid.NewGuid().ToString("N")` once and store it. At 32 hex characters it satisfies the length and character constraints.
- When logging in again with the same guest account, reuse the existing deviceKey along with the PlayerId and GuestToken.
- Use `com.com2usplatform.hiveaxyl.storage` or the repository's existing secure and persistent storage. Prefer the existing auth storage structure over inventing a new storage mechanism.
- Do not embed a fixed string in the app code. If every user shares the same value, sessions overwrite each other.
- Do not generate a new value per event or per session, or arbitrarily combine OS hardware identifiers.
- If the stored deviceKey is lost, the existing refresh token no longer matches, the session on that device becomes invalid, and
  the user must log in again with a new deviceKey. A guest account recovers the same PlayerId by guest login with the stored
  GuestPlayerId and GuestToken and a new deviceKey, but the device-level session history starts over. Do not assume this rule for
  how other account types recover. In every case, do not create a separate deviceKey for Analytics.
- If a Recipe or the auth module manages deviceKey internally and does not expose it, send `"0"` or `"unknown"` as
  deviceId until an exposure point is confirmed, and report it as `needs further review: confirm the DeviceKey exposure point`.
  Do not omit a required property and quarantine the whole log.

hiveAttributes' `deviceId` is the value the gateway collected from X-Hive-Device-Key, and the top-level `deviceId`
column is the value the game sent. After login both values are ingested together, which is normal — do not treat it as a
duplicate and remove one of them.

Official documentation references:

- [Axyl guest login](https://developers.hiveplatform.ai/axyl/en/getting-started/6-login/guest-login/6-1-guest-login/)
- [Axyl guest account creation and DeviceKey](https://developers.hiveplatform.ai/axyl/en/getting-started/5-account-creation/5-guest-account/#guest-account-device-key)
- [Activating an Axyl session](https://developers.hiveplatform.ai/axyl/en/getting-started/6-login/guest-login/6-3-set-session/)
- [Axyl auto-login](https://developers.hiveplatform.ai/axyl/en/auth/advanced/auto-login/)
- [Axyl login getting started — DeviceKey and Client ID rules](https://developers.hiveplatform.ai/axyl/en/login/getting-started/#devicekey)

#### JavaScript

When auth is registered, `axyl.auth.deviceKey()` is synchronous and returns the SDK-managed key before and after login. Use
it directly for Analytics deviceId; do not generate a new key, use a different auth key, or read the SDK's private storage.
The SDK stores its key in localStorage when available. If storage is blocked, it keeps a valid key in memory for that client
lifetime: use that real value, not `"unknown"`. Report that reload may change the key and break device-level continuity.

Without auth registration, reading `axyl.auth` throws AxylUsageError: an unregistered module's property throws on access.
Decide whether auth is registered when generating the code; do not test for it at run time. Use an already-confirmed shared key source if present;
otherwise send `"0"` or `"unknown"` and report limited device identification. Do not install auth merely to avoid the fallback.
Do not persist access/refresh tokens in browser storage or copy Unity's secure-storage integration.

Subscribe to `session.on('storagefallback', ...)` immediately after successful createAxyl, before the first await, or read
`session.isStoragePersistent()` if the event was missed. The key may be partitioned by portal iframe storage. Storage
availability and shared origin do not imply that login sessions are shared between tabs.

### appId handling rules

The SDK sends the CoreConfig/createAxyl appId confirmed at the integration gate as the X-App-Id header, and the receiving stage collects it as
the required appId property. Do not duplicate appId or appIdGroup in the game's logBody. appIdGroup is generated by the pipeline
from appId. Do not work around an AppID that failed the gate with an unknown value, and verify in the sample send that X-App-Id
connects to the actually ingested appId.

## 4. Event recommendation differences

- An ordinary recommendation queries all GAME and AUTO event templates with the Phase 3 company_cd and sdk_type=axyl.
- Mark AUTO as `SDK automatic collection` and do not implement it directly.
- Preserve shared AUTO ownership even when a feature/module is unavailable on the web. Record applicability and actual
  collection separately; do not claim collection from metadata alone or create a GAME replacement without the enrichment procedure.
- Present is_baseline=Y GAME events first. If there is no insertion point, mark it `needs further review: insertion point to be confirmed`.
- For is_baseline=N, make a specific recommendation only for events whose system and insertion evidence you confirmed in the repository.
- The `_dataSource` for AUTO enrichment option B's direct sends is `axyl_custom_sdk`.
- Propose unique custom events only for systems the event templates do not cover.

If there are many candidates, show the core events and the events with repository evidence first, and summarize the rest as counts
per category. Do not repeat unnecessary approval questions per category.

## 5. Property mapping

Map properties in this order.

1. The Axyl required properties the game sends directly (deviceId, eventTime, eventName, identifierProvider = hive (Unity: `ClientLogEventIdentifierProvider.Hive`; JavaScript: `'hive'`))
2. The common context enrichment properties
3. The event properties confirmed from get_event_spec
4. Items whose value source is unconfirmed

### Implementation rules for common context enrichment properties

In Axyl, the following properties are enriched by default even when they are absent from the get_event_spec metadata.

| Property | Value source | When there is no value |
|------|---------|--------------|
| os | Unity: map platform runtime to confirmed Hive code. JavaScript direct enrichment: `"WebGL"` | Omit if direct enrichment was not chosen or a Unity value is unconfirmed |
| market | Unity: map build store target to confirmed Hive code. JavaScript direct enrichment: `"DIRECT"` | Omit if direct enrichment was not chosen or a Unity value is unconfirmed |
| serverId | The current server from the server selection result, the login response, or the active session | Omit |
| country | An ISO 3166-1 alpha-2 country code whose meaning is confirmed | Omit |

Axyl already collects `os` (from X-Platform) and `country` (from X-Hive-Country-Code) into hiveAttributes as the header sent
them. For these two, ask the user whether to use the hiveAttributes value or have the game send its own value into
eventAttributes, and enrich them only when the user chooses to send. The SDK does not collect `market`, but the pipeline
generates the appId-based `_market`; ask the user whether `_market` is enough or the game should send `market`. `serverId` is
not collected, so the game enriches it.

`appId` and `userId` are auto-collected as top-level columns, so do not enrich them. `lang`, `sdkVer`, `osVer`,
`userAgent`, `traceparent`, `sessionId`, `aud`, `subjectType`, and `clientIp` are also collected into hiveAttributes and are
not default enrichment targets; if get_event_spec requires one of them, ask the user in the same way. Put common values other than the four
properties above in the payload, under the corresponding dimension name, only when get_event_spec requires them.

If an Axyl event definition returns appId or userId as GAME, do not duplicate it with a direct send — report it
as `needs further review: metadata collection ownership to be confirmed`.

Do not recompute the common values in each event wrapper — read them from a single provider and merge them into the flat payload.
Do not put the same property name in twice, and if get_event_spec defines the same property, that definition's type and value
convention take precedence. Do not fill an optional property with an empty string, unknown, or an arbitrary constant.

For `country`, first confirm the meaning and source already used in the repository. If the game backend's login response, account
profile, or session context has an ISO country code, preserve that meaning. If no such value exists, you can read the country code
from the client OS's region setting, but that value is the device region the user configured — not the current connection country or
an IP-based country. In that case, define and use `country` consistently as the device's configured country.

Do not convert language (`Application.systemLanguage`) into a country. The hiveAttributes `country` the gateway collects and
the `_geoIpCountry` the pipeline generates are IP-based values — do not assume they can be queried from the client, and do not
treat either as the same value as a custom `country`.
If you cannot confirm the country code and its meaning in the repository, omit `country`.

The OS-region fallback above is for native/Unity environments. JavaScript browser language/locale does not establish the
user's country. For JavaScript, use a confirmed game backend/profile/session country source, or the existing gateway
collection; otherwise omit direct country enrichment. Do not infer country from navigator.language or request geolocation
merely to fill Analytics context.

serverId is the runtime value of the server the current user is connected to. Find the runtime value in the server selection result, the login response, or the session object. Do not invent candidate values.

If you cannot confirm an event property's value, leave it as a parameter or report it in Phase 6 as an unconnected value source.
Do not confuse an unobtainable DeviceKey with the handling of an unconfirmed ordinary event property.

## 6. Code generation

### Structure

    An existing or new central event logger
    ├─ context provider     the value sources for the required properties sent directly and the common values
    ├─ payload builder      assembles the required properties + guid + the selected event properties
    ├─ transport adapter    a single place that calls the confirmed Axyl SDK send
    └─ event wrapper        the per-event type and value contract

The names above are role examples. If the repository has a central wrapper, reuse its structure and names, and only when there is
none, create an adapter matching the repository's conventions. The roles may be separate types, but game code calls them
through one entry that never throws into game code (sections 6.1 and 6.2).

### 6.1. Unity implementation

Generation rules:

- HiveEventContext wraps the repository's existing configuration and auth storage objects. Do not create a new imaginary global
  configuration type such as HiveEventConfig.
- Read deviceId from the DeviceKey confirmed to be app-managed in the repository. Always include it regardless of auth state;
  if you cannot confirm an exposure point, put in `"0"` or `"unknown"` and report it as an item needing further review.
- Build log events as `ClientLogEvent` from `Hive.Axyl.Analytics` and send them with `IAnalyticsService.CollectClientLogAsync()`.
  The adapter below sends one event per call; the SDK also accepts several events in one `LogBody`.
- Place every send point only in code that is guaranteed to run after the startup path's `HiveBootstrap.Initialize`.
  Before initialization the adapter has no service and drops the event as `stage=build`, and Unity does not order `Awake`
  across objects unless the project sets it, so do not insert sends into `Awake`, static constructors, or other code that
  can run before the bootstrap. If an event can occur before initialization, report it as
  `needs further review: insertion point to be confirmed`.
- Obtain `IAnalyticsService` once with `HiveCore.TryResolve`, from the bootstrap only after `HiveBootstrap.Initialize`
  returns without an exception. Do not resolve it on the send path.
- Game code calls one adapter entry at the moment the event happens, passing the event name and raw property values. The
  entry never throws into game code: it captures `EventTime` and guid, then in one try reads deviceId, serializes the
  property values, and builds the event; it sends in a second try; and it records every outcome through the repository's
  send-log helper, which must never throw (send_event_rule.md section 6).
- Record each outcome with one stage: `stage=build` when no request was made (no service, recorded as `not_initialized` or
  `module_not_registered`; a missing field; or an exception while reading, serializing, or building), `stage=attempt` right
  before the send call, `stage=exception` with the exception type when `CollectClientLogAsync` throws, and the result kind
  with its code otherwise. The only documented exception of
  `CollectClientLogAsync` is ArgumentNullException for a null request, which cannot occur because the adapter always builds
  the request, so any exception there is unexpected. sample_validation.md section 5 classifies these stages.
- `ClientLogEvent` fields: `EventTime` (`DateTimeOffset`, required), `EventName` (required), `DeviceId`, `UserId`,
  `IdentifierProvider`, and `AdditionalProperties` (`IDictionary<string, string>`).
- Do not set `UserId`. Set `IdentifierProvider` to `ClientLogEventIdentifierProvider.Hive` (an enum, not a string; wire value
  `hive`). The SDK passes appId automatically with every request, so do not put it in the request.
  Do not build a branch that conditionally inserts userId based on login state. Call it the same way before and after login; when a
  session is active, the SDK includes the auth token automatically.
- Put `DateTimeOffset.Now` at the moment the event occurs in `EventTime`. Do not format it into a string yourself.
- Put the event properties, guid, and common enrichment properties such as os, market, serverId, and country all in
  `AdditionalProperties`. The SDK records each property as a field at the same level as eventName, so the structure stays flat.
- Each `AdditionalProperties` value is **a string holding the JSON value itself**, not display text. The SDK does not validate the
  values and writes them into the request body as is, so a single invalid value turns the body into invalid JSON, including the
  other events in the same request.

  | Kind of value | Value in C# code | JSON sent |
  |---------------|------------------|-----------|
  | Number | `"42"` | `42` |
  | String | `"\"gold\""` | `"gold"` |

  Route string values through a single helper that serializes them as JSON strings with quotes and backslashes escaped. Keep numeric
  properties as numeric JSON formatted with `CultureInfo.InvariantCulture` (a device culture can write `1,5`), reject NaN and
  Infinity, and do not build nested objects or arrays. Boolean/null are not allowed by the ingestion contract;
  map a boolean only to the numeric/string convention the event defines.
- Do not use `eventTime`, `eventName`, `deviceId`, `userId`, or `identifierProvider` as `AdditionalProperties` keys. A field with the
  same name could be sent twice.
- Do not create a property name starting with `_`. It is reserved for properties the analytics pipeline processes.
- Branch on the returned `AnalyticsCollectClientLogResult` as `Success`, `Failure`, or `UnknownOutcome`. Treat only `Success` as
  success. Treat `UnknownOutcome` as not successful, but log it as an unknown outcome with its result code, not as a failure:
  it may already have reached the server. Do not return true when you have not confirmed success.

Structure example:

    using System;
    using System.Collections.Generic;
    using System.Threading.Tasks;
    using Hive.Axyl.Analytics;
    using Hive.Axyl.Core;

    // SendLog.* are placeholders for the repository's central send-log helper, which must never throw.
    static IAnalyticsService s_analytics;
    static bool s_moduleMissing;

    // Call once from the bootstrap, only after HiveBootstrap.Initialize returns without an exception.
    public static void OnInitialized()
    {
        if (HiveCore.TryResolve<IAnalyticsService>(out var service)) s_analytics = service;
        else s_moduleMissing = true;   // AddAnalytics() missing; later sends record reason=module_not_registered
    }

    // Call where the event happens, with raw string or numeric values. Never throws into game code.
    public static async Task<bool> SendAsync(string eventName, IReadOnlyDictionary<string, object> values)
    {
        var eventTime = DateTimeOffset.Now;        // occurrence time
        var guid = Guid.NewGuid().ToString("N");
        IAnalyticsService analytics = s_analytics;
        ClientLogEvent logEvent;
        try
        {
            if (analytics == null) { /* SendLog.Build(eventName, guid, s_moduleMissing ? "module_not_registered" : "not_initialized"); */ return false; }
            if (string.IsNullOrEmpty(eventName)) { /* SendLog.Build(eventName, guid, "missing_field"); */ return false; }

            var properties = new Dictionary<string, string>();
            if (values != null)
            {
                foreach (var pair in values)
                {
                    ValidatePropertyName(pair.Key);   // throws on invalid/reserved names; caught as stage=build
                    properties[pair.Key] = ToJsonValue(pair.Value);   // strings quoted, numbers invariant
                }
            }
            properties["guid"] = ToJsonValue(guid);
            string deviceId = ReadDeviceKey();      // the repository's confirmed DeviceKey source

            logEvent = new ClientLogEvent
            {
                EventTime = eventTime,
                EventName = eventName,
                DeviceId = string.IsNullOrEmpty(deviceId) ? "unknown" : deviceId,
                IdentifierProvider = ClientLogEventIdentifierProvider.Hive,   // enum; wire value "hive"
                AdditionalProperties = properties,
            };
        }
        catch (Exception e)
        {
            // SendLog.Build(eventName, guid, e.GetType().Name);   // no request was made
            return false;
        }

        // SendLog.Attempt(eventName, guid, deviceIdFallback: logEvent.DeviceId is "0" or "unknown");
        AnalyticsCollectClientLogResult result;
        try
        {
            result = await analytics.CollectClientLogAsync(
                new ClientLogCollectRequest { LogBody = new List<ClientLogEvent> { logEvent } });
        }
        catch (Exception e)
        {
            // SendLog.Exception(eventName, guid, e.GetType().Name);   // unexpected; the guid stays tracked
            return false;
        }

        switch (result)
        {
            case AnalyticsCollectClientLogResult.Success:
                // SendLog.Result(eventName, guid, "success");
                return true;
            case AnalyticsCollectClientLogResult.Failure failure:
                // SendLog.Result(eventName, guid, "failure", failure.Problem.Code, failure.Problem.ExternalCode);
                return false;
            case AnalyticsCollectClientLogResult.UnknownOutcome unknownOutcome:
                // SendLog.Result(eventName, guid, "unknown_outcome", unknownOutcome.Code);   // may have reached the server; never log raw responses
                return false;
            default:
                // SendLog.Result(eventName, guid, "unexpected_result", result?.GetType().Name);   // stays tracked
                return false;
        }
    }

This example shows the required properties the game puts in itself and the result handling. The absence of userId and appId
is deliberate. Implement `ValidatePropertyName` from send_event_rule.md: names must match
`\A[A-Za-z][A-Za-z0-9_]*\z` in .NET (strict end-of-string; `$` can match before a final newline); reject required field names (including appId/appIdGroup), attributes, eventAttributes,
hiveAttributes, category, and dataSource regardless of case. Reject caller-provided guid too: this adapter owns its
per-event guid. Validate before adding a property; invalid names skip the event as stage=build, never escape into gameplay.
Implement `ToJsonValue` with the repository's existing JSON serialization if there is one, following the value
rules above; it must throw on an unsupported value (bool, null, NaN, Infinity, object) so the try records `stage=build`.
Connect `ReadDeviceKey` to the DeviceKey source confirmed in the repository. The deviceId fallback exists to keep the whole
log from being quarantined when the value could not be obtained; it does not mean you may skip looking for the source. If
the installed SDK version's types or signatures differ from the above, the installed SDK takes precedence — report the
difference. Do not invent a fake API.

Official documentation references:

- [Sending Axyl event logs](https://developers.hiveplatform.ai/axyl/en/analytics/send-log/)
- [IAnalyticsService](https://developers.hiveplatform.ai/axyl/en/api-reference/sdk-api-reference/analytics/analytics-service/)

### 6.2. JavaScript / TypeScript implementation

Use the installed SDK declarations and the JavaScript references in section 1.2. Reuse the repository's central adapter,
logging, and naming rather than creating fictional SDK types. For script installation obtain factories from HiveAxylSDK;
the client itself stays in a module/closure. For npm use the import paths in the integration gate.

- Construct each event as a plain flat object, then send one or more events through `body.logBody`. Do not pass a bare event
  or `{ logBody }` without the body envelope. Skip an empty batch locally: the SDK otherwise still sends it.
- Include non-empty eventName, occurrence-time `eventTime`, deviceId, identifierProvider `"hive"`, and a per-event UUID guid.
  Never set userId/appId/appIdGroup on the event. Do not parse a token to fill an identifier.
- Put numeric/string properties directly on the event. Do not JSON.stringify each property, add AdditionalProperties, or
  nest eventAttributes/hiveAttributes. Validate names/values before merging; a spread must not overwrite reserved fields
  or the adapter-generated guid. Reject caller-provided guid; keep the same generated value in the payload and diagnostics.
  If direct os/market enrichment is chosen, use `os: "WebGL"`, `market: "DIRECT"`.
- `ClientLogEvent`'s extra-property type `unknown` is not permission to send objects, arrays, null, booleans, or JSON-shaped
  strings. Reject unconnected/invalid event-property sources rather than inventing defaults. Check finite numeric values;
  preserve string IDs without Number coercion. undefined properties disappear during JSON serialization; BigInt and circular
  bodies can cause AxylUsageError/Promise rejection. Use the event definition's scalar type and value convention.
- Branch on `r.kind`: only success means the API accepted the call; failure and unknownOutcome are not success. A failure
  is not always "not sent": `Cancelled` (stopped through `signal` or `dispose()`) and `DeadlineExceeded` may already have
  reached the server, so log the failure code with the kind for sample_validation.md section 5. This API declares no outcome
  codes. Handle unexpected future kinds safely. Do not read success.data: the response has no data contract.
- Game code calls one adapter entry where the event happens; it never throws into game code. In one try it creates
  `guid` and `eventTime`, checks `axyl.isDisposed()`, reads `axyl.auth.deviceKey()` (synchronous; throws AxylUsageError
  after `dispose()`), and builds the event; a disposed client or any error there records `stage=build` (with
  `reason=disposed` or a normalized safe error name), because no request was made. Module registration is fixed when the
  code is generated: reading an unregistered module such as `axyl.analytics` throws AxylUsageError, so never test for a
  module at run time. It records `stage=attempt`, then in
  the second try performs the final client/session/dispose guard after the logger's callbacks and immediately calls
  `collectClientLog` if allowed. A guard rejection records `stage=build` with the reason and makes no SDK call;
  an exception or rejected Promise from the SDK call records `stage=exception` with a normalized safe error name.
  Otherwise it records the result kind with its code, externalCode, and traceId (for `failure` they are under `r.error`;
  for the other kinds `r.code` and `r.traceId`). All records go through an app log helper
  that never throws. Record only eventName, guid, stage, reason, kind, error name/code/externalCode, traceId, and
  deviceIdFallback; do not log result/raw/payload/token objects. SDK logger masks eventName/guid, so app diagnostics must
  preserve those two. An
  AxylUsageError is a code/configuration defect to report and fix, not an ordinary network failure to hide or retry. Never
  route SDK logger output back through Analytics: that would recursively create more SDK requests/logs.
- No app-level retry loop, offline queue, or token refresh loop is added by default. collectClientLog is POST; the SDK handles
  documented 429 retries and 401 refresh. Analytics has no declared Idempotency-Key support; guid is diagnostic, not a dedup
  guarantee. An uncertain send may already have reached the server. Do not resend it automatically, especially under a new account.

Adapter sketch (call `track` where the event happens):

```javascript
// Inside the shared adapter, register once; call retireAdapter() when retiring it, not offChange() alone.
// Reuse an existing generation tracker if the adapter already has one.
let sessionGeneration = 0
let adapterRetired = false
const offChange = axyl.session.on('change', () => { sessionGeneration++ })
function retireAdapter() {                        // only when this adapter is actually retired
  if (adapterRetired) return
  adapterRetired = true
  sessionGeneration++
  offChange()                                    // the shared client stays alive
}
function errorName(error) {
  try {
    const name = error?.name
    return ['Error', 'TypeError', 'RangeError', 'SyntaxError', 'AbortError', 'AxylUsageError'].includes(name)
      ? name : 'Error'
  } catch {
    return 'Error'                                // even reading a thrown value can throw
  }
}
function newGuid() {                               // Firefox before 95 lacks crypto.randomUUID
  if (typeof crypto.randomUUID === 'function') return crypto.randomUUID()
  const b = crypto.getRandomValues(new Uint8Array(16))
  b[6] = (b[6] & 0x0f) | 0x40                       // UUID version 4
  b[8] = (b[8] & 0x3f) | 0x80                       // RFC 4122 variant
  const h = Array.from(b, (x) => x.toString(16).padStart(2, '0')).join('')
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`
}
async function track(eventName, props) {           // never throws into game code
  let guid, event, preparedGeneration, preparedClient
  try {
    guid = newGuid()                                 // inside the try on purpose
    const eventTime = new Date().toISOString()
    preparedClient = axyl
    preparedGeneration = sessionGeneration
    if (adapterRetired) { log({ stage: 'build', reason: 'adapter_retired', eventName, guid }); return false }
    if (axyl.isDisposed()) { log({ stage: 'build', reason: 'disposed', eventName, guid }); return false }
    // analytics (and auth for deviceKey) are registered: decided when this code is generated, never tested here
    event = {
      ...props,                                     // confirmed numeric/string properties; the fixed fields below win
      eventTime,
      eventName,
      deviceId: axyl.auth.deviceKey(),              // only when auth is registered (else section 3 source/fallback)
      identifierProvider: 'hive',
      guid,
    }
  } catch (e) {
    log({ stage: 'build', reason: errorName(e), eventName, guid }); return false
  }
  log({ stage: 'attempt', eventName, guid })       // add deviceIdFallback: true when the section 3 fallback was used
  let r
  try {
    // The attempt logger can invoke app callbacks. The final guard runs AFTER it.
    if (adapterRetired) { log({ stage: 'build', reason: 'adapter_retired', eventName, guid }); return false }
    if (preparedClient !== axyl || preparedGeneration !== sessionGeneration) {
      log({ stage: 'build', reason: 'session_changed', eventName, guid }); return false
    }
    if (axyl.isDisposed()) { log({ stage: 'build', reason: 'disposed', eventName, guid }); return false }
    // No await, logger, or other app callback between this guard and SDK dispatch.
    r = await axyl.analytics.collectClientLog({ body: { logBody: [event] } })
  } catch (e) {
    log({ stage: 'exception', error: errorName(e), eventName, guid }); return false
  }
  const d = r.kind === 'failure' ? r.error : r        // failure fields live under r.error
  log({ stage: 'result', kind: r.kind, code: d?.code, externalCode: d?.externalCode, traceId: d?.traceId, eventName, guid })
  return r.kind === 'success'
}
```

`log` is the app's diagnostic helper and must never throw. Connect the confirmed event names and properties and validate
property names and values before calling `track`: reject reserved field names and a caller-provided `guid` there. The
sketch's fixed fields only keep them from being overwritten; they do not replace that rejection. Do not copy this into an Analytics-only app with no auth registration.
For named TypeScript event shapes follow the installed ClientLogEvent type; the documented type alias works with its index
signature. Do not assume every interface without an index signature is assignable.

Session and client lifecycle:

- Read `session.isSignedIn()` initially; `session.on('change')` does not emit current state on subscription. Use change to
  handle login, logout, password/account deletion, refresh rejection/halt, and account changes. expire alone misses some endings.
- change can report login while already signed in. Rebind session-specific state when the account changes, and keep only one
  heartbeat routine per current client session. `tokenrefresh` alone does not start a new login session.
- Session listeners run synchronously before the initiating call returns. Use them for state bookkeeping; send a login-success
  event after the existing login flow has completed its success and access checks (including isBlock when present), not merely
  because change announced signedIn. Do not launch a second authentication flow from the listener.
- If a call ends with `Auth_SessionChanged`, do not retry old-account events as the new account. Do not buffer anonymous events
  and attribute them to a later login. Failures/cancellation alone are not proof of logout; use the session state/change signal.
- When preparation and sending are separated (a preview/consent step, delayed callback, or an existing batch), bind each prepared
  event to its originating client and an internal session generation. Subscribe to `session.on('change', ...)` once when the
  adapter is created, before preparing any event, and increment that generation on every change, including a login for the
  same player. `tokenrefresh` alone must not increment it. Store the generation privately, for example in a WeakMap keyed by
  the prepared event; never send it, a token, or a copied userId in the payload or diagnostics. Comparing playerId or signed-in
  state alone misses logout/relogin and A→B→A transitions.
  Immediately before `collectClientLog`, after any awaited work or diagnostic callbacks, check that the originating client is
  still current, is not disposed, and its generation still matches. Do not await or invoke app callbacks between that check
  and the SDK call. On a mismatch, consume/discard the prepared event, return false, and record `stage=build,
  reason=session_changed` with its original eventName/guid; no SDK request is made. Never rebind that event to the new generation
  or resend it. A client replacement invalidates its prepared events even though dispose emits no change. Keep the occurrence
  time/guid unchanged for valid events, preserve one-shot sending, and remove the subscription when the adapter is retired.
  Use a separate adapter cleanup/retire function; do not replace methods on the SDK's read-only client, including `dispose`.
  A gameplay/UI reset that keeps the same client and adapter must keep that adapter's change subscription active; do not
  retire the adapter or dispose the client merely for that reset. When actually retiring/replacing an adapter, invalidate its
  prepared events, reject later calls through that retired adapter, unsubscribe, and remove any app-owned registry references.
  If the client is retained, create the replacement adapter and its change subscription before preparing new events;
  never reuse the unsubscribed adapter or transfer its prepared events. If the app already owns and disposes the client on
  replacement/shutdown, retire its adapters first, then follow that existing disposal policy. SDK disposal alone does not
  release references held by the app. Do not add another SDK client or change page-exit behavior merely to wire cleanup.
  This guard prevents a request that starts after a session change; a session change during an already-started call still
  follows the SDK result/`Auth_SessionChanged` rules above and must not trigger an app-level resend.
  The diagnostic order is `attempt` → final guard → SDK dispatch. If the final guard detects a session change after
  `attempt`, append `stage=build, reason=session_changed`; this supersedes the attempt-only state and means
  `skipped (session changed; not sent)` in the report, not an ingestion-pending event or a defect to fix.
  Even when preparation and sending happen in one synchronous adapter entry, diagnostic callbacks can change the session
  or dispose/replace the client: keep the same final guard after the attempt logger, as shown in the sketch.
- Keep the shared transport outside screen/scene lifetimes. Remove screen-scoped listeners on unmount/shutdown, not the shared
  client. `session.on()` allows duplicate registration of the same function; pair each scoped registration with its returned off().
- For Vite HMR, follow the framework guide's dispose + accept/invalidate boundary (TypeScript may require optional chaining).
  Do not add shared client.dispose() to React effect cleanup, Vue unmount, visibilitychange, or tab-closing handlers merely
  for Analytics. Preserve an existing or explicitly requested shared-computer/session-ending disposal policy; disclose that
  it cancels in-flight Analytics, including keepalive, rather than removing that privacy behavior. Do not attach screen-only
  AbortControllers to sends that must survive screen changes.
- Timers and asynchronous callbacks that can outlive the client check `axyl.isDisposed()` before SDK access and after awaiting
  work. HMR dispose emits no change event; explicitly clear app-owned timers/listeners when replacing the client.
- Keep individual batches well below 64KiB UTF-8 if page-exit survival matters. The browser's in-flight keepalive limit is
  shared across the page; SDK calls do not automatically split a large batch. Normal-time sending is preferred to an exit-only
  pagehide/unload flush. Waiting for refresh/retry at tab close can still lose a call; never promise guaranteed delivery.

## 7. Periodically sent events

Do not implement an event whose definition requires periodic sending, such as app_session_maintain, as a single inserted call.
Confirm the exact interval, the start and stop conditions, and the property names from the description and attributes in the
get_event_spec tool call result.

Implementation requirements:

- Start it on a successful login and stop it on logout or session expiry.
- Keep exactly one periodic execution routine per session.
- If existing heartbeat/keep-alive logic exists, reuse it but confirm that the defined interval matches.
- In Unity, use a wait that is unaffected by timeScale.
- Ensure the necessary state survives scene transitions.
- Accumulate the interval measurements since the previous send and reset them after sending.
- Measure the time entering and returning from background separately.
- Do not put 0 in for an unconfirmed interval value. 0 is aggregated as a valid measurement.

For JavaScript concurrent-user heartbeats:

- Keep the interval and aggregation meaning from the existing event definition; do not invent a new active-user metric or timeout.
- Do not stop merely because document.visibilityState is hidden, and do not equate hidden with logout/disconnection. Continue
  attempting the defined schedule while the session remains valid. Browsers may throttle/freeze it; do not promise exact timing.
- On resume/reconnection, recheck the current session and resume with current occurrence time. Do not synthesize missed
  heartbeats at past scheduled times or burst-send a backlog. Guard against duplicate routines or double sends from both the
  timer and visibility/pageshow handlers.
- Measure actual elapsed values only as the event definition requires; do not multiply callback count by the configured interval
  or silently treat background duration as active play time.
- One routine means one per page/client/current session, not one across all tabs. Tabs have independent login sessions and can
  represent different accounts. Do not add a cross-tab leader/lock or change existing user/device deduplication semantics.
- Report that browser suspension can undercount concurrent users. Server connection/session-based measurement is a separate
  design when exact presence is needed; generating server HTTP/Fluentd send code remains outside this skill.

If you cannot find the login and logout points or the required measurements, do not add periodic execution logic at an arbitrary
location — report it as an unconfirmed item.

## 8. Code verification

### 8.1. Unity

- Perform the Unity compile or whatever static checks are possible.
- Confirm that the using/import statements and the types used exist in the actual project.
- Confirm that the 4 directly sent required properties (deviceId, eventTime, eventName, identifierProvider) are in `ClientLogEvent` fields, and that
  guid and the event properties are placed flat in `AdditionalProperties`.
- Confirm that deviceId, eventTime, and eventName are neither missing nor empty. In particular, confirm that `EventTime` is set on
  every construction path so that the `0001-01-01` default is never sent.
- Confirm that `UserId` is not set, that `IdentifierProvider` is `ClientLogEventIdentifierProvider.Hive`, and that appId and
  appIdGroup are not put in the request.
- Confirm that every `AdditionalProperties` value is a valid JSON value string (strings quoted and escaped).
- Confirm that no `AdditionalProperties` key is `eventTime`, `eventName`, `deviceId`, `userId`, or `identifierProvider`.
- Confirm that the Analytics module (`com.com2usplatform.hiveaxyl.analytics`) is installed from the same supported source and at
  the same version as `com.com2usplatform.hiveaxyl.core`, and that `AddAnalytics()` is registered
  exactly once in the existing Initialize call.
- Confirm that every installed Hive Axyl package comes from a supported source (scoped registry, or a developer-supplied local
  `file:` distribution) and has the same version (section 1.1).
- Confirm that every send point runs after `HiveBootstrap.Initialize` in the startup path (check the bootstrap's execution order
  against the objects that send).
- Confirm that `IAnalyticsService` is obtained once with `HiveCore.TryResolve` after `HiveBootstrap.Initialize` returns,
  and that the send path does not resolve it.
- Confirm that game code calls one adapter entry that cannot throw: reading deviceId, serializing values, and building run
  in one try that records `stage=build`; `CollectClientLogAsync` runs in a second try that records `stage=exception`; results
  are recorded with kind and code (including an unexpected result type); the attempt line records `deviceIdFallback=true`
  whenever the sent deviceId is `"0"` or `"unknown"`; and the send-log helper cannot throw.
- Confirm that deviceId is always sent regardless of auth state, with no branch on login status.
- Confirm that DeviceKey satisfies the constraints: 22–64 characters, ASCII excluding whitespace and control characters.
- Confirm that auth and Analytics use the app-managed DeviceKey together and that it persists across app restarts.
- Confirm that DeviceKey was not embedded as a fixed string in the app code.
- Confirm that DeviceKey is not regenerated per event or per session.
- Confirm that the `"0"` or `"unknown"` fallback was used only when the DeviceKey exposure point could not be found, and that it
  was reported as an item needing further review.
- Confirm that the confirmed DeviceKey source is filled before the first send (for example created on first run before any
  event); if events can be sent before it exists, report it as an item needing further review, because those events go out
  under the shared fallback.
- Confirm that guid is generated per event and that the same value is recorded in the central send log.
- Confirm that no queue was created that retroactively attributes pre-login events to a later PlayerId.
- Confirm that no property name starting with `_` was created in the game payload.
- Confirm that the user chose, for `os` and `country` (and any other same-name property get_event_spec requires), between the
  hiveAttributes value and a game-sent eventAttributes value, and that the code follows that choice. If the game sends `os`,
  confirm it is mapped to the Hive code value.
- Do not verify the auto-collected properties with an HTTP sample send. Running the actual game client is a real send: apply
  sample_validation.md section 5 (exclusion plan and separate approval) first. Then query `query_adhoc` by AppID and eventName
  for each KST date of the run separately with `limit=100` and confirm them in the actually ingested rows. If the test rows can fall
  outside those 100 rows (more than 100 rows on a single KST date), use the `filters.deviceId` lookup in sample_validation.md section 5
  instead; it needs the identifier printed by the temporary QA diagnostic added before the run.
- In the ingested rows, confirm that the top-level `userId` and `appId` are filled and that the header values (`os`, `lang`, and so on)
  arrived in hiveAttributes. For pre-login sends, confirm that `userId` is `"0"`.
- Confirm that no common properties beyond os, market, serverId, and country were mixed into every event regardless of the event definition.
- Confirm that the common context enrichment properties' value sources and meanings are confirmed, and that unconfirmed values were omitted.
- Confirm that the periodic execution logic is not created twice and that the start and stop points are connected.
- Review whether the `CollectClientLogAsync()` result is branched into `Success`, `Failure`, and `UnknownOutcome` with only `Success`
  treated as success, and whether the types and signatures were confirmed from the installed SDK.

### 8.2. JavaScript / TypeScript

- Run the project's available typecheck/build/static checks after inspecting scripts; include production SSR build when applicable.
  Verify script-only installation separately when it is the actual project mode. Do not claim these checks ran if unavailable.
- Confirm registered analytics module, successful browser-only initialization, no duplicate SDK copy/client, no placeholder App ID
  or Client ID, and no Client Secret in browser code.
- Check request envelope, flat scalar properties, required values, event occurrence time, per-event guid, identifierProvider hive,
  no direct userId/appId/appIdGroup, and the correct auth deviceKey or documented fallback for Analytics-only use.
- Verify initial session state and change subscription, account replacement/refresh halt/logout, storagefallback subscription timing,
  memory deviceKey reuse, and listener/timer cleanup under StrictMode, HMR, navigation, and scene transitions.
- Confirm that game code calls one adapter entry that cannot throw: guid creation, the initial `isDisposed()`
  check, `deviceKey()`, and event construction run in one try that records `stage=build`. Then verify
  `attempt` → final client/session/dispose guard → SDK dispatch, with no await or app callback between the final guard and
  dispatch. The second try may record `stage=build` for guard rejection without an SDK call; SDK exceptions/rejections
  record `stage=exception`. Results are recorded with kind and codes; the attempt line records `deviceIdFallback=true` whenever
  the sent deviceId is `"0"` or `"unknown"`; and the log helper cannot throw.
- Exercise SDK usage exceptions and errors whose `name` cannot be read: diagnostics preserve known safe exception names,
  including `AxylUsageError`; unknown or unreadable names become `Error`, and formatting cannot throw into game code.
  For a gameplay/UI reset retaining the client and adapter, verify that change tracking remains active. For actual adapter
  retirement/replacement, verify that old references/listeners are released, old preparations and later calls are rejected,
  and any replacement adapter subscribes before preparing events. Verify client disposal only where the app's existing
  ownership/disposal policy requires it; do not add disposal to a shared-client reset for Analytics.
- Confirm only success is accepted; failure/unknownOutcome/rejection are handled without raw or sensitive logging or automatic
  app-level resend. Match app diagnostic eventName/guid to result traceId/code; SDK logger alone is insufficient.
- Where applicable to the requested events and existing modules, exercise login-before/after events, hidden-tab/resume scheduling,
  no backfill, no duplicate timer, and same/different accounts in multiple tabs. Check cancellation, network loss, and batch
  size/keepalive. Do not add tab-close dispose for Analytics; preserve intentional shared-computer disposal and report log loss.
  Do not add login or heartbeat infrastructure solely to execute an inapplicable test.
- Exercise an attempt diagnostic callback that changes the session or disposes/replaces the client, even for immediate
  sending: the final guard must prevent SDK dispatch and append the corresponding build reason after attempt.
- If preparation and sending are separated, test prepare→login→send from anonymous state and prepare under A→switch to B→send:
  both must return false with `reason=session_changed` and zero SDK requests. Also check logout/relogin as the same player,
  A→B→A, and client replacement; they invalidate old preparations. With no session change, or only token refresh, a valid
  preparation remains sendable once with its original eventTime/guid. Use synthetic sessions and intercepted transport for
  these checks when available; no real login or Analytics send is required.
- In actual SDK ingestion, check top-level appId/userId/deviceId, pre-login userId `"0"`, hiveAttributes.os `WebGL`, and
  `_dataSource=axyl_custom_sdk`. If direct enrichment was chosen, check eventAttributes.os `WebGL` and market `DIRECT`.
  Optional automatic headers are confirmed only when observed; do not copy Unity-only values into the report.
- Keep SDK execution verification distinct from HTTP run_etl_simulation. Follow sample_validation.md for real sending approval
  and metric contamination prevention. A failed or unperformed browser run is not a successful SDK validation.
