---
name: axyl-js-provider-login
description: 'Hive Axyl JS SDK sign-in with Google, X, Steam or Apple for a web or HTML5 (H5) browser game, using the login recipe. Use for social login or OAuth sign-in buttons, the popup and callback page, redirect sign-in, and sign-in popups that close or are blocked in in-app browsers or portal iframes. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Provider sign-in in a browser game

Wires "Sign in with Google, X, Steam or Apple" buttons to the login recipe.
The recipe opens the sign-in window, has the Hive Axyl server verify the provider account and signs the player in. A player without an account at this game gets a new one.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared `login` from `createLogin` (`axyl-js-setup`), each provider's own client ID (for Apple, the Services ID; Steam takes none), the callback page URL and the game page URL.
**App owns:** the provider buttons and their busy state, a Cancel button, messages per code, the `isBlock` check, the "open in your browser" message and the provider and console setup.

Read the reference of each provider the game offers. Always read Embedded pages:

| Provider                     | Read                                         | Covers                                                                     |
| ---------------------------- | -------------------------------------------- | -------------------------------------------------------------------------- |
| Google or X                  | [Google and X](references/google-x.md)       | OAuth client, the two redirect URIs (callback page and game page), scopes, stable URLs |
| Steam                        | [Steam](references/steam.md)                 | Publisher Web API Key, addresses that load without a redirect              |
| Apple                        | [Apple](references/apple.md)                 | Apple JS, `preloadAppleJs()`, Services ID, loopback limits, optional relay |
| In-app browser, iframe, COOP | [Embedded pages](references/embedded.md)     | `detectEnvironment()`, portals, cut window links, the redirect button      |

## Wire it

