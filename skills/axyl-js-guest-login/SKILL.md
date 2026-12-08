---
name: axyl-js-guest-login
description: 'Hive Axyl JS SDK guest sign-in for a web or HTML5 (H5) browser game, using the login recipe. Use for a "Play as guest" button, creating a guest, signing a saved guest back in after a reload (staying signed in after a reload in general: `axyl-js-session`), where to keep the guest credential (`sessionStorage` when available, or page memory when storage is blocked or the next person on a shared computer must never get the previous guest) and grant keys for new guests. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Guest sign-in in a browser game

Wires a "Play as guest" button to the login recipe.
The first press creates a guest. Later presses in the same tab sign the same guest back in while the holder keeps its credential, also after a reload. A game for shared computers can work differently (see "Shared computers").
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared `login` from `createLogin` (`axyl-js-setup`), the client from `createAxyl` when the game follows "Shared computers", and a way to get a grant key from the game server if it can issue one.
**App owns:** the guest credential holder, the button and its busy state, messages per code, the `isBlock` check, and the start-over and link offers.

## Wire it

Follow [`guest-login.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/guest-login.ts). Copy its holder and button into the game and fill in the `// APP:` marks. For a game under "Shared computers" that keeps the credential in page memory only, replace the example holder with one that starts empty and never reads or writes `sessionStorage`.
It imports `FetchGrantKey` from `custom-login.ts` and `enterGameUnlessBlocked` from `initialization.ts`. Copy those too, or replace the imports with the game's own code. Without a game server that issues grant keys, drop the `fetchGrantKey` parameter.

1. Create one guest credential holder per page. Share it with the account link button.
2. Wire the button. With no saved credential, call `login.guest()`. With one, call `login.restoreGuest(credential)`.
3. Keep the button busy from before any grant-key fetch until `guest()` returns, and ignore presses meanwhile. A second press could otherwise create a second guest.
4. When the game server can issue grant keys, get a fresh one before each `guest()` call and pass it as `grantKey`. If the server gives none, show an error and do not call the SDK.
5. Save the credential from `guest()` whenever the result carries it, not only on `success`:

   ```ts
   const created = await login.guest(grantKey === undefined ? {} : { grantKey })
   if (created.guest) holder.current = created.guest // also on businessOutcome or failure
   ```

6. On `success` from `guest()`, enter the game after the sign-in result check in step 3 of "Wire it" in `axyl-js-session`, as for every sign-in `success` below. A new guest's `isBlock` is always `false`, because the creation response reports no restriction. Call `auth.getBlockStatus()` if you need it.
7. On `success` from `restoreGuest()`, check `isBlock` before gameplay starts. The result does not repeat the credential. Keep the one you hold.
   On `invalid_guest_token`, show a "Start over" button that clears the holder, as `startOver()` in the example does, and the game's provider or username sign-in where it has one (see "Keep the guest recoverable").
8. Tell guest players that closing the tab for good loses the account and what it bought. When the credential lives in page memory only, by design or because storage is blocked, a reload loses it too (see "Shared computers"). Offer account linking before they build progress or buy items (`axyl-js-link-provider`). A game with username sign-in can link a username and password ("Link a username" in `axyl-js-link-provider`). A game without provider or username sign-in has nothing to link: give the warning only.

## Where the credential lives

The credential is a `GuestCredential`: `guestPlayerId` and `guestToken`. Treat it like a password.

- Keep it in `sessionStorage` only, under the game's own key, such as `mygame:guest`. The SDK's keys start with `hiveaxyl:`. A game for shared computers can keep it in page memory instead (see "Shared computers").
- Store only `guestPlayerId` and `guestToken`. Never store the access token next to it.
- Never put it in `localStorage`, IndexedDB, cookies, logs, analytics or error reports. It stays valid until the player links a first sign-in provider or a username, or deletes the account, so on a shared computer the next person would get the account.
- Browsers have no secure storage. Any script on any page of the game's origin in this tab can read `sessionStorage`. Keep untrusted scripts off that origin.
- In `sessionStorage`, it survives a reload and goes away when the tab is closed for good. Held only in page memory, it is lost on a reload. A browser that reopens a closed tab or restores a session brings it back. A duplicated tab copies it.
- Wrap every `sessionStorage` read and write in `try`/`catch`. When storage is blocked, keep the credential in memory until a reload.
- Where players share computers, see "Shared computers".

## Keep the guest recoverable

- Never call `restoreGuest()` on page load. Signing in stays a player action: the button restores the guest.
- Once `guest()` returned a credential, keep it through every later result of `guest()` and `restoreGuest()`. The next press restores that guest. Only the cases below and "Shared computers" drop it. Never create another guest because a later step failed.
- A failed `restoreGuest()` never creates a new guest and never removes the credential.
- `invalid_guest_token` means this credential no longer signs in. Linking a first sign-in provider or a username has this effect, so the account is not necessarily lost. The page cannot tell which provider was linked, perhaps in another tab or on another device. Offer the game's provider or username sign-in where it has one, and starting over as the player's own choice. After an account deletion whose result was unclear, the account may be gone or linked in another tab, so offer both (`axyl-js-api-calls`).
- Starting over clears the holder, so the next press creates a new guest. A new guest is a different account.
- After a link `success`, drop the credential when its `guestPlayerId` equals the result's `playerId`. For a direct username link, that is `r.data.playerId`, and only after the `success` passes the checks in `axyl-js-link-provider`. After `provider_already_connected`, `provider_type_already_exists` or a `withdrawPlayer` `success`, drop it when its `guestPlayerId` equals the player ID read right before that call (`axyl-js-link-provider`, `axyl-js-api-calls`).

## Shared computers

With the `sessionStorage` holder, the next person who presses "Play as guest" in the same tab gets the previous guest. Offer a start-over the player chooses, and account linking when the game has provider or username sign-in.

When the request says the next person must never get the previous guest:

- Keep the credential in page memory only, not in `sessionStorage`. A reload or leaving the page then loses that guest. Tell the player so, and offer linking before they leave when the game has provider or username sign-in.
- On `pagehide`, call `dispose()` and show the sign-in screen. On `pageshow` with `persisted` set, reload the page. Otherwise the back/forward cache brings back the session and the credential. This `dispose()` also cancels analytics logs still being sent (`axyl-js-api-calls`). Send important logs earlier.
- Add an "End session" button. Tell the player beforehand that it loses an unlinked guest. While the player is signed in, it calls `login.logout()` first, because `dispose()` sends no sign-out request.
- When "End session" leaves the player no longer signed in on this page (`axyl.session.isSignedIn()` is `false`, as after `success` or a network error that still cleared the session), make sure the sign-in screen shows. The `change` listener usually showed it already. Clear the holder, call `dispose()` if the client is still live, and reload at once, however much the counter rose during the call.
- On `guest_signout_blocked`, the session stays. Warn again that leaving loses this guest, and offer linking first when the game has provider or username sign-in. Only when the player confirms, show the sign-in screen, clear the holder, call `dispose()` and reload. Before the warning and again right after the confirmation, check that the counter from step 2 of "Wire it" in `axyl-js-session` and `axyl.session.playerId()` still equal the values read before `logout()` and that `axyl.isDisposed()` is `false`. If not, do nothing: the `change` listener owns the screen.
- On any other result while the player is still signed in, such as `Aborted`, handle it as `axyl-js-logout` says. The holder stays, and the player can press "End session" again.
- When the `change` listener reports `signedOut` for any reason, such as `refreshRejected` or `refreshHalted`, clear the holder too. Otherwise the next person could restore the previous guest. Include this in the warning that a reload loses the guest.
- When the holder keeps a credential while no one is signed in, as after a failed sign-in, show "End session" on the sign-in screen too. There is no session to sign out, so it clears the holder, calls `dispose()` and reloads. Otherwise a player who leaves after the failure hands the guest to the next person. The same player can still press "Play as guest" again first.

## Grant keys

- A grant key comes from the game server. It lasts 60 seconds and works once. Never store, log or reuse it.
- Pass it exactly as the game server got it. A key in the wrong format ends as `failure` with `InvalidArgument` (`externalCode` `invalid_parameter`), not as `invalid_grant_key`.
- `grant_required_missing` means the console requires a key for new accounts. Show a message. The player's next press passes a fresh key from the game server as `grantKey`. Never call again by yourself. A game without its own server cannot get a key: report that the developer must allow guest accounts without a grant key in the console.
- `invalid_grant_key` means the key expired, was used or is wrong. Show a message and let the player try again. That press gets a fresh key. Never call again by yourself.
- Once the creation request was sent, the server may have used the key. The player's next try gets a fresh key.
- `restoreGuest()` needs no key.

## Results to handle

- `failure` with `Aborted` and `step` `validate`: another recipe call, such as a login or a link, is running. Nothing was sent. Offer a retry.
- `failure` with `Aborted` and `step` `sessionSetup`: the session changed while the tokens were issued. Offer the sign-in again only while `axyl.session.isSignedIn()` and `axyl.isDisposed()` are both `false`. Otherwise another sign-in finished and the `change` listener owns the screen, or after `dispose()` the code that called it does.
- `failure` with `InvalidArgument` and `step` `validate` from `restoreGuest()`: the credential is missing or blank. Nothing was sent.
- `failure` with `Cancelled`: the `signal` or `dispose()` stopped the call.
- Any other `businessOutcome`: show a message for its `code`, keep the credential and let the player retry.

## Verify

- [ ] With no saved credential, the button calls `guest()`. With one, it calls `restoreGuest()`. A failed restore never creates a guest.
- [ ] `restoreGuest()` runs only from the player's press, never on page load.
- [ ] The credential is written only to `sessionStorage` under the game's own key, or kept in page memory only. Nothing writes it, or any token, to `localStorage`, IndexedDB, cookies, logs or analytics.
- [ ] A credential carried by a `businessOutcome` or `failure` from `guest()` is kept.
- [ ] A second press while a guest is being created does not create another guest.
- [ ] Each `guest()` call that passes `grantKey` gets a fresh key from the game server. No key is stored, logged or reused.
- [ ] `isBlock` is checked after `restoreGuest()` before gameplay starts. Every `guest()` and `restoreGuest()` `success` is used only after the check in step 3 of "Wire it" in `axyl-js-session`.
- [ ] After `invalid_guest_token`, the player can choose to start over, which clears the held credential. Provider or username sign-in is offered too when the game has it.
- [ ] Guest players are told that closing the tab for good, or a reload when the credential lives in page memory only, loses the account and its purchases. When the game has provider or username sign-in, linking is offered before they build progress or buy items.
- [ ] A reload shows the sign-in screen. The next "Play as guest" press restores the saved credential, or creates a guest when the holder is empty, as in a page-memory game or with blocked storage.
- [ ] The credential is dropped after a link `success`, `provider_already_connected`, `provider_type_already_exists` or a `withdrawPlayer` `success` only when its `guestPlayerId` matches that player, before any counter check returns.
- [ ] When the request says the next person must never get the previous guest, the credential lives in page memory only, `pagehide` calls `dispose()` and shows the sign-in screen, a `pageshow` with `persisted` reloads, and "End session" warns the player and, while the player is signed in, calls `login.logout()` first. When no one is signed in on this page after it (`isSignedIn()` is `false`), it makes sure the sign-in screen shows, clears the holder, calls `dispose()` if the client is still live and reloads at once, however much the counter rose during the call. On `guest_signout_blocked`, it warns again and offers linking first when the game has provider or username sign-in, then shows the sign-in screen, clears the holder, calls `dispose()` and reloads only if the player confirms. Before the warning and after the confirmation, the counter and `playerId` read before `logout()` are unchanged and the client is live. On any other result while still signed in, the holder stays. A `signedOut` `change` for any reason also clears the holder. While a credential is held but no one is signed in, as after a failed sign-in, the sign-in screen shows "End session", which clears the holder, calls `dispose()` and reloads.
- [ ] Source review, type checks and a browser run are reported separately.

<!-- axyl-shared: js/installed-sdk.md -->

## Installed SDK

- Check the project first. If `package.json` lists `@com2usplatform/hiveaxyl` or a page loads its `<script>` bundle, this is a JS SDK project. Otherwise, a project with `Packages/manifest.json` is a Unity project: stop and use the Unity Hive Axyl skills. A browser project that neither lists the package nor loads its `<script>` bundle, or that has no `createAxyl` call yet, starts with `axyl-js-setup`.
- Before you write code, read `node_modules/@com2usplatform/hiveaxyl/package.json` for the version, then the package's `llms.txt` and `README.md`. For a `<script>` bundle, the version is the one in its URL. Read `llms.txt` and `README.md` at the package root of that URL, `/npm/@com2usplatform/hiveaxyl@<version>/` on jsDelivr.
- The installed package wins over this skill. If its version differs from `sdk-version` or its guide says otherwise, follow the package and report the difference.
- Never change the installed version. `@com2usplatform/hiveaxyl` is the only official package. Never install a package with a similar name.
- Take method names and request shapes from the package's type declarations. Never invent them.
- The recipes, their usage examples and the callback page are not in the package. Copy them from the [example repository](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/tree/v1.1.0). Recipe functions are app code, not SDK APIs.
- When you finish, report source review, type checks and a browser run separately, and say which of them did not run.

<!-- /axyl-shared -->

<!-- axyl-shared: js/results.md -->

## Results

- Module calls return `success`, `outcome`, `unknownOutcome` or `failure`. Recipe calls return `success`, `businessOutcome` or `failure`. `login.provider()` adds `redirecting`, and `openPayment()` adds `notFound`. `completeProviderRedirect()` returns `null` on a normal visit.
- Branch on `kind`, then on `code` or `error.code`. Give every `switch` on a kind, `reason`, `step` or enum value a `default` branch. Later versions may add values.
- Never parse `message`. It is English text for developers. Choose the player's message by code. Show a general message for an unknown code and log the code. For a recipe result, log its `step` with the code.
- Log only `kind`, `step`, `code`, `error.code`, `error.externalCode` and the trace ID (`traceId`, or `error.traceId` for a `failure`). Never log the whole result. Its `raw` can hold a payment receipt or a payment page URL.
- Network, server and browser problems never throw from SDK calls or recipe flows. They return a `failure`. For such a problem, only the Web Crypto helpers `axyl.auth.newPkce()` and the payment recipe's `accountUuid()` reject.
- `AxylUsageError` is thrown only when the code must change: invalid options, an unregistered module, a call after `dispose()`, or `createAxyl` during server rendering. Fix the code. Never wrap SDK or recipe calls in a `catch` that hides it.
- After `Cancelled` or `DeadlineExceeded`, the server may still have done the work. Check the state before you send the request again.
- A failed query is not an empty list. Keep showing the last data for the same player and offer a retry. With no earlier data for that player, show an error with a retry, not an empty state.

<!-- /axyl-shared -->

<!-- axyl-shared: js/session-rules.md -->

## Session rules

- The access token and the refresh token live in SDK memory only. Never write them to `localStorage`, `sessionStorage`, IndexedDB, cookies, logs or analytics. The guest credential (`guestToken`) is the one exception: keep it only where `axyl-js-guest-login` says, and never in logs or analytics.
- A reload or a new tab starts signed out. Show the sign-in screen. Never try to restore a session from storage.
- Read the starting state with `axyl.session.isSignedIn()`. Subscribing to `session.on('change')` does not send the current state. Switch to the sign-in screen on `change` when the session ends, and accept unknown `reason` values. Enter the game from the sign-in result after its `isBlock` check, not from `change`.
- One `failure`, `Unauthenticated` included, does not mean the player signed out. Wait for `change` to say so.
- Send `await axyl.session.getAccessToken()` only to your own game server. Never put it in URLs, logs or analytics. The SDK never gives out the refresh token.
- Keep the client in a module or closure variable. Never put it on `window` or another global, where any script could read the access token.

<!-- /axyl-shared -->
