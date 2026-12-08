---
name: axyl-js-link-provider
description: 'Hive Axyl JS SDK account linking for a web or HTML5 (H5) browser game: connect a Google, X, Steam or Apple account, or a username and password, to the signed-in player so a guest keeps progress. Use for link buttons, a username and password link form for the current player, link conflicts, dropping the guest credential after a link, and unlinking a provider. Not for username sign-in or sign-up (`axyl-js-username-login`). Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Link a provider in a browser game

Wires a "Keep this account" button that links a Google, X, Steam or Apple account to the signed-in player. A username and password links with a direct call instead ("Link a username" below).
A guest credential is lost when the tab is closed for good, or on a reload in a game that keeps it in page memory, so linking is how a guest keeps the account. After linking, the player signs in with that provider or username next time.
The Installed SDK, Results and Session rules sections below apply to every step.

**Inputs:** the shared `login` from `createLogin` (`axyl-js-setup`), the same provider objects that sign-in uses (`axyl-js-provider-login`), the guest credential holder shared with the guest button when the game has guest sign-in (`axyl-js-guest-login`), the client from `createAxyl` and a signed-in player. For a username link, the username and password the player typed.
**App owns:** the link button or username form and its busy state, a Cancel button, the game's own record of linked providers, the choice shown on a conflict and messages per code.

## Wire it

