---
name: axyl-js-custom-login
description: 'Hive Axyl JS SDK custom sign-in for a web or HTML5 (H5) browser game: the game server authenticates the player and issues a one-time grant key for the login recipe. Use for signing in with your own account system or backend, such as a company account server that checks the ID and password and returns a grant key. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Custom sign-in in a browser game

Signs in a player that the game server has already authenticated.
The game server gets a one-time grant key, and the page passes it to `login.custom()`.
The Hive Axyl server creates the account the first time that player signs in.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared `login` from `createLogin` (`axyl-js-setup`) and a game server endpoint that authenticates the player and returns a grant key.
**App owns:** the player's sign-in with the game server, the request for the key, the button and its busy state, messages per code and the `isBlock` check.

## Wire it

Follow [`custom-login.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/custom-login.ts). Copy `signInWithCustom` into the game and give it a function that fetches the key.

1. Ask the game server for a fresh grant key on every sign-in. The server authenticates the player first.
2. When the server issues no key, for example because it rejected the player, show your own message. Do not call the SDK.

   ```ts
   let grantKey: string
   try {
     grantKey = await fetchGrantKey() // APP: your game server request
   } catch {
     return showError('grant_key_unavailable')
   }
   const r = await login.custom(grantKey)
   ```

3. On `success`, check `isBlock` before gameplay starts, after the sign-in result check in step 3 of "Wire it" in `axyl-js-session`. `enterGameUnlessBlocked` in [`initialization.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/initialization.ts) does that check.
4. On `businessOutcome`, show a message for its `code`. On `failure`, show a message for `error.code`.
5. When the player tries again, fetch a new key first. Give the `switch` a `default` branch.

## What the game server does

- It authenticates the player first.
- It gets the grant key with its server credentials. See [What your game server does](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#what-your-game-server-does).
- Server credentials stay on the game server. Never put them, or a client secret, in the game page.
- The game page never makes a key. It only passes the one the server returned.
- Report the server work and the console's custom sign-in settings as the developer's work when they are missing.

## Grant keys

- A grant key lasts 60 seconds and works once. Never store, log or reuse it.
- Pass it exactly as the game server got it.
- The recipe does not retry.
- Once the request was sent, the server may have used the key even if sign-in did not finish. `step` `sessionSetup` means it was used for sure. Never retry with the same key.
- Keep the button busy until the call returns, and do not fetch a second key while a call runs. A second press with the same key shares the running result. While another recipe call runs, `custom()` returns `failure` with `Aborted` at `step` `validate`.

## Results to handle

- `businessOutcome` with `invalid_grant_key`: the key expired, was used or is wrong. Show a message and let the player try again. That press gets a fresh key. Never call again by yourself.
- `businessOutcome` with `provider_not_supported`: the server does not support the provider the key was issued for.
- `businessOutcome` with `provider_config_not_found`: the console has no custom sign-in settings. Report it to the developer.
- `failure` with `InvalidArgument` and `step` `validate`: the key is blank. Nothing was sent.
- `failure` with `InvalidArgument` and `step` `customLogin`: the server refused the key's format. Pass it as the game server got it.
- `failure` with `Aborted` and `step` `sessionSetup`: the session changed while the tokens were issued. Let the player sign in again only while `axyl.session.isSignedIn()` and `axyl.isDisposed()` are both `false`. That press gets a fresh key. Otherwise another sign-in finished and the `change` listener owns the screen, or after `dispose()` the code that called it does.
- `failure` with `Cancelled`: the `signal` or `dispose()` stopped the call. The key may be used.
- Any other result: the key may be used. Get a fresh key before the player tries again.

## Verify

- [ ] Every `login.custom()` call gets a fresh key from the game server. No key is stored, logged or reused.
- [ ] A failed key request shows the game's own message and does not call the SDK.
- [ ] No server credential or client secret is anywhere in the game code.
- [ ] `isBlock` is checked on `success` before gameplay starts, after the check in step 3 of "Wire it" in `axyl-js-session`.
- [ ] Messages come from `code` or `error.code`, and the `switch` has a `default` branch.
- [ ] A reload shows the sign-in screen. Signing in again asks the game server for a new key.
- [ ] Source review, type checks and a browser run are reported separately. Game server and console work are reported as the developer's work.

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
