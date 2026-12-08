---
name: axyl-link-provider
description: "Links a provider account, including a username and password, to the signed-in Hive Axyl player in Unity. Use for guest-to-provider linking, acquisition, ownership conflicts and post-link reconciliation while preserving the current account. Does not implement provider login or account merging."
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.0
  engine: Unity 6000.0+
---

# Link a provider to the current player

Adds a provider account to the signed-in player without changing the session. The
Installed SDK, SDK results and Login metadata sections below apply to every step.

**Inputs:** a live session and the chosen route's configuration, or an
already-acquired token and user ID with their `Provider` value; for Username,
the username and exact typed password.
**App owns:** UI, storage, conflict choices and result types.

## Flow

1. Resolve `IAuthService` and `ISessionManager` and require a live session before
   opening provider UI; check cancellation.
2. Capture the originating player and session. The recipe keeps `session.AccessToken`
   and aborts if it changed after acquisition, a refresh included; the app may tell a
   same-player refresh from an account change, but never links whichever account is
   current.
3. Acquire the credential with the chosen route below, or validate the supplied one.
   Dismissal, cancellation, an unknown result or a failure stops here.
4. Recheck the player, session and cancellation, then call
   `auth.LinkProviderAsync(new ProviderLinkRequest { ProviderId = provider,
   ProviderUserId = providerUserId, ProviderToken = providerToken },
   new ApiCallContext { Token = ct })`, coordinated so an account change cannot
   retarget it. Linking never calls `LoginProviderAsync`, exchanges an Axyl code or
   calls `SetSession`.
5. On `AuthLinkProviderResult.Success`, check `Data.PlayerId` against the originating
   player and `Data.ProviderId` against the requested provider; require a nonempty
   `Data.ProviderUserId`. For external providers, compare it with the acquired user
   ID. For Username, retain it as the server-issued account identifier: never compare
   it with the input username or leave a valid success pending because they differ.
   The first provider link invalidates that player's guest token: retire a saved
   guest credential only when its player ID matches, and keep other players'.

| Route | `Provider` | Read |
|---|---|---|
| Username and password | `Username` | Username linking below |
| Sign in with Apple | `SigninApple` | [Apple](references/apple.md) |
| Google Credential Manager (Android) | `Google` | [Credential Manager](references/credential-manager.md) |
| Google Play Games (Android) | `GooglePlayGames` | [Play Games](references/gpg.md) |
| Native Steam ticket | `Steam` | [Steam](references/steam.md) |
| Browser Google/X OAuth, Apple or Steam OpenID | `Google`, `X`, `SigninApple`, `Steam` | [WebAuth](references/webauth.md) |

External provider routes stop at the token and user ID. Register the addon (for example
`.AddAppleSignIn()`) in the app's single `HiveBootstrap.Initialize` builder next to
`AddAuth()`, never at link time. The addon namespaces are `Hive.Axyl.Auth.Addon.Apple`,
`.CredentialManager`, `.GPG`, `.Steam` and `.WebAuth`; a missing port or
configuration ends that route. Use the route's real `Provider`; never cast another
enum or default an unknown provider to `X`. A native Steam ticket stays alive
until the link settles, then its owner releases it.

## Username linking

Use `Provider.Username`, `ProviderUserId = username` and `ProviderToken` = lowercase
hex SHA-256 of the exact UTF-8 password (no trim, case kept). Never send the raw
password. Call `LinkProviderAsync` directly; do not log in or create a separate
player first. The request takes the username, not a previous login's numeric ID.
The response `ProviderUserId` is the server-issued account identifier (a string),
also returned in login `ProviderList`; it is not the input username. Handle its
refusals as listed under Username refusals.

## Conflicts

| `AuthLinkProviderResult` | Handling |
|---|---|
| `ProviderOwnedByOther` | Another player owns it: ask for the app's account choice; never switch or merge automatically |
| `ProviderTypeAlreadyExists` | This player already has that provider type: do not overwrite or retry |
| `ProviderAlreadyConnected` | This pair is already linked: reconcile instead of repeating the link |
| Any other result | Keep its meaning, the session and recovery data; never treat it as success |

## Username refusals

These results refuse the Username input; they are not account conflicts. Nothing
was linked and the session is unchanged. Tell the user what to change; never route
them to the conflict handling, offer an account switch, show only a generic link
failure or resend the same input automatically.

| `AuthLinkProviderResult` | Tell the user |
|---|---|
| `UsernameAlreadyExists` | The username is taken: ask for a different username |
| `UsernameVerifyFailed` | The username or password is incorrect |
| `InvalidUsernameFormat`, `InvalidPasswordFormat` | The username or password format is invalid: ask for corrected input |

