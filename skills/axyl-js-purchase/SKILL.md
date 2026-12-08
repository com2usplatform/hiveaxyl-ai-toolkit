---
name: axyl-js-purchase
description: 'Hive Axyl JS SDK PG purchases for a web or HTML5 (H5) browser game, using the payment recipe: shop screen, payment window, game-server receipt verification, grant, close and recovery. Use for in-app purchases, a buy button or checkout, selling items such as gem packs, or a player who paid but got no items after closing the payment tab. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# PG purchases in a browser game

Wires the payment recipe into the shop: the buy button, the recovery of paid purchases and the hand-off to the game server.
A new purchase and its recovery are one flow. Never ship `openPayment()` without `recoverPurchases()`: a payment can finish after its window closed, and only recovery finds it.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared client (`axyl-js-setup`), a signed-in player (one of the sign-in skills), the player's `country`, `language` and `currency` (ask the developer when the request does not give them; never hard-code a guess), and a game server that can verify a receipt and grant items.
**App owns:** the shop screen, the call to the game server, messages per code, the "check again" button, the sign-in watch and the grant ledger on the game server.

Read [Results](references/results.md) before you write the buy handler. Read the others when the task needs them:

| Goal                                                                                     | Read                                     |
| ---------------------------------------------------------------------------------------- | ---------------------------------------- |
| Handle each `openPayment()`, `recoverPurchases()` or `closePurchase()` result and `step` | [Results](references/results.md)         |
| What the game server does with a purchase, and `accountUuid`                             | [Game server](references/game-server.md) |

## Wire it

