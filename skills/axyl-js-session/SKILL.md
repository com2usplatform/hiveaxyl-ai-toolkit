---
name: axyl-js-session
description: 'Hive Axyl JS SDK session handling for a web or HTML5 (H5) browser game: sign-in state, `change` events and the player access token for the game server or backend. Use for calling your own game server with the player token in an `Authorization` header (`getAccessToken()`), login state, "keep me signed in after a refresh", auto login, token refresh or expiry, or saving or storing the access token. The web SDK restores no session. For a request to store the token or restore a session, this skill explains the rules, offers choices and asks before any code change. It never writes storage or restore code, even when asked again. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Follow the session in a browser game

Shows the right screen for the sign-in state, answers requests to keep players signed in, and gets the access token to the game server.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the client and the shared `login` from `axyl-js-setup`, and the game server endpoint that needs the player, if any.
**App owns:** the screens, the `change` listener, the request to its own game server and that server's token check.

## Wire it

Follow [`initialization.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/initialization.ts). Its `initAxyl` adds the listeners and shows the first screen. Its `APP:` comment says to clear the player's cached data and drop results of calls started for the previous player only on `signedOut`, and its `change` listener does not read `playerId`. Step 2 also does both when the `playerId` changes.

1. Right after `createAxyl`, before any `await`, add the `storagefallback` listener. A later listener misses the event. `axyl.session.isStoragePersistent()` tells you later.
2. Add one `change` listener and keep the `playerId` it last saw. On `state` `signedOut`, show the sign-in screen with its `reason`. On `signedOut`, and on `signedIn` with a `playerId` other than the last one, clear the player's cached data, such as mail, links and balances, and drop results of calls started for the previous player. When another player signs in without a sign-out, `change` sends only `signedIn` with the new `playerId`.
   To drop those results, keep a counter that the `change` listener raises on every event, as `axyl-js-purchase` counts every `change` event. Read it when a call starts, and after the `await` use the result only when the counter is unchanged and `axyl.isDisposed()` is `false`. A dropped result still ends its call's waiting state, such as a spinner, and shows nothing else. You may log its `kind` and code first. A write it sent, such as a coupon redeem or a link, may have taken effect. Read that state again from the server under a new counter check while its player is signed in, now or after their next sign-in, such as the mailbox for a coupon reward. A link the game did not record stays unknown, because no call lists links (`axyl-js-link-provider`). A call already sent can return `success` after the session changed, and comparing `playerId` alone misses a switch from player A to B and back to A during the call. A new sign-in by the same player raises it too, so its earlier results are dropped as well. A `success` of `changeUsernamePassword` or `withdrawPlayer` usually ends its own session before the `await` returns, and that raises the counter once. Show that `success` only when the counter is exactly one above the value read at the start, `axyl.session.isSignedIn()` is `false` and `axyl.isDisposed()` is `false`: the one change was the end of the session that started the call, whatever ended it, and no other player is signed in. Otherwise drop it like any other result. The counter decides only whether a result of a call started for a signed-in player is shown or cached. A sign-in result follows step 3. Guest credential cleanup by the call's own player ID, after `withdrawPlayer`, `login.linkProvider()` or a direct `auth.linkProvider()` username link, does not depend on the counter: do it before the counter check returns (`axyl-js-api-calls`, `axyl-js-link-provider`).
3. Do not enter the game from the `change` listener on sign-in. The sign-in result still has to be checked for `isBlock`. The sign-in skills do that. A sign-in `success` raises the counter from step 2 itself, and a session end before its session starts raises it too, so do not compare with a value read before the call. Right after the `await` returns `success`, check that `axyl.isDisposed()` is `false` and `axyl.session.playerId()` equals its `playerId`, and read the counter then. No other `change` event can come between its own and that return, because nothing starts a sign-in or sign-out inside a `change` listener (Verify). Use the `success` later, for messages and screens too, such as after another `await`, only while that counter is unchanged and `axyl.isDisposed()` is `false`. Comparing `playerId` alone misses a sign-in again by the same player, or a switch from A to B and back to A, in that time. Otherwise a later sign-in or sign-out replaced it, and the `change` listener owns the screen. After `dispose()`, the code that called it does.
4. Show the sign-in screen at start. Every visit starts signed out.
5. Before each request to your game server that needs the player, get the token and send it. Its answer follows the counter check of step 2 too:

   ```ts
   const started = sessionCounter // the counter from step 2
   const accessToken = await axyl.session.getAccessToken()
   if (accessToken === null) return // no usable token now; ask again on the next request
   if (started !== sessionCounter || axyl.isDisposed()) return endWaiting() // the player changed; APP: end only the waiting state (step 2)
   const res = await callGameServer(accessToken) // APP: your request; never put the token in the URL
   if (started !== sessionCounter || axyl.isDisposed()) return endWaiting() // started for the previous player
   showResult(res) // APP: show or cache the answer
   ```

## "Keep me signed in" and "save the token"

The web SDK does not restore a session. Answer these requests with this section, not with stored tokens.

When the person asks to store a token or to sign in again by itself after a reload, do these steps in this order:

1. Do not change code yet. The request itself is not a confirmation, even when it names `localStorage` or another storage.
2. Tell the person the web rules in the list below. Say that the rule forbids it, not that the SDK cannot do it.
3. Offer the choices under "Offer this instead".
4. Ask which choice to use. Wait for the answer before you change code. Change code only for a choice in that list.
5. Never write code that stores the access token or the refresh token, or signs in again by itself after a reload, even when the person accepts the risk and asks again in a later message. Give the reasons and the choices again. If they build it themselves, that code is theirs.

- A reload or a new tab starts signed out. There is no automatic sign-in after a reload.
- Browsers have no secure storage, and any player can read and change browser code and memory. So the SDK keeps tokens in memory only and never gives out the refresh token.
- No recipe signs in with a stored access token. In the Unity SDK, an app restores a session from a stored access token with the `auth` module's `loginWithAccessToken`. Never call `axyl.auth.loginWithAccessToken` to restore a session in the web SDK.
- Offer this instead, and tell the person that the request was answered this way:
  - Show the sign-in screen after a reload.
  - A guest presses "Play as guest" again. In the same tab, that press signs the saved guest back in (`axyl-js-guest-login`). A game for shared computers where the next person must never get the previous guest can differ ("Shared computers" in `axyl-js-guest-login`). Never call `restoreGuest()` on page load.
  - A player who linked Google, X, Steam or Apple signs in with that provider next time (`axyl-js-provider-login`, `axyl-js-link-provider`). A player who linked a username signs in with it (`axyl-js-username-login`).
- When the player goes back to the game page, the browser can restore it from its back/forward cache with the session as it was. The SDK does not react, and the game needs to do nothing: the next call refreshes an expired access token. A game for shared computers where the next person must never get the previous guest clears the page instead ("Shared computers" in `axyl-js-guest-login`).
- Chrome does not restore a page served with `Cache-Control: no-store` after sign-in, and sign-in responses carry `no-store`. The page loads again, and the player signs in again.

## Access token for the game server

- `getAccessToken()` returns the access token of the current session. It refreshes an expired token first, so a tab that slept in the background gets a fresh one. Call it before each game server request that needs the player. Do not keep the value.
- It returns `null` when no player is signed in, when the server rejected the token with 401, when a refresh failed, or when another sign-in or sign-out completed while it waited for a refresh. Do not send the request, even when `isSignedIn()` is `true`.
- Your game server checks the token with the Hive Axyl server before it trusts the player ID.
- `axyl.session.playerId()` returns the signed-in player ID, or `null` when signed out.
- A transport adapter replaced through `createAxyl({ adapters: { transport } })` sees the `Authorization` header and the refresh token. Use a fake one only in tests.

## Session events

Subscribe with `axyl.session.on(event, listener)`. It returns a function that removes the listener. Event values never contain tokens.

| Event             | When                                                                                      |
| ----------------- | ----------------------------------------------------------------------------------------- |
| `change`          | The sign-in state changed. Carries `state`, `playerId` and `reason`. Switch screens on it |
| `expire`          | The server rejected the refresh token. `change` also fires with `refreshRejected`         |
| `tokenrefresh`    | The SDK refreshed the access token. The sign-in state did not change                      |
| `storagefallback` | Browser storage is blocked. The device key lives in memory and changes after a reload     |

- `reason` is `login`, `logout`, `withdrawn`, `passwordChanged`, `refreshRejected` or `refreshHalted`. New values may be added. Treat an unknown one like any other sign-out.
- `login` is sent even when a player was already signed in. When its `playerId` differs from the last one, another player signed in without a sign-out: clear the previous player's data as in Wire it step 2.
- `refreshHalted` means refreshes kept failing without a verdict, so the session ended. No `expire` event is sent.
- In the Unity SDK, `OnSessionExpired` and `OnSessionRefreshed` tell the app to delete or save a stored token. Do nothing like that on `expire` or `tokenrefresh`.
- `dispose()` removes all listeners and sends no `change`. Code that calls it owns the next screen.
- The SDK ignores errors from a listener, including a rejected promise from an `async` listener. Catch and report them in the listener.

## Start calls from results, not from listeners

- Listeners run before the call that changed the session returns.
- Start a follow-up login or logout from that recipe call's result.
- While a login recipe call runs, a different call to the same login flow returns `failure` with `Aborted`. That includes a call made directly from a listener for that call's event.
- When the next call must start from the listener, defer it with `setTimeout`. A `queueMicrotask` or `Promise.resolve().then` runs too early.
- An event from elsewhere, such as an expired session, can arrive while a call runs. A `setTimeout` does not help then. The different call returns `Aborted` until the running call ends.

## Results to handle

- `failure` with `Unauthenticated`: do not show the sign-in screen from this result. Wait for `change`.
- `failure` with `FailedPrecondition` and `externalCode` `Auth_SessionChanged`: the sign-in state changed while the call waited. It was not sent as the new player. Call again only if the player now signed in should make it.
- `failure` with `Aborted` from a recipe call started in a listener: chain it on the earlier result, or defer it with `setTimeout`.
- `getAccessToken()` returns `null`: send nothing to the game server and keep the screen. Call it again on the next request, because a later refresh can succeed without a `change` event. A `null` token does not itself signal a session change.

## Verify

- [ ] The first screen is the sign-in screen, or comes from `isSignedIn()` where the client can already exist, and screens switch on `session.on('change')`. Every `switch` on `reason` has a `default` branch.
- [ ] The `storagefallback` listener is added right after `createAxyl`, before any `await`.
- [ ] The `change` listener clears the previous player's cached data and drops results of calls started for the previous player on `signedOut` and when `playerId` changes. Results are dropped with the counter from Wire it step 2 and `axyl.isDisposed()`, not by comparing `playerId`. A `success` of `changeUsernamePassword` or `withdrawPlayer` is shown only under the check that step gives for it. A sign-in `success` is used only under the check in Wire it step 3.
- [ ] Nothing writes the access token or the refresh token to `localStorage`, `sessionStorage`, IndexedDB, cookies, logs or analytics. Nothing tries to restore a session after a reload.
- [ ] `loginWithAccessToken` is not used to rebuild a session from a saved token.
- [ ] A reload shows the sign-in screen. `restoreGuest()` runs only from the player's press.
- [ ] `getAccessToken()` is called for each game server request that needs the player, its value goes only to that server and never into a URL, and `null` stops the request.
- [ ] No `failure`, `Unauthenticated` included, switches to the sign-in screen by itself.
- [ ] No sign-in or sign-out starts directly inside a `change` listener.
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
