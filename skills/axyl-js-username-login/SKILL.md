---
name: axyl-js-username-login
description: 'Hive Axyl JS SDK username and password sign-in for a web or HTML5 (H5) browser game, using the login recipe. Use for a login form that also signs up new accounts, `isNewAccount`, password handling at sign-in (changing a password: `axyl-js-api-calls`) and grant keys for sign-up. Adding a username and password to a player who is already signed in, such as a guest, is a link (`axyl-js-link-provider`). Not for a game account server that checks the password itself (`axyl-js-custom-login`). Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Username sign-in in a browser game

Wires a username and password form to the login recipe.
One `login.username()` call signs in, and creates the account when the username has none.
To add a username and password to a player who is already signed in, such as a guest who wants to keep progress, do not call `login.username()`: it signs in as that username's account. Link it instead, as "Link a username" in `axyl-js-link-provider` describes.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared `login` from `createLogin` (`axyl-js-setup`), the form values, and a way to get a grant key from the game server if it can issue one.
**App owns:** the form and its busy state, how it uses `isNewAccount`, messages per code and the `isBlock` check.

## Wire it

Follow [`username-login.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/username-login.ts). Copy `signInWithUsername` into the game and fill in the `// APP:` marks.

1. Check the input first, before you fetch a grant key or call `login.username()`. Add this check to the copied `signInWithUsername`. The recipe also ends an empty username or password as `failure` with `InvalidArgument` at `step` `validate`, and sends nothing.
2. When the game server can issue grant keys, get a fresh one before each call and pass it as `grantKey`:

   ```ts
   const r = await login.username(username, password, grantKey === undefined ? {} : { grantKey })
   ```

3. On `success`, after the sign-in result check in step 3 of "Wire it" in `axyl-js-session`, expose whether this attempt created a new account in the result passed to the caller: a function that wraps `login.username()` and returns its own result returns `isNewAccount` with it. The game decides how to use it, such as showing a notice as the example does. Then check `isBlock` before gameplay starts. `enterGameUnlessBlocked` in [`initialization.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/initialization.ts) does that check.
4. On `businessOutcome`, show a message for its `code`.
5. On `failure`, ask the player to fill in an empty field for `InvalidArgument` at `validate`. Otherwise offer a retry.
6. Give the `switch` a `default` branch that offers a retry.

## Sign-in that also signs up

- The recipe signs in first. When the server answers `username_verify_failed`, it tries to create the account.
- The sign-in gives that answer both for an unknown username and for a wrong password. Only the sign-up can tell them apart.
- If the sign-up answers `username_already_exists`, the password was wrong. The recipe returns the sign-in result, `username_verify_failed`.
- A mistyped username also creates a new account. When the game tells the player about a new account, ask a player who expected an existing account to check the username. Your game can ask the player to confirm before it continues.
- A new account has `isBlock` `false`.

## Passwords

- Pass the password exactly as the player typed it. The SDK sends its SHA-256 hash.
- Never hash it in the game. Hashing it twice makes every sign-in fail.
- Never store or log the password.
- Changing the password is a module call (`axyl-js-api-calls`). Its success ends the session that started the call, and `change` fires with `passwordChanged` when that session is still current. A sign-in that finished while it ran stays.

## Grant keys

- A grant key comes from the game server. It lasts 60 seconds and works once. Never store, log or reuse it.
- The recipe sends it only with the sign-up request. Pass one on every call anyway, so sign-up keeps working if the console starts to require keys.
- Pass it exactly as the game server got it. A key in the wrong format ends as `failure` with `InvalidArgument` (`externalCode` `invalid_parameter`).
- Never reuse a key, whatever `step` or code came back. After `signUp`, `sessionSetup` or `username_verify_failed`, the server may already have used it. The player's next try gets a fresh key.

## Repeated presses

- A repeated call with the same input shares the running result. It sends nothing new.
- While another recipe call runs, such as a login or a link, `username()` returns `failure` with `Aborted` at `step` `validate`. Nothing was sent. Keep the button busy, and ignore presses, from before any grant-key fetch until the call returns.

## Results to handle

- `businessOutcome` with `username_verify_failed`: the username exists and the password is wrong.
- `businessOutcome` with `grant_required_missing`: the console requires a grant key for new accounts. Show a message. The player's next try passes a fresh key from the game server as `grantKey`. Never call again by yourself.
- `businessOutcome` with `invalid_grant_key`: the key expired, was used or is wrong. Show a message and let the player try again. That press gets a fresh key. Never call again by yourself.
- `businessOutcome` with `invalid_grant` and `step` `sessionSetup`: right after a password change, the server may still be revoking old sessions. Ask the player to sign in again a moment later.
- `failure` with `InvalidArgument` and another `step`: the server refused the format, such as a username that breaks its rules.
- `failure` with `Aborted` and `step` `sessionSetup`: the session changed while the tokens were issued. Offer the sign-in again only while `axyl.session.isSignedIn()` and `axyl.isDisposed()` are both `false`. Otherwise another sign-in finished and the `change` listener owns the screen, or after `dispose()` the code that called it does.
- `failure` with `Cancelled`: the `signal` or `dispose()` stopped the call. The account may already exist.
- Any other `businessOutcome`: show a message for its `code` and let the player retry.

## Verify

- [ ] The password goes to `login.username()` as typed. No game code hashes it.
- [ ] No password, grant key or token is stored, logged or sent to analytics.
- [ ] Empty username and password fields are caught before any grant-key fetch and before `login.username()`.
- [ ] Whether the attempt created a new account reaches the caller: a wrapper that returns a result also returns `isNewAccount`.
- [ ] `isBlock` is checked on `success` before gameplay starts, after the check in step 3 of "Wire it" in `axyl-js-session`.
- [ ] Each call that passes `grantKey` gets a fresh key from the game server. No key is ever reused, including after `username_verify_failed`.
- [ ] Messages come from `code` or `error.code`, and the `switch` has a `default` branch.
- [ ] A reload shows the sign-in screen. The game never keeps the password to sign in again by itself.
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