Follow [`purchase.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/purchase.ts). Copy [`payment.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipes/payment.ts) into the game, then copy `createShop` and fill in the `// APP:` marks. Its grant function needs the token checks of step 4 and "When the sign-in state changes" added. Its `handle()` and `recover()` show messages without the watch: show them only while the watch reports no change, as that section says. Its `loadProducts()` needs the counter check that section gives for the product list. Its `Auth_SessionChanged` branch calls `recover()` for whoever is signed in: read `axyl.session.playerId()` right before `openPayment()`, and in that branch call `recover()` only when that player is signed in. Also arm the next-return lookup whenever a `null` token leaves a purchase open, during `recoverPurchases()` too. The [payment recipe guide](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipes/README.md#payment-recipe) explains each result.

1. Register `payment()` next to `auth` and `token`. Use `payment({ sandbox: true })` only in builds made for testing, such as the dev server and QA or staging builds, so a release build never registers it. Select it with a test-only flag the game controls: a build-time flag in a game with a build tool, or, in a game that loads the `<script>` bundle without one, a setting that only the test pages define. With Vite, `import.meta.env.DEV` is `false` in a `vite build` with the default settings, so with those settings a deployed test build needs its own flag, such as `VITE_AXYL_SANDBOX=true` in `.env.development` and `.env.staging` with `vite build --mode staging`: `import.meta.env.VITE_AXYL_SANDBOX === 'true' ? payment({ sandbox: true }) : payment()`. A `baseUrl` that points to the sandbox host goes behind the same flag. Create one flow with `createPayment(axyl)` and share it.
2. Load the products with `listProducts()`. Take the `price` and `currency` of a purchase from this list. The game server checks them again.
3. Call `openPayment()` in the buy button's click handler before any `await`. Only synchronous checks may run before it. Build the optional `accountUuid` and load products after sign-in, not in the click handler. Any `await` first lets the browser block the window.

   ```ts
   buyButton.onclick = async () => {
     const watch = watchSignIn() // APP: the watch from "When the sign-in state changes", started without an await
     const r = await shop.openPayment(order) // before any await
     await handle(r, watch) // APP: branch on r.kind as "Results to handle" says
   }
   ```

4. Send the `purchase` of a `success` and each purchase from `recoverPurchases()` to the game server, together with `await axyl.session.getAccessToken()`. The server verifies `axylReceipt` and grants the items once per transaction. When the token is `null`, send and close nothing, leave the purchase open and keep the screen. A later refresh can succeed without a `change` event (`axyl-js-session`). Call `recoverPurchases()` once more when the player next returns to the game. That call, the "check again" button or the next sign-in of that player returns it.
5. Call `closePurchase()` only after the game server confirmed the grant. Pass `{ receipt }` when the server returned a closing receipt.
6. Call `recoverPurchases()` after every sign-in, after a payment that returns `success` or `businessOutcome` with `purchase` and from the "check again" button. The results listed in "When to call `recoverPurchases()`" also get one more call on the player's next return. Calling it after every payment result is also correct, and the next-return calls still run. Hand each returned purchase to steps 4 and 5, one at a time.
7. After the results listed in "When to call `recoverPurchases()`", call `recoverPurchases()` once more when the player next returns to the game. The payment recipe exports `pageReturn(check)`, which reports that return.
8. Suggest linking a sign-in provider, or a username and password, before a guest pays (`axyl-js-link-provider`). A game without provider or username sign-in tells guests instead that closing the tab, or in a page-memory game a reload, loses what they bought (`axyl-js-guest-login`). A guest who loses the guest credential, for example by closing the tab, cannot find that purchase again with `recoverPurchases()`. If the request needs recovery after the tab is closed for good, tell the developer a guest-only game cannot do it and propose provider or username sign-in, or linking.

## Results to handle

The main `openPayment()` results. [Results](references/results.md) has every result, `step` and the `closePurchase()` table.

- `success`: send `purchase` to the game server as step 4 says, and close it only after a confirmed grant. Then call `recoverPurchases()` while the client is live and a player is signed in, even if the purchase stayed open.
- `notFound`, or `businessOutcome` with `payment_resource_not_found` and no `purchase`: show "not found yet" with a "check again" button. Not an error.
- `businessOutcome` with `purchase`: show a message for its `code`, then call `recoverPurchases()`.
- `failure` with `purchase`: show a message for its `error.code`. Leave the purchase open: the next return, sign-in or "check again" finds it.
- `failure` with `FailedPrecondition` and `Auth_SessionChanged`: send and close nothing. Call `recoverPurchases()` once the player who paid is signed in, and offer a new payment only after that lookup ends as "When the sign-in state changes" says.
- `failure` with `Cancelled`: your `signal` or `dispose()` ended the call. At the `storePurchase` step the window can stay open, so look again on the next return.

## A closed window is not a payment result

- The SDK never confirms a payment. No result of `openPayment()` means "paid" or "not paid". Never grant items on the client.
- A closed window says nothing about the payment. `openPayment()` asks the server for open purchases after the window closes, and each time the game page becomes visible again while the window is open.
- `notFound` does not mean the player cancelled. A cut link to the window also looks closed, and the payment may still be in progress. Show it as "not found yet" with a "check again" button, never as an error.
- When `openPayment()` returns without `purchase`, keep the buy button usable. This includes `notFound`, `payment_resource_not_found` without `purchase` and a `failure` without `purchase`. Keep the "not found yet" message, the "check again" button and any next-return lookup independent of the buy button. Only `Auth_SessionChanged` requires a recovery lookup before offering a new payment (see [Results](references/results.md)).
- `purchase` can be an earlier open purchase of the same product, not the one paid in this window. A result also does not say whether the window is still open.
- Payments have no page-moving fallback. When the browser blocks the window (`WebAuthPopupBlocked`), ask the player to press the button again or to allow popups. Inside a portal iframe (`detectEnvironment().inIframe`), ask the player to open the game outside the portal and show the game's address. Warn an unlinked guest first that the game outside the portal starts a new guest. Other codes keep their own message.
- In Chromium and WebKit browsers, such as Chrome and Safari, only the player can close a window that shows the payment page. A `signal` or `dispose()` ends the call as `Cancelled` and leaves that window open. Tell the player they can still pay there and that pressing buy again can open a second payment window.
- A page with `Cross-Origin-Opener-Policy: same-origin` cuts the link to the payment window. It then looks closed at once. Check payments with `recoverPurchases()` there. See [When the link to the window is cut](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#when-the-link-to-the-window-is-cut).

## Grant once, then close

- The game server verifies `axylReceipt` with the access token of the player who paid, not with server credentials. It grants once per transaction. [Game server](references/game-server.md) lists its duties.
- Treat a `purchase` as a claim to check, not as proof of payment. Never log `axylReceipt`.
- Close only on a confirmed grant. An error body or a missing answer from the game server leaves the purchase open. An open purchase keeps coming back from `recoverPurchases()`.
- If `closePurchase()` fails, leave the purchase open and do not grant again. Do not save the purchase for a retry: `recoverPurchases()` returns it again.
- Two recoveries can overlap, for example after sign-in and from the button. The game server's once-per-transaction rule keeps an overlap from granting twice. The same purchase can come back after a failed close or an overlap, so count each purchase once. When the game server returns a balance, show that balance. When it returns the granted amount and the screen adds it, add it only the first time that purchase is confirmed, keyed by the purchase, not by the amount. Two different purchases each count.

## When to call `recoverPurchases()`

Always:

- After every sign-in. With nothing open, the answer is `businessOutcome` with `payment_resource_not_found`, or `success` with an empty `purchases` list. Show nothing.
- After a payment that returns `success` or `businessOutcome` with `purchase`, while the client is live and a player is signed in, and from the "check again" button.

Once more, when the player next returns to the game, after these `openPayment()` results:

- Any result that carries `purchase`, including `businessOutcome` and `failure`.
- `notFound`, and `businessOutcome` with `payment_resource_not_found` and no `purchase`.
- A `failure` at the `restore` step.
- A `Cancelled` at the `storePurchase` step.

Also once more on the next return after any purchase, from `openPayment()` or `recoverPurchases()`, that stayed open because the access token was `null` (step 4).

The window can look closed while the player is still paying in it. Run the lookup only while the client is not disposed and the player is signed in. Let a lookup on return wait while a payment runs, as the usage example's `onNextReturn` does.

## When the sign-in state changes

- A payment belongs to the player signed in when `openPayment()` starts. A purchase from `recoverPurchases()` belongs to the player signed in when it was called.
- If the sign-in state changed since that call, do not send the purchase to the game server and do not close it. Leave it open. Its player's next `recoverPurchases()` returns it.
- Any `change` event counts: a sign-in, even by the same player, a sign-out or the end of the session. Comparing `session.playerId()` alone misses a new sign-in by the same player. `dispose()` sends no `change` event, so check `axyl.isDisposed()` too.
- Start the watch before `openPayment()` without an `await`, and before `recoverPurchases()`. Check it after `getAccessToken()` returned, right before the game server call, and again before `closePurchase()`. The usage example's `watchSignIn()` gives the watch. Its example checks it before and after the game server call, so add the check after the token.
- The screen follows the same watch, as step 2 of "Wire it" in `axyl-js-session` says. Show a payment or recovery result, its message, its buttons or a balance from the game server only while the watch started for that call reports no change. When it reports a change, end only the waiting state of that call, such as a spinner. After `Auth_SessionChanged`, a new payment for the player who paid still waits as the last bullet says. The product list has no watch: show and cache it only after the counter check in step 2 of "Wire it" in `axyl-js-session`, as for any call in `axyl-js-api-calls`. The recovery after `Auth_SessionChanged` is not a display: it still runs as a new call with its own watch, as the next bullet says.
- `Auth_SessionChanged` from `openPayment()`: call `recoverPurchases()` once the player who paid is signed in. Offer a new payment once that lookup returns `payment_resource_not_found`, or `success` and each purchase it returned was closed after its grant (step 5). Otherwise keep the "check again" button, which looks again for that player. The player may already have paid in the old window. From `recoverPurchases()`: call it again for the player now signed in.

## Release

- Keep the release build off the sandbox. Put any `sandbox` option, `sandbox: false` included, and any `baseUrl` that points to the sandbox host in the source only behind the test-only flag of step 1. The `payment()` that the release build registers, if any, has neither. Judge it by what the release build gets from the repository: the source and the release configuration, such as `.env` and `.env.production`. A value outside the repository is named and left to the developer.
- Whether or not the release build registers `payment()`, do not write the host `sandbox-commerce-api.hiveaxyl.com` into any Content Security Policy it ships, so the test host does not ship with it. A policy outside the repository is named and left to the developer.
- A test build that uses the sandbox, through `sandbox: true` or a `baseUrl` that points to the sandbox host, adds that host where `axyl-js-setup` adds the Hive Axyl hosts. Keep it out of the release build, such as with separate hosting headers per environment or a `<meta>` tag written per build mode. Check it in a browser run of the test build, or leave that check to the developer: the sandbox payment page opens and the console shows no Content Security Policy blocking a request to that host.
- Never pass `baseUrl` together with `sandbox`, even `sandbox: false`. `payment()` throws `AxylUsageError`.
- Register the PG products on the same App ID that the game passes to `createAxyl`. Report this as the developer's console work.

## Verify

- [ ] `openPayment()` runs in the buy button's click handler before any `await`.
- [ ] `recoverPurchases()` runs after every sign-in, right after a payment that returns `success` or `businessOutcome` with `purchase` while the client is live and a player is signed in, and from a "check again" button. Extra immediate calls are allowed.
- [ ] After an `openPayment()` result that carries `purchase`, `notFound`, a `payment_resource_not_found` without `purchase`, a `failure` at `restore` and a `Cancelled` at `storePurchase`, `recoverPurchases()` runs once more on the player's next return, while the client is live and a player is signed in.
- [ ] No code grants items on the client. A purchase that is sent goes to the game server with the paying player's access token.
- [ ] `closePurchase()` runs only after the game server confirmed the grant, with its closing receipt when it returned one.
- [ ] The screen counts each confirmed purchase once: it shows the server's balance, or adds a granted amount once per purchase.
- [ ] Payment and recovery results, their messages and buttons, and balances reach the screen only while the watch for that call reports no change. The product list reaches the screen or cache only after the counter check from step 2 of "Wire it" in `axyl-js-session`.
- [ ] After a sign-in change since `openPayment()` or `recoverPurchases()`, or when `getAccessToken()` returns `null`, the purchase is neither sent nor closed. After a `null` token leaves a purchase from `openPayment()` or `recoverPurchases()` open, `recoverPurchases()` runs once more on the player's next return.
- [ ] After `openPayment()` returns `notFound` or a `payment_resource_not_found` without `purchase`, the game shows "not found yet" with a "check again" button, not an error.
- [ ] A result without `purchase` does not disable the buy button. Only `Auth_SessionChanged` waits for a lookup before a new payment, and a new payment is offered again once that lookup ends as "When the sign-in state changes" says.
- [ ] No whole result or `purchase` is logged, and `axylReceipt` is never logged. Logs hold only `kind`, `step`, codes and the trace ID.
- [ ] Any `sandbox` option, `sandbox: false` included, and any sandbox `baseUrl` appear in the source only behind the test-only flag of step 1, and the `payment()` that the release build registers, if any, has neither, judged from the source and the release configuration. A value outside the repository is named and left to the developer.
- [ ] Whether or not the release build registers `payment()`, no Content Security Policy it ships has the host `sandbox-commerce-api.hiveaxyl.com` written in it. A policy outside the repository is named and left to the developer.
- [ ] When a test build uses the sandbox, through `sandbox: true` or a `baseUrl` that points to the sandbox host, a browser run of it opens the sandbox payment page, and the console shows no Content Security Policy blocking a request to that host. Without a browser run, or when the page does not open for another reason, report this as not verified with the reason and leave that check to the developer.
- [ ] Guest players are offered account linking before they pay. A game without provider or username sign-in tells them instead that closing the tab, or in a page-memory game a reload, loses what they bought.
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
