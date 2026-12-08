---
name: axyl-js-logout
description: 'Hive Axyl JS SDK sign-out for a web or HTML5 (H5) browser game, using the login recipe. Use for a logout or log out button, switching accounts, reading `sessionCleared`, switching screens after sign-out, and sign-out refusals or failures. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Sign out in a browser game

Wires a sign-out button to the login recipe.
The `change` listener shows the sign-in screen. The button only decides whether to show an error.
The Installed SDK, Results and Session rules sections below apply to every step.
A shared-computer game in this skill means one where the next person must never get the previous guest ("Shared computers" in `axyl-js-guest-login`).

**Inputs:** the client and the shared `login` from `axyl-js-setup`, with the `change` listener from `axyl-js-session`.
**App owns:** the button and its busy state, the error message while the player is still signed in, and the link offer for guests.

## Wire it

Follow [`logout.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/logout.ts). Copy `signOut` into the game and fill in the `// APP:` marks. Check `axyl.session.isSignedIn()` in its `businessOutcome` branch as step 4 says. If the button passes its own `signal`, split the example's `Cancelled` branch as step 5 says. The example reads no counter: add the counter of steps 1 and 3.

1. The button reads the counter from step 2 of "Wire it" in `axyl-js-session`, then calls `login.logout()`.
2. When `sessionCleared` is true, stop. The `change` event fired before the call returned, and its listener already showed the sign-in screen. Show no error, even when `kind` is `failure`. This early return is for the sign-out button only. In a shared-computer game, the "End session" handler does not return here: it finishes as "Shared computers" in `axyl-js-guest-login` says.

   ```ts
   const r = await login.logout()
   if (r.sessionCleared) return // the `change` listener has shown the sign-in screen
   ```

3. Otherwise branch on `kind`. On `success`, do nothing: the session had already changed or ended. In steps 4 to 7, "still signed in" also needs that counter unchanged and `axyl.isDisposed()` `false`: a second login flow or a direct `auth` sign-in can finish during the call.
4. On `businessOutcome`, the refusal leaves the session as it is. Show a message for its `code` while `axyl.session.isSignedIn()` is still true.
5. On `failure` with `Cancelled`, branch by what cancelled it:
   - After `dispose()`, show nothing. The code that called it owns the next screen.
   - After your own `signal`, the call clears nothing on this page, although the server may already have signed the player out. If `axyl.session.isSignedIn()` is still true, tell the player the sign-out did not finish and offer it again.
6. On any other `failure`, show an error only while `axyl.session.isSignedIn()` is still true.
7. Give the `switch` a `default` branch that shows an error only while the player is still signed in.

## Decide by `sessionCleared`, not by `kind`

- `sessionCleared` says whether this call signed the player out on this page.
- A failed request other than `Cancelled`, such as a network error or a 5xx, still clears the session that started it. The player asked to sign out, and an unanswered request does not take that back. A session that changed while the request ran stays, as after a `success`.
- A `success` does not clear a session that changed while the request ran, for example because another sign-in finished first.
- `sessionCleared` does not say whether a session exists now. The session can also end for another reason during the call. Read `axyl.session.isSignedIn()` for the current state.
- `dispose()` clears the session whether or not a logout is running. `sessionCleared` is then false, and no `change` event fires.
- `dispose()` sends no sign-out request, so the server does not end that session. For an "End session" button in a shared-computer game, follow "Shared computers" in `axyl-js-guest-login`.

## Calls in flight

- Repeated calls send one request. A second `logout()` while one runs shares its result.
- While another recipe call runs, such as a login or a link, `logout()` returns `failure` with `Aborted`. Nothing was sent, so the session stays.
- Start a sign-out from a player action or from a recipe call's result. Do not call it directly inside a `change` listener (`axyl-js-session`).
- When `isBlock` is true, keep gameplay blocked. Call `logout()` only if the game also wants to end the session. A guest-only account gets `guest_signout_blocked` and stays signed in, so keep gameplay blocked. If the session ends some other way, the `change` listener shows the sign-in screen.

## Guests and signing out

- Signing out ends the session only. Keep any guest credential the game holds. It belongs to the guest account, not to the session that ended. The exception is a shared-computer game, which also drops it in the cases "Shared computers" in `axyl-js-guest-login` lists: "End session" that leaves no one signed in or that the player confirms on `guest_signout_blocked`, "End session" pressed on the sign-in screen, and a `signedOut` `change`. A failed sign-in alone does not drop it (`axyl-js-guest-login`). A sign-out result that leaves the player signed in, such as `Aborted` or a `guest_signout_blocked` the player has not confirmed, keeps it too.
- If the player linked another sign-in method to that guest, the credential no longer works. Restoring it returns `invalid_guest_token`. Offer the linked sign-in method, and starting over as the player's own choice (`axyl-js-guest-login`).
- `guest_signout_blocked` means a guest-only account cannot sign out. When the game has provider or username sign-in, suggest linking an account first, because signing out would lose this guest (`axyl-js-link-provider`).
- In a shared-computer game, follow "Shared computers" in `axyl-js-guest-login`.

## Results to handle

- `businessOutcome` with `guest_signout_blocked`: the session stays. Offer account linking when the game has provider or username sign-in.
- Any other `businessOutcome`: the server refused, and the session stays. Show a message for its `code` while `axyl.session.isSignedIn()` is still true.
- `failure` with `FailedPrecondition` and `step` `validate`: no player is signed in. Nothing was sent.
- `failure` with `FailedPrecondition` and `externalCode` `Auth_SessionChanged`: the sign-in state changed during the call, and this call did not clear it.
- `failure` with `Aborted`: another recipe call is running. Offer a retry after it ends.
- `failure` with `Cancelled`: the `signal` or `dispose()` stopped the call.
- Any other `failure`, such as a network error or a 5xx: the session is usually cleared anyway. It stays when it changed during the call, or when the recipe turned a thrown error into `Internal`. A server 500 also ends as `Internal` and does clear it. `sessionCleared` tells which.

## Verify

- [ ] The sign-out button calls `login.logout()` from the copied recipe. In a shared-computer game, "End session" does too while the player is signed in. On the sign-in screen it shows when "Shared computers" in `axyl-js-guest-login` says, and there it clears the holder, calls `dispose()` and reloads instead.
- [ ] Nothing decides "signed out" from `kind`. The sign-in screen comes from the `change` listener. A shared-computer game also shows it itself on `pagehide`, when "End session" leaves no one signed in, and after a confirmed "End session" on `guest_signout_blocked` (`axyl-js-guest-login`).
- [ ] No error shows when `sessionCleared` is true. Other errors show only while `isSignedIn()` is true and the counter read before the call is unchanged.
- [ ] `guest_signout_blocked` leaves the session in place and offers account linking when the game has provider or username sign-in. Gameplay stays blocked for a restricted account (`isBlock`). On "End session" in a shared-computer game, it warns again, offers linking when the game has provider or username sign-in, and tears down only if the player confirms leaving (`axyl-js-guest-login`).
- [ ] Signing out does not remove the guest credential. A shared-computer game also removes it in the cases "Shared computers" in `axyl-js-guest-login` lists, and does not drop it for a failed sign-in by itself or after a sign-out result that leaves the player signed in, such as `Aborted` or a `guest_signout_blocked` the player has not confirmed.
- [ ] Code that calls `dispose()` shows the next screen itself. Two calls are exempt: one that runs only from the development server's reload hook, and a `dispose()` in a shared-computer game's "End session" handler that runs while the sign-in screen shows, whether the `change` listener showed that screen, the handler showed it, or it was already there when the player pressed the button, followed at once by a reload (`axyl-js-guest-login`).
- [ ] Every `switch` on `kind` has a `default` branch.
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