These steps link Google, X, Steam and Apple. Follow [`link-provider.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/link-provider.ts). Copy its button into the game and fill in the `// APP:` marks. Make sure the button clears the guest credential as step 4 shows: on `success` only when its `guestPlayerId` matches the returned `playerId`, and on `provider_already_connected` or `provider_type_already_exists` only when it matches the player ID read right before the call. Show any result of a link, a username link or an unlink, and change the game's record of linked providers, only after the counter check in step 2 of "Wire it" in `axyl-js-session`. `Auth_SessionChanged`, and `Aborted` at a step other than `validate`, are the exception for messages: they report that change, and the `change` listener owns the screen. They change no record. The guest credential is cleared before that check.

1. Set up each provider as `axyl-js-provider-login` and its references describe: the callback page on the game origin, the provider's own `clientId` (Steam takes none) and the console settings. Linking uses the same `ProviderSignIn` objects.
2. When the game has guest sign-in, pass the same guest credential holder as the guest button, so this button can clear the credential. Without guest sign-in, there is no holder to pass.
3. Show the button only while a player is signed in. Offer it to guest players before they build progress or buy items.
4. Call `login.linkProvider()` in the click handler before any `await`. Only synchronous checks may run before it. Browsers open a window only while they handle a click.

   ```ts
   linkButton.onclick = async () => {
     const linking = axyl.session.playerId() // synchronous, so the window still opens
     const started = sessionCounter // APP: raised by the `change` listener (`axyl-js-session`)
     const cancel = new AbortController() // APP: the Cancel button calls cancel.abort()
     const r = await login.linkProvider(google, { signal: cancel.signal }) // before any await
     if (r.kind === 'success' && guest.current?.guestPlayerId === r.playerId) guest.current = null
     const linked = r.kind === 'businessOutcome' && (r.code === 'provider_already_connected' || r.code === 'provider_type_already_exists')
     if (linked && guest.current?.guestPlayerId === linking) guest.current = null // the player has a link
     // APP: on success, record its providerId only when `started === sessionCounter && !axyl.isDisposed()`. Handle the other results below
   }
   ```

5. Pass `{ signal }` from an `AbortController` that your Cancel button aborts. The window has no time limit of its own. To set one, call `abort()` on that same controller from `setTimeout`, and clear the timer when the call returns, as in `axyl-js-provider-login`.
6. On `success`, record its `providerId` in the game after the counter check. The recipe returns no list of the player's links, and no SDK call lists them for a signed-in player. `auth.getProviderList()` lists the providers the app offers, not the player's links. Next time the player signs in with `login.provider()`, or with `login.username()` after a username link.

## The page never moves

- A link is kept per player account, not per session. After another sign-in, a link the game has not recorded for that player is unknown, not absent: never show it as "not linked".
- `linkProvider()` never moves the page, even with `fallbackRedirectUri`. The session lives in memory, so a page move or a reload would sign the player out.
- Do not offer a redirect button for linking. `axyl.auth.startRedirectSignIn()` signs in. It does not link.
- When the window cannot open, ask the player to allow popups. A guest does not carry over to another browser or to the game outside a portal: opening the game there starts a new guest. Say so before you suggest it, and warn guests in an in-app browser before they build progress.
- For in-app browsers and portal iframes, see [Embedded pages](../axyl-js-provider-login/references/embedded.md) of `axyl-js-provider-login`.

## Conflicts are the player's choice

- `provider_owned_by_other`: the provider account belongs to another player.
- `provider_type_already_exists`: this player already has an account of that provider. The player then has a link, so this player's guest credential no longer works: drop it as below. This also happens when a link that ended as `Cancelled` went through and the retry used another account of that provider.
- For these two, explain the choice and let the player decide. Never switch accounts or unlink a provider automatically.
- `provider_already_connected`: this exact account is already linked. Treat it as done and record the provider after the counter check. The player then has a link, so this player's guest credential no longer works: drop it as below.

## The guest credential after a link

- The first successful link makes this player's guest credential stop working. `restoreGuest()` then returns `invalid_guest_token`.
- On `success`, drop the credential only when its `guestPlayerId` equals the result's `playerId`. Keep the credential of any other player.
- On `provider_already_connected` or `provider_type_already_exists`, for example on a retry after `Cancelled`, the result carries no `playerId`. Read `axyl.session.playerId()` in the click handler right before `login.linkProvider()`, a synchronous check, and drop the credential when its `guestPlayerId` equals that ID. Do not read the ID after the call: the session can change while it runs.
- Never drop it on any other result. The guest may still need it to sign back in.

## Link a username

No recipe links a username: the login recipe's `linkProvider()` takes Google, X, Steam and Apple only. Call `auth.linkProvider()` directly for the current player, only from the player's own action:

```ts
const linking = axyl.session.playerId()
const started = sessionCounter // APP: raised by the `change` listener (`axyl-js-session`)
if (linking === null || username === '' || password === '') return // no one is signed in, or an empty field
const r = await axyl.auth.linkProvider({
  body: { providerId: 'USERNAME', providerUserId: username, providerToken: password },
})
```

- Write `'USERNAME'` exactly, in upper case and without spaces. The SDK hashes the password only for that exact value. A spelling that differs only in case or surrounding spaces, such as `'username'`, throws `AxylUsageError`. Any other value, such as a typo, goes out as an ordinary provider link with the password unhashed.
- Pass the username and the password exactly as the player typed them. The SDK sends the password's SHA-256 hash. Never hash it in the game, or it is hashed twice.
- Never store or log the password, and never keep it to send again later.
- The direct call has no recipe that shares a repeated press. Keep the form busy, and ignore presses, until the call returns.
- A username that has no account yet creates one for this player. A mistyped username links that new name. Confirm the username with the player before the call, and show it again after `success`.
- Never sign in or create a separate account first. The link adds the username to the player who is signed in now.
- It returns the four module result kinds, not recipe results: read `r.data` on `success` and `r.code` on `outcome`.

On `success`, check all three before you record the link:

- `r.data.playerId` equals `linking`, the ID read right before the call.
- `r.data.providerId` is `'USERNAME'`.
- `r.data.providerUserId` is not empty. Keep it as the account ID the server returned for this link.

Never compare `r.data.providerUserId` with the username the player typed, and never hold back a `success` that passes these checks because they differ. When a check fails, do not record the link, keep the guest credential, and treat the link as unconfirmed. On a `success` that passes them, drop the guest credential as "The guest credential after a link" says, with `r.data.playerId`. Then record or show the link only after the counter check, as "Wire it" says.

These `outcome` codes refuse the input. They are not account conflicts: nothing was linked and the session is unchanged. Tell the player what to change, and never resend the same input by yourself or offer an account switch:

- `username_already_exists`: another player already uses this username. Ask for a different username.
- `username_verify_failed`: the password does not match this username. Ask the player to enter the password again.
- `invalid_username_format` or `invalid_password_format`: the username or the password breaks the format rules. Ask for corrected input.

Other results of the direct call:

- `provider_owned_by_other`, `provider_type_already_exists` and `provider_already_connected` follow "Conflicts are the player's choice" and the guest credential rules above, with `linking` as the player ID read before the call.
- `player_not_found`: ask the player to sign in again.
- Any other `outcome` or an `unknownOutcome`: show a general message and log its code.
- `failure` with `Cancelled` or `DeadlineExceeded`: the server may still have linked the username, and without the response the game does not know the account ID the server returned. Keep the link unconfirmed and keep the guest credential. Do not mark it as linked or as not linked, and do not send it again by yourself. The player may press again. When the same player sends the same username again, the answer can come from the earlier attempt: on `username_already_exists`, never tell the player that another player uses the username, and keep the link unconfirmed. No SDK call lists the player's links, so the game cannot settle it by itself. Say that the earlier link may have gone through. Keep only the `{ playerId, username }` pairs of unconfirmed attempts in memory, never passwords. Clear them on a `change` event or a confirmed username link. If `change` occurred during the call, leave the attempts cleared. A press for a pair without an unconfirmed attempt follows the rules above.
- Any other `failure`: show a message by `error.code`. The player may try again with a new press.

## Unlinking

No recipe unlinks a provider. Call `auth.unlinkProvider()` directly, only from the player's own action:

```ts
const started = sessionCounter // APP: raised by the `change` listener (`axyl-js-session`)
const r = await axyl.auth.unlinkProvider({ body: { providerId: 'GOOGLE' } })
// APP: show the result and change the record only when `started === sessionCounter && !axyl.isDisposed()`
```

- It returns the four module result kinds, not recipe results. `GUEST` cannot be unlinked.
- Outcomes include `guest_unlink_blocked`, `last_provider_unlink_blocked` and `provider_not_exist`. Show a message for each code.
- On `success` or `provider_not_exist`, after the counter check, remove that `providerId` from the game's record of linked providers, so the screen no longer shows it as linked.

## Results to handle

These are the results of the recipe's `login.linkProvider()`. A username link follows "Link a username" above.

- `success`: drop the matching guest credential, then record its `providerId` after the counter check.
- `businessOutcome` with `user_canceled`: the player closed the window or declined. Show no error. Inside a portal iframe, a `sandbox` without `allow-same-origin` also ends this way: show the game's address as a hint, and warn an unlinked guest that the game outside the portal starts a new guest.
- `businessOutcome` with another code: show a message for its `code`. Conflicts are above.
- `failure` with `Unavailable` and `WebAuthPopupBlocked`: the window could not open. Ask the player to allow popups. Inside a portal iframe, show the game's address and suggest opening it outside the portal. Before suggesting another browser or the game outside the portal, warn an unlinked guest that it starts a new guest there.
- `failure` with `Unavailable` and no `externalCode`: with `step` `acquireCredential`, the window could not move to the provider. With `step` `link`, a token refresh failed without a verdict. Offer a retry.
- `failure` with `FailedPrecondition` and `Auth_SessionChanged`: another sign-in or a sign-out replaced the session during the call. The link was not sent for the new player.
- `failure` with `FailedPrecondition` and no `externalCode`: no player is signed in and the window did not open, or another sign-in window is still open. Check `isSignedIn()`, then offer a retry.
- `failure` with `Aborted` and `step` `validate`: another recipe call is running. Nothing was sent. Offer a retry after it ends.
- `failure` with `Aborted` at another step: the session changed while the player was at the provider. Nothing was linked. Say only that, without asking anyone to sign in: another player may be signed in now, and the `change` listener owns the screen.
- `failure` with `InvalidArgument`: a setting is wrong, as in `provider()`.
- `failure` with `Unknown`: the provider returned an error. `error.externalCode` holds the provider's own code.
- `failure` with `Cancelled`: your `signal` or `dispose()` stopped the call. The server may still have linked the account. Offer a retry: `provider_already_connected` for the same account means the earlier link went through. Treat it as done. `provider_type_already_exists` for another account of that provider follows the conflict rules above.
- Apple JS adds `Auth_AppleJsNotLoaded`, `Auth_AppleJsStartFailed`, `Auth_AppleStateMismatch`, `Auth_AppleResponseInvalid` and `Auth_AppleAuthorizationError`, as in `provider()`.

## Verify

- [ ] Google, X, Steam and Apple linking uses the copied login recipe's `linkProvider()`, not a hand-written call order.
- [ ] `login.linkProvider()` runs in the click handler before any `await`, with `{ signal }` from an `AbortController` that its Cancel button aborts. A time limit aborts that same controller from `setTimeout`, and the timer is cleared when the call returns.
- [ ] A username link calls `axyl.auth.linkProvider()` with `providerId` `'USERNAME'` and the password as typed, after the player confirmed the username, and only while a player is signed in and both fields are filled. The form stays busy until it returns. No game code hashes, stores or logs the password.
- [ ] A username link `success` is recorded only when `playerId` equals the ID read before the call, `providerId` is `'USERNAME'` and `providerUserId` is not empty. No code compares `providerUserId` with the typed username.
- [ ] `username_already_exists`, `username_verify_failed`, `invalid_username_format` and `invalid_password_format` ask the player to change the input, except `username_already_exists` for the same player and username after an unconfirmed attempt, which stays unconfirmed. Nothing resends it or switches accounts by itself.
- [ ] A username link that ends with `Cancelled` or `DeadlineExceeded` stays unconfirmed and keeps the guest credential.
- [ ] Nothing moves the page or reloads it to link. No redirect button is offered for linking.
- [ ] The link handler drops the guest credential on `success` only when its `guestPlayerId` equals the result's `playerId`, and on `provider_already_connected` or `provider_type_already_exists` only when it equals the ID read right before the call.
- [ ] `provider_owned_by_other` and `provider_type_already_exists` let the player decide. No code switches accounts or unlinks a provider by itself.
- [ ] `provider_already_connected` is treated as done. `user_canceled` shows no error.
- [ ] `unlinkProvider()` runs only from the player's own action. Its `success` and `provider_not_exist` remove the provider from the game's record.
- [ ] A link, username link or unlink result, other than `Auth_SessionChanged` and `Aborted` at a step other than `validate`, is shown, and the record of linked providers changes, only after the counter check from step 2 of "Wire it" in `axyl-js-session`. The guest credential is dropped before that check.
- [ ] Guest players are offered linking before they build progress or buy items.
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
