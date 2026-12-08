---
name: axyl-js-review
description: 'Reviews an existing Hive Axyl JS SDK integration in a web or HTML5 (H5) browser game against the integration checklist. Read-only, with pass or fail evidence per item. Use before a release or for code another agent wrote: token and guest credential storage, sign-in wiring, result handling and payments. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Review a Hive Axyl integration in a browser game

Checks a game's Hive Axyl code against the [review checklist](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#review-checklist) and reports every item.
It changes no code. Fixes go to the matching `axyl-js-*` skill.
The Installed SDK, Results and Session rules sections below are rules the code must follow. The Installed SDK section's sentence that sends a project without an integration to `axyl-js-setup` does not apply here: Prepare step 1 decides that case, and when it stops the review, it also decides what is reported.
A shared-computer game here means one where the next person must never get the previous guest ("Shared computers" in `axyl-js-guest-login`).

**Inputs:** the game repository, with its hosting and build configuration when they are in it.
**Output:** unless Prepare step 1 stopped the review, every checklist item in checklist order with pass, not used, fail or not verifiable and its evidence, then the skill for each fix.

## Prepare

1. Confirm that this is a JS SDK project: the package or its `<script>` bundle, and a `createAxyl` call. Without the package and the bundle, a project with `Packages/manifest.json` is a Unity project: say so with the searches that decided it, name the Unity skills, and stop. Any other project that neither lists the package nor loads its `<script>` bundle, or that has no `createAxyl` call, is not set up here: report only that, as one fail that names `axyl-js-setup` with the searches that decided it, such as the package found and no `createAxyl` call found. That fail is the whole report: skip the checklist, the other Report rules and the separate report of source review, type checks and a browser run, and stop. Otherwise read the version and the guides as the Installed SDK section says. A bundle URL without an exact version fails the loading item instead: the review goes on without those guides, and an item that depends on the exact version is not verifiable.
2. Read the whole [review checklist](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#review-checklist). Use it for the item names and their order. Where this skill gives a different pass or fail condition for an item, apply this skill: for example which payment results need an immediate `recoverPurchases()`, where a redirect button may appear (never inside an iframe, Apple only through the relay), a guest credential kept in page memory, a direct `axyl.auth.linkProvider()` call for `USERNAME`, and the `dispose()` exemptions. Also require the "not found yet" message with a "check again" button that `axyl-js-purchase` asks for after an `openPayment()` result of `notFound` or `payment_resource_not_found` without `purchase`. A `recoverPurchases()` that finds nothing shows nothing. Do not review from this skill's summary alone.
3. Find the SDK code: imports of `@com2usplatform/hiveaxyl`, uses of `HiveAxylSDK`, the `createAxyl` call, and the copied recipes with `createLogin` and `createPayment`.
4. Compare the copied `login.ts` and `payment.ts` with the [recipes](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/tree/v1.1.0/recipes). Report local changes to the call order.
5. Read and search only. Do not edit, format, install or commit. A type check that writes no files is allowed.

## Report

- One line per item: status, the item in a few words, and evidence as a path and line number with the line quoted.
- A pass needs evidence too: the line that does it right, or the search that found nothing wrong.
- Not verifiable: the source cannot show it, such as hosting headers, console settings, provider setup or game server code outside the repository. Say what a person must check.
- Items for a feature the game does not use pass as "not used", each with the search that found no use, such as no `payment()` registration or no `login.provider(` call. Page headers, hosting and console items stay not verifiable when they are absent from the repository, even for a feature the game does not use.
- A `dispose()` that runs only from the development server's reload hook needs no next screen of its own: the reload starts the page again. The same holds for a `dispose()` in a shared-computer game's "End session" handler that runs while the sign-in screen shows, whether the `change` listener showed that screen, the handler showed it, or it was already there when the player pressed the button, followed at once by a reload (`axyl-js-guest-login`).
- Report a version that differs from `sdk-version` once, before the items.
- End with the fail count per checklist section and the skill for each fix.
- Report source review, type checks and a browser run separately. Without a browser run, say so.

## Where to look

Search the game source, HTML files and configuration. Read each hit in context before you judge it.

**Package and loading**

- `package.json` and the lockfile: no other package with `hiveaxyl` in its name.
- `<script>` tags with `hiveaxyl-sdk.iife.js`: an exact version in the URL, the `/npm/` path, `integrity` and `crossorigin="anonymous"`. A range, `latest` or `/gh/` fails.
- Script order: the SDK and `createAxyl` come before ads, analytics and chat scripts.
- The client on a global: assignments to `window.` or `globalThis.` of the client, `axyl.session` or the login flow fail.
- The `createAxyl` result: a `kind === 'failure'` branch that stops the game.
- HTTPS for the game page, `connect-src`, `Cross-Origin-Opener-Policy` and `sandbox=` in hosting files or `<meta>` tags. Absent from the repository means not verifiable.
- Service worker registration: its `fetch` handler must leave the Hive Axyl hosts alone.
- `detectEnvironment()` and `inIframe`: inside an iframe, `WebAuthPopupBlocked` and a `user_canceled` sign-in result show the game's address, other codes keep their own message, and no redirect button is shown.

**Tokens and storage**

- Every write to `localStorage`, `sessionStorage`, `indexedDB` or `document.cookie`. It fails when a token from `getAccessToken()`, `axylReceipt` or `raw` reaches it, or when the guest credential (`guestToken`) reaches any store other than the guest holder's `sessionStorage` key. A credential kept in page memory only passes. In a shared-computer game, a guest credential written to any store fails ("Shared computers" in `axyl-js-guest-login`).
- The guest credential is removed after a start-over, and after a link `success` when it belongs to the returned `playerId` (for a direct username link, a `success` that passes the checks in `axyl-js-link-provider`, with `r.data.playerId`): look for the holder being cleared on those paths, such as `holder.current = null` or its `removeItem`, before any counter check returns. Recording the link waits for that check. Without linking, the link part is not used. Start-over is still checked where `axyl-js-guest-login` asks for it, and it clears the holder only as the player's choice. For a shared-computer game, also check "Shared computers" in `axyl-js-guest-login`. Report two more gaps separately, outside the checklist items: a `provider_already_connected` or `provider_type_already_exists` branch that keeps a credential matching the player ID read before the call (`axyl-js-link-provider`), and a `withdrawPlayer` `success` that keeps a credential matching the player ID read before that call (`axyl-js-api-calls`).
- `console.`, `logger` and error report calls: passing a whole result, `JSON.stringify` of a result, `raw` or a token fails. Allowed fields are in the Results section.
- `getAccessToken()` callers: the token goes only to the game's own server, never into a URL.
- A client secret, the Apple private key or the Steam Web API Key in the game code fails. Search for `clientSecret`, `client_secret` and `secret` in all game code, the copied recipes included. In the copied login recipe, the internal `secret` field of its running-call record holds a password, a grant key or a guest token for comparison. Skip only those unchanged lines, and check every other hit.
- Page start: a `restoreGuest(` call that does not come from the player's press, directly or through a helper, a session read back from storage, or `loginWithAccessToken` fails.

**Sign-in**

- A hand-written call order fails: `axyl.auth.createGuest`, `loginGuest`, `loginUsername`, `createUsername`, `loginCustomProvider`, `loginProvider`, `exchangeProviderToken`, `newPkce`, `openSignInPopup`, `axyl.auth.linkProvider`, `axyl.auth.linkCustomProvider`, `axyl.auth.logoutPlayer` or `axyl.token.issueToken` called outside the copied `login.ts`. The one exception the checklist allows is a redirect button outside iframes, for Google, X, Steam or Apple through the relay: `axyl.auth.startRedirectSignIn()`, with `axyl.auth.newPkce()` for Google and X. A redirect button for Apple JS fails. A username link is the other exception: no recipe links a username, so `axyl.auth.linkProvider()` with the literal `providerId` `'USERNAME'`, called from the player's own action, passes. Any other `providerId` in a direct `axyl.auth.linkProvider()` call still fails.
- A direct username link (`axyl-js-link-provider`): it fails when the password is hashed, stored or logged, when it is sent again without a new press, or when a branch for `username_already_exists`, `username_verify_failed`, `invalid_username_format` or `invalid_password_format` switches accounts or offers to. Its `success` is recorded only after `r.data.playerId` matches the ID read before the call, `r.data.providerId` is `'USERNAME'` and `r.data.providerUserId` is not empty. Comparing `r.data.providerUserId` with the typed username fails. After `Cancelled` or `DeadlineExceeded`, showing the username as linked or as not linked fails, and so does telling the player that another player uses the username when the same player sends the same username again and gets `username_already_exists`. Clearing the guest credential after any of the four refusals, a `success` that fails those checks, `Cancelled` or `DeadlineExceeded` fails. A form that adds a username to a signed-in player, such as a guest's "Keep this account", and calls `login.username()` instead of the link fails: it signs in to that username's account.
- `login.provider(`, `login.linkProvider(` and `openPayment(`: an `await` or `.then(` earlier in the same click handler fails, and so does a call from a timer, a promise callback, or a non-click event such as `load`, `message` or `visibilitychange`.
- `completeProviderRedirect()`: when sign-in can move the page (outside an iframe, when a provider other than Apple JS has `fallbackRedirectUri` or the game has a redirect button), it is called on page load before the router, other recipe calls and third-party scripts. When another recipe call can start before it returns, it is called again after `Aborted` at `validate` once the running call ends. A page that starts no other recipe call until it returns needs no retry. A `completeRedirectSignIn()` next to it fails.
- `isBlock`: read on each sign-in `success` before gameplay starts. A `guest()` that creates a new guest may skip it, because its `isBlock` is always `false`.
- A hash such as `crypto.subtle.digest` applied to a password before a recipe call, a direct username link or `changeUsernamePassword()` fails. So does storing or logging a password passed to them.
- `login.username()`: a wrapper that returns its own result without `isNewAccount`, or drops it so its caller cannot tell a sign-up from a sign-in, fails (`axyl-js-username-login`). Whether and how the game shows a new account, such as a notice, is not judged.
- A grant key kept in a variable or storage and passed to a second call fails.
- `provider_owned_by_other` and `provider_type_already_exists`: a branch that calls `unlinkProvider` or signs in again by itself fails.
- `session.on('change'` switches screens. The start state comes from `isSignedIn()`. Showing the sign-in screen right after `createAxyl`, as `initialization.ts` does, also passes, because no session exists yet. A branch that shows the sign-in screen on one `failure` or `Unauthenticated` fails. A shared-computer game that shows the sign-in screen itself on `pagehide`, when "End session" leaves no one signed in, or after the player confirmed leaving on `guest_signout_blocked` in "End session", passes (`axyl-js-guest-login`).
- After `login.logout()` returns while `axyl.session.isSignedIn()` is still true, code that clears the guest credential, calls `dispose()` or reloads fails. The one exception is the "End session" handler in a shared-computer game after the player confirmed leaving on `guest_signout_blocked` (`axyl-js-logout`, `axyl-js-guest-login`).
- The callback page is hosted on the game origin, such as `public/callback.html` with Vite, when a provider is offered.
- Apple through Apple JS: `preloadAppleJs(` when the sign-in screen opens, after `completeProviderRedirect()` on page load when the page calls it, and `https://appleid.cdn-apple.com` in `script-src` when the hosting files are in the repository.
- `http://` in the page URL, `redirectUri` or `fallbackRedirectUri` fails. A `localhost` page during development is the one exception.
- A build or version ID in the `redirectUri` or `fallbackRedirectUri` path fails.
- Console settings, the Apple Services ID, the Steam key and redirect URI registration are not verifiable from source.

**Results**

- `switch` on `kind`, `code`, `error.code`, `reason`, `step` or an enum without `default:` fails.
- `.message` compared, searched, matched or shown to the player fails.
- An `outcome`, `unknownOutcome` or `businessOutcome` code the game has no message for gets a general message and is logged by its code, with `step` for a recipe result. A branch that shows the general message without logging them fails.
- A query `failure` branch that clears the same player's list or shows it empty fails.
- Report separately, outside the checklist items: a `session.on('change'` listener that clears player data, such as mail, links or balances, only on `signedOut` and not when `playerId` changes, and a screen or a cache that takes the result of a call started before a later `change` event or `dispose()`, a sign-in again by the same player included, without the counter and `axyl.isDisposed()` check from step 2 of "Wire it" in `axyl-js-session`, or that compares only `playerId` instead. A sign-in `success` follows step 3 of that section instead. A call already sent can still return `success` after the change. Either one lets an earlier session's data reach the screen or a cache, even for the next player (`axyl-js-session`). Report too a `success` of `changeUsernamePassword` or `withdrawPlayer` that is shown without the check that step gives for it, and one that is always dropped because its own sign-out raised the counter. Do not report guest credential cleanup by the call's own player ID, after `withdrawPlayer`, `login.linkProvider()` or a direct `auth.linkProvider()` username link, that compares that player ID instead of the counter and runs before the counter check. Report one that a counter check skips.

**Payments**

- `createPayment(` without `recoverPurchases(` after each sign-in, right after a payment that returns `success` or `businessOutcome` with `purchase`, and on the next return after the listed results fails. The immediate and next-return calls run while the client is live and a player is signed in. A call after every payment result also passes, but the next-return calls are still required.
- Items granted in the page after an `openPayment()` result fail. Receipt checks belong on the game server, with the paying player's access token: look for `getAccessToken()` sent along with the purchase. On the screen, redrawing the balance from the game server passes. When the server returns a granted amount instead, adding it once per confirmed purchase, keyed by the purchase, also passes.
- After a sign-in change, the purchase is neither sent nor closed: look for a `session.on('change'` watch started before `openPayment(` and `recoverPurchases(` and checked, with `axyl.isDisposed()`, after `getAccessToken()`, right before the game server call, and before `closePurchase(`.
- Report separately, outside the checklist items: a purchase sent or closed when `getAccessToken()` returns `null`, or no `recoverPurchases()` on the player's next return after it (`axyl-js-purchase`).
- `recoverPurchases()` runs once more on the player's next return: look for `pageReturn` or `visibilitychange` armed after `notFound`, a `payment_resource_not_found` without `purchase`, a result with `purchase`, a `restore` failure or a `storePurchase` `Cancelled`.
- `closePurchase(` before the game server confirmed the grant fails.
- The two Release bullets in `axyl-js-purchase` that start "Keep the release build off the sandbox" and "Whether or not the release build registers `payment()`" are the sandbox rule: code or a policy in the repository that breaks either fails. With no breach found and the answer resting on a value or policy outside the repository, the item is not verifiable: name that value or policy. "Not used" never covers the policy bullet. Its fixes go to `axyl-js-purchase`.
- From `openPayment()`, `notFound` or `payment_resource_not_found` without `purchase` shown as an error fails, and a "not found yet" message needs a "check again" button. From `recoverPurchases()`, `payment_resource_not_found` shows nothing.

**Lifecycle**

- The development server's reload hook calls `dispose()` on the old client before it creates a new one.
- Code that calls `dispose()` sets the next screen itself. Two calls are exempt: one that runs only from the development server's reload hook, and a `dispose()` in a shared-computer game's "End session" handler that runs while the sign-in screen shows, whether the `change` listener showed that screen, the handler showed it, or it was already there when the player pressed the button, followed at once by a reload (`axyl-js-guest-login`).
- Timers and callbacks that can outlive the client check `axyl.isDisposed()`.

## Hand off fixes

- Package, loading, page headers and lifecycle: `axyl-js-setup`, except the sandbox host in a shipped policy: `axyl-js-purchase`.
- Tokens, reload, session events and the access token: `axyl-js-session`.
- Guest credential and grant keys for guests: `axyl-js-guest-login`.
- Hand-written sign-in: `axyl-js-guest-login`, `axyl-js-username-login`, `axyl-js-custom-login` or `axyl-js-provider-login`, by method.
- Iframe, redirect, callback page, Apple and Steam for sign-in: `axyl-js-provider-login`.
- Linking, including a direct username link: `axyl-js-link-provider`. Sign-out: `axyl-js-logout`.
- Payments, including a blocked payment window inside an iframe: `axyl-js-purchase`.
- Module calls, results, `signal` and `idempotencyKey`: `axyl-js-api-calls`. Result handling inside a sign-in, link, sign-out or payment flow goes to that flow's skill.

## Verify

- [ ] No file changed during the review.
- [ ] When Prepare step 1 stopped the review, the report is what that step says, and the items below do not apply.
- [ ] Every checklist item has a status. Each pass and fail has evidence with a path and line.
- [ ] Items the source cannot show are not verifiable, with what a person must check.
- [ ] Each fail names the skill for its fix.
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