## Uncertain link

After a cancellation once dispatched, an unknown result or an `IUntypedProblem`, the
server may already have linked. A timeout has no dedicated result or error code: it
is one of these technical failures. Keep the guest credential and recovery data, and
do not retry blindly.

- `GetProviderListAsync` is the provider catalog for the app and country, not this
  player's links, so it cannot confirm the link. There is no linked-account read.
- A fresh successful login for the same player (for example
  `LoginWithAccessTokenAsync`) can confirm the exact `ProviderId` and
  `ProviderUserId` in its `ProviderList`. Never reauthenticate or install a session
  automatically; if the app chooses to, use its login flow and account guards. A
  guest re-login may fail once the link has invalidated the guest token.
- For Username, use the server-issued ID from the link response, not the username.
  If that ID is unavailable after a lost response, keep the attempt unconfirmed;
  a provider-type match alone cannot identify the requested username.
- A different player, a match on provider type alone, a cached pre-link list or a
  cancelled wait confirms nothing and authorizes neither a retry nor a deletion.
  Report the gap when no confirmation is available.

## Verify

- [ ] No live session stops before provider UI; an account change during acquisition
  aborts the link.
- [ ] `LinkProviderAsync` receives the route's `Provider`, token and user ID; no
  login, code exchange or `SetSession` runs.
- [ ] Username sends the username and password hash; success and confirmation use
  the server-issued ID without comparing it to the input username.
- [ ] The three conflicts stay distinct, with no automatic account switch.
- [ ] A taken username asks for a different username and is reported neither as a
  conflict nor as a generic failure; no Username refusal is resent automatically.
- [ ] An uncertain result keeps the guest credential and is not reconciled from
  `GetProviderListAsync`; success retires only the matching player's guest credential.
- [ ] Steam tickets are released only after the link settles, when that route is used.

<!-- axyl-shared: core/installed-sdk.md -->

## Installed SDK

- Read `Packages/manifest.json`, the lock file and each resolved `package.json`.
  All `com.com2usplatform.hiveaxyl.*` packages must be the same release (UPM does
  not enforce this); `com.hive.axyl.*` packages are a release before 1.0.0-rc.9.
- The installed SDK wins for APIs, types and contracts. If its release differs
  from this skill's `sdk-version`, apply a step only after its fields, result
  variants, platform support and failure behaviour match; otherwise stop at that
  step and report what is missing. Never change the installed version.
- The app owns UI, storage, the device key and orchestration. Sample and recipe
  classes are not SDK APIs.

<!-- /axyl-shared -->

<!-- axyl-shared: core/results.md -->

## SDK results

Match each call's concrete result and read `Success.Data` only after checking the
fields the next step needs. The markers live in `Hive.Axyl.Contracts.Result`.

| Result | Handling |
|---|---|
| `IUserCanceledOutcome` | The user dismissed OS or provider UI: stop this attempt quietly |
| `IUnknownOutcome` | Keep `Code` and `RawJson`; never treat it as a known refusal or a success |
| `IUntypedProblem` | Technical failure in `Problem` (`HiveError`): network, timeout or caller `Cancelled` |
| Other typed variant | Only that call's documented meaning |

Pass `new ApiCallContext { Token = ct }` and check cancellation before each
follow-up call; a request cancelled in flight may still have taken effect. Never
branch on HTTP status, exception text or raw bodies, and never log tokens or
credentials.

<!-- /axyl-shared -->

<!-- axyl-shared: core/auth-account.md -->

## Login metadata

- `LoginResponseData` carries `PlayerId`, `CreatedAt`, `AuthorizationCode`,
  `ProviderList` (`ProviderId`, `ProviderUserId`, `ProviderIndex`) and `IsBlock`.
  Other responses carry only their own fields. Account creation
  (`GuestCreateResponseData`, `UsernameCreateResponseData`) returns `PlayerId`,
  `CreatedAt` and `AuthorizationCode` (guest also `GuestToken`), with no
  `ProviderList` or `IsBlock`. Token refresh returns tokens only, so earlier
  metadata stays stale and block status unknown. Never invent missing fields.
- Return the supplied fields in an app-owned result tied to that player and
  attempt; the SDK session keeps only tokens, player ID and expiry. The app decides
  what to persist; authorization codes stay transient.
- `ProviderList` lists the links at that response; it is not the provider catalog
  from `GetProviderListAsync`. `Guest` appears only for a pure guest. An empty list
  or a default value is not proof of no links.
- `CreatedAt` is not a new-player flag. `IsBlock` is account status for the app to
  handle, not a transport failure.

<!-- /axyl-shared -->