Follow [`provider-login.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/provider-login.ts). Copy its provider list and button into the game and fill in the `// APP:` marks.

1. Host the [callback page](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/tree/v1.1.0/callback) on the game origin (`axyl-js-setup`). Its URL is `redirectUri`. The game page URL is `fallbackRedirectUri`.
2. Describe each provider once as a `ProviderSignIn` object, as `providers()` in the example does. Pass the same object to `login.provider()` and `login.linkProvider()`.
3. When the game page loads, finish a sign-in that moved the page, then load third-party scripts:

   ```ts
   // On page load: once, after createLogin, before any other recipe call and before the router runs
   const back = await login.completeProviderRedirect() // null on a normal visit
   if (back !== null) handleSignIn(back)
   // APP: load ads, analytics and chat widgets only after this line

   googleButton.onclick = async () => {
     const cancel = new AbortController() // APP: the Cancel button calls cancel.abort()
     const r = await login.provider(google, { signal: cancel.signal }) // before any await
     handleSignIn(r)
   }
   ```

4. Call `login.provider()` in the click handler before any `await`. Browsers open a window only while they handle a click. Only synchronous checks may run before it: do not fetch config, wait for anything or show a dialog first.
5. Ignore a second click while a sign-in runs. A repeated call shares the first call's result and signal.
6. Pass `{ signal }` from an `AbortController` that your Cancel button aborts. A sign-in window has no time limit of its own.
7. When the sign-in screen opens, check `detectEnvironment()` ([Embedded pages](references/embedded.md)). If the game offers Apple through Apple JS, also call `preloadAppleJs()` ([Apple](references/apple.md)). Apple JS is a third-party script: on a page that calls `completeProviderRedirect()` on load, call `preloadAppleJs()` only after it returned.
8. On `success`, check `isBlock` before gameplay starts, after the sign-in result check in step 3 of "Wire it" in `axyl-js-session`. `provider` names the provider the player signed in with.

Do not write your own sign-in call order with `axyl.auth.openSignInPopup()`. The recipe holds it. The one exception is the redirect button in [Embedded pages](references/embedded.md).

## Finish a sign-in that moved the page

- Call `login.completeProviderRedirect()` whenever sign-in can move the page: with `fallbackRedirectUri` on a provider other than Apple JS, or with a redirect button.
- Call it once per page load, after you create the client and the login flow. Call it before any other recipe call on that page.
- Call it before your router changes the address. A router that rewrites `/play?code=...` first loses the sign-in, and the call returns `null`.
- Never also call `axyl.auth.completeRedirectSignIn()`. It removes the saved values, and the recipe then finds no sign-in to finish.
- Load third-party scripts only after it. Until then the address holds the sign-in answer.
- It removes `code`, `state`, `error` and the other callback parameters from the address. Do not use these query parameters for anything else on that page.
- A `failure` with `Aborted` and `step` `validate` means another recipe call was running. Call it again when that call ends. A page that starts no other recipe call until it returns, for example with its buttons busy, never gets this result and needs no retry.
- A return in another tab or browser ends as `FailedPrecondition` with `Auth_RedirectStateMissing`. Start the sign-in again.

## Callback page and settings

- Copy the callback page as it is. It posts the answer only to its own origin and closes itself.
- If you write your own callback page, never use `'*'` as the `postMessage` target. The URL holds the sign-in answer, and another site that opened the page would receive it.
- `redirectUri` and `fallbackRedirectUri` must be on the game page origin. For OAuth, `redirectUri` must not contain `#`.
- The `clientId` in a `ProviderSignIn` is the OAuth client ID from the provider. For Apple it is the Services ID. It is not the Hive Axyl client ID that `createAxyl` and `createLogin` take.
- Client secrets, the Apple private key and the Steam Publisher Web API Key (no IP limit) go only into the Hive Axyl console. The game never holds a client secret. See [Prepare the console](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#prepare-the-console).
- Only one sign-in window runs at a time. Only one recipe call runs at a time: a different call made meanwhile returns `Aborted`.
- To set a time limit, call `abort()` on the Cancel button's `AbortController` from `setTimeout`, and clear the timer when the call returns. The call takes one `signal`. A separate `AbortSignal.timeout(ms)` passed instead leaves the Cancel button unable to stop the wait. The copied login recipe's `signal` comment still suggests `AbortSignal.timeout(ms)` and names only Safari before 16: follow this bullet instead.

## Results to handle

- `success`: after the check in step 3 of "Wire it" in `axyl-js-session`, check `isBlock`, then enter the game.
- `redirecting`: the popup could not open, so the page is moving to the provider. Do nothing more on this page. Keep the sign-in screen usable: the page can stay after a "Stay" answer to `beforeunload`, or come back with Back.
- `businessOutcome` with `user_canceled`: the player closed the window or declined. Show no error. Right after the window opened, it can also mean the link to the window was cut: outside an iframe, offer a redirect sign-in as another button for Google, X, Steam, or Apple through the relay ([Embedded pages](references/embedded.md)). Apple JS has no redirect button. Inside a portal iframe, a `sandbox` without `allow-same-origin` also ends this way, so show the game's address and suggest opening it outside the portal.
- Inside a portal iframe, the "open the game outside the portal" message, with the game's address, is for `user_canceled` and `WebAuthPopupBlocked` only. Every other code keeps its own message.
- `businessOutcome` with `provider_config_not_found` or `provider_client_info_not_exists`: the console has no settings for this provider. Report it as setup work.
- `failure` with `Unavailable` and `WebAuthPopupBlocked`: the window could not open and the page did not move. Ask the player to allow popups or to open a regular browser. Inside an iframe, show the game's address and suggest opening it outside the portal ([Embedded pages](references/embedded.md)).
- `failure` with `Unavailable` and no `externalCode`: the browser did not let the window or the page move to the provider. Offer a retry.
- `failure` with `InvalidArgument`: a setting is wrong. Fix the provider object or `createLogin` options.
- `failure` with `FailedPrecondition` and `Auth_RedirectStateMissing` from `provider()`: the popup was blocked, and the page could not move because `sessionStorage` is blocked. Ask the player to allow popups or to use a regular browser.
- `failure` with `FailedPrecondition` and no `externalCode`: another sign-in window is still open. Wait for it to end.
- `failure` with `Unknown`: the provider returned an error. `error.externalCode` holds the provider's own code. Map codes you do not know to a general message.
- `failure` with `Aborted` and `step` `sessionSetup`, from `provider()` or `completeProviderRedirect()`: the session changed while the tokens were issued. Offer the sign-in again only while `axyl.session.isSignedIn()` and `axyl.isDisposed()` are both `false`. Otherwise another sign-in finished and the `change` listener owns the screen, or after `dispose()` the code that called it does.
- `failure` with `Cancelled`: your `signal` or `dispose()` stopped the call.
- Apple JS adds its own `externalCode` values. See [Apple](references/apple.md).

## Verify

- [ ] Sign-in uses the copied login recipe. The only direct SDK sign-in calls are in a redirect button: `axyl.auth.startRedirectSignIn()`, with `axyl.auth.newPkce()` for Google and X.
- [ ] Where popup sign-in is offered, `login.provider()` runs in the click handler before any `await`. A cross-origin-isolated page outside an iframe offers only the redirect button, for Google, X, Steam or Apple through the relay.
- [ ] `login.completeProviderRedirect()` runs once on page load whenever sign-in can move the page, before any other recipe call and before the router. When another recipe call can start before it returns, it runs again after `Aborted` with `step` `validate`.
- [ ] Each `login.provider()` call passes `{ signal }` from an `AbortController` that its Cancel button aborts. A time limit aborts that same controller from `setTimeout`, and the timer is cleared when the call returns.
- [ ] Nothing calls `axyl.auth.completeRedirectSignIn()` next to the recipe.
- [ ] On a page that calls `completeProviderRedirect()` on load, third-party scripts, Apple JS included, load only after it returned.
- [ ] The callback page is hosted on the game origin. Its `postMessage` never uses `'*'`.
- [ ] Each `clientId` comes from the provider (Apple: the Services ID; Steam has none). No client secret or Web API Key is in the game source.
- [ ] `user_canceled` shows no error. `WebAuthPopupBlocked` shows a message, not a silent failure. Inside an iframe, both show the game's address, for `user_canceled` as a hint.
- [ ] `isBlock` is checked before gameplay starts, after the check in step 3 of "Wire it" in `axyl-js-session`, on both popup and redirect returns.
- [ ] Each offered provider passes its reference's checks.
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
