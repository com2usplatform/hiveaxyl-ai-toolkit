---
name: axyl-js-api-calls
description: 'Hive Axyl JS SDK module calls for a web or HTML5 (H5) browser game that no recipe covers: calling a TCB function already deployed in the Console and showing its result (in a JS game project this is `tcb.processGatewayRequest` from the game, not the `axyl-tcb-function` workflow), mailbox, coupons, maintenance and update checks, account APIs and the analytics send call (`collectClientLog`; event design and log integration belong to `axyl-integrate-analytics-log`). Use for reading mail, redeeming a coupon, changing a password, deleting an account, and for result kinds, failure codes, timeouts and `idempotencyKey` of module calls. The JS SDK has no push module and no web subscription flow: use this skill to say so for web push or subscription requests. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Module API calls in a browser game

Calls feature module APIs directly and handles their results.
Sign-in and payments have recipes and their own skills. This skill covers the calls that no recipe makes.
The Installed SDK and Results sections below apply to every call.

**Inputs:** the client from `createAxyl` (`axyl-js-setup`), the feature the game needs and, for `mailbox`, `coupon`, `tcb` and the account APIs except `getProviderList`, a signed-in player and, for `withdrawPlayer` in a game with guest sign-in, the guest credential holder shared with the guest button (`axyl-js-guest-login`).
**App owns:** the screens, the player's message for each code, retry buttons, the last data shown, and every grant of items or rewards, which runs on the game server.

## Other skills

- Sign-in: `axyl-js-guest-login`, `axyl-js-username-login`, `axyl-js-custom-login`, `axyl-js-provider-login`. Linking: `axyl-js-link-provider`. Sign-out: `axyl-js-logout`.
- Session state and the access token for the game server: `axyl-js-session`.
- PG purchases and the `payment` module: `axyl-js-purchase`.
- Analytics event design and log integration: `axyl-integrate-analytics-log`.
- The JS SDK has no push module and no subscription or store purchase flow for the web. Any subscription or store API in the installed `payment` module is a plain call, not a flow. Say so instead of using a Unity skill.

## Wire it

1. Register only the modules the game calls, in the one `createAxyl` call. Import each from its own path, such as `@com2usplatform/hiveaxyl/coupon`. The `<script>` bundle holds every module on `HiveAxylSDK`.

   ```ts
   const created = createAxyl({ appId, clientId, modules: { auth: auth(), token: token(), coupon: coupon(), mailbox: mailbox() } })
   ```

   The coupon reward arrives as mail. Register `mailbox` too when the game shows that mail or checks the mailbox after a failed redeem.

2. `mailbox`, `coupon`, `tcb` and the account APIs, except `getProviderList`, need a signed-in player, so register `auth` and `token` with them and sign in with the login recipe. The `service` APIs and `analytics` need no sign-in.
3. A module you did not register fails at TypeScript compile time and throws `AxylUsageError` at run time. Register it. Do not catch the error.
4. Call `axyl.<module>.<method>(request, options)` and branch on every kind, as in [Call a module](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#4-call-a-module). A call that needs a player can return `success` after the player changed. Before you show or cache its result, check that the call was not started for the previous player, with the counter from step 2 of "Wire it" in `axyl-js-session`:

   ```ts
   const started = sessionCounter // APP: raised by the `change` listener (`axyl-js-session`)
   const r = await axyl.coupon.redeemCoupon({ body: { couponCode } })
   if (started !== sessionCounter || axyl.isDisposed()) return endWaiting() // started for the previous player; APP: end only the waiting state (`axyl-js-session`)
   switch (r.kind) {
     case 'success': showReward(r.data.mailId); break
     case 'outcome': showMessage(r.code); break // declared, for example `coupon_already_used`
     case 'unknownOutcome': log(r.code); showMessage('unknown'); break // a code this SDK version does not know
     case 'failure': showError(r.error.code); break
     default: showError('unknown')
   }
   ```

   A `success` of `changeUsernamePassword` or `withdrawPlayer` usually raises the counter once by ending its own session, so it needs the different check in step 2 of "Wire it" in `axyl-js-session`. Clean up the guest credential by the call's own player ID before any counter check returns, as that step says.

## Read the API from the package

- Take method names, request shapes, response fields and `outcome` codes from the installed type declarations in `node_modules/@com2usplatform/hiveaxyl/dist/`. Each module has its own `.d.ts` file, such as `coupon.d.ts`.
- Each method's `/** */` comment says what it does. The `outcome` codes are listed in each method's and module's comment. Handle each of them as game logic, not as an error.
- Copy the request shape from its type, such as `RedeemCouponRequest`. Never guess a field or take it from the Unity SDK. [Coming from the Unity SDK](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#coming-from-the-unity-sdk) maps the Unity concepts.
- What each module holds:
  - `mailbox`: received and sent mail. A list carries the cursor for the next page in `meta.page`.
  - `coupon`: `redeemCoupon`. The reward goes to the mailbox, and the result carries its `mailId`. To show that mail, find the item with the same `mailId` in `getReceivedMails({ searchRequest: {} })`, then pass its `mailRecipientId` and a `language` to `getReceivedMail()`. Skip an item without `mailRecipientId`. `getMail()` is for sent mail. If it is not on the first page, read the next pages: pass `nextCursor` from `meta.page` as `searchRequest.cursor`. If it is still missing, the mail may not have arrived yet: offer a refresh.
  - `service`: `getActiveMaintenances`, `checkClientUpdate` and `checkCountryBlock`.
  - `tcb`: `processGatewayRequest` runs a Cloud Function on Tencent CloudBase. `functionParam` is a JSON object as a string. Handle `scf_invocation_failed` (the call to TCB itself failed) and `function_execution_failed` (the function ended with a runtime error) as separate `outcome` codes. Read the method's comment in `tcb.d.ts` for all declared codes and any documented `data` fields.
  - `auth`: besides the sign-in APIs the recipe uses, `changeUsernamePassword`, `withdrawPlayer`, `getBlockStatus`, `unlinkProvider` and `getProviderList`. A direct `linkProvider` for `USERNAME` follows "Link a username" in `axyl-js-link-provider`.

## Failures

- Read the "Failure codes" table in the installed package's `llms.txt`, and [Failure codes](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#failure-codes) in its README for when each code happens and what the SDK already retried. Do not guess a code's meaning.
- `Unauthenticated` does not mean the player signed out. The SDK refreshes the token itself. Wait for `session.on('change')`.
- `FailedPrecondition` with `Auth_SessionChanged`: the sign-in state changed during the call, and the call was not sent as the new player. Call again only if the player now signed in should make it.
- `ResourceExhausted`: an HTTP 429 the SDK's retries did not clear, a `Retry-After` longer than the SDK waits, or too many calls waiting for a token refresh. Let the player try again after a while, and start fewer calls at once. A POST sent again is a new action, unless its API declares an `Idempotency-Key` header and the resend passes the same `idempotencyKey` (see "Sending an action again").
- The SDK already retries GET, PUT and DELETE, and a 429. Never add an automatic retry loop. Offer the player a retry.
- Check the state before a resend. After a coupon `failure`, look in the mailbox for the reward before you redeem again. A repeat can end as `coupon_already_used` or a limit code such as `coupon_account_limit_exceeded` even when the reward is there. A `failure` carries no `mailId`, and no field ties a mail to the coupon that sent it. If the game gives coupon reward mail its own `mailCategory`, filter the received mail by it. Otherwise show the player the received mail instead of guessing which mail is the reward. After a failed `markMailAsRead`, get the mail again.
- `credential_not_found` from `tcb` means the project has no active API credential. It is not a player sign-in problem. Report it to the developer.

## Values

- IDs are strings. Pass them as the SDK returned them. Never convert them to numbers: values above 2^53 lose digits. A number path value that is not a safe integer ends as `failure` with `InvalidArgument`.
- The mailbox does not grant attachments. Marking `ATTACHMENT` as read records only the read time. The game server validates and grants them.
- Mail sent from the console (`senderType` `ADMIN`) always has `attachmentType` `ITEM`, and its `referenceId` is the item code registered in the console. The game server grants it by mapping `referenceId` to the game's item or currency. Never branch on `attachmentType` for it.
- Mail the game server sends can use `attachmentType` values the game defines, so its rules differ from console mail.

## Waiting and `signal`

- With the default settings, a POST can wait about 30 s and a GET about 2 min 10 s, longer with a 401, a 429 or `Retry-After`. See [How long a call can wait](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#how-long-a-call-can-wait).
- On a screen that waits for a call, pass `{ signal }` with a time limit. A stopped call ends as `failure` with `Cancelled`.
- Chrome and Edge before 103, Firefox before 100 and Safari before 16 lack `AbortSignal.timeout`, and the SDK supports these browsers. Check for it first. Without it, call `abort()` on an `AbortController` from `setTimeout`:

  ```ts
  function timeoutSignal(ms: number): AbortSignal {
    if (typeof AbortSignal.timeout === 'function') return AbortSignal.timeout(ms)
    const controller = new AbortController()
    setTimeout(() => controller.abort(), ms)
    return controller.signal
  }
  ```
- When the screen also has a Cancel button, call `abort()` on that button's `AbortController` from `setTimeout` instead. Use a new controller for each call, and clear the timer when the call returns. The call takes one `signal`, so a separate time limit signal leaves the Cancel button unable to stop the wait.
- A cancel stops only the SDK's wait. The server may still have done the work.
- To shorten every call instead, pass `network: { timeoutMs, maxRetries }` to `createAxyl`.

## Sending an action again

- `idempotencyKey` applies only to APIs that declare an `Idempotency-Key` header, such as `sendMail`. The method's comment says so.
- For such an API, the SDK creates a new key for each call without your own key. A call you send again yourself is then a new action to the server. To send an action again safely, create a key in the app before the first call. Pass it as `idempotencyKey` on the first call and on every resend of that action. Use a new key for a new action.
- An empty or whitespace-only `idempotencyKey` throws `AxylUsageError` on any call. Leave it out to let the SDK create one for an API that declares the header.

## Analytics client logs

- Register `analytics()` and call `axyl.analytics.collectClientLog({ body: { logBody: [event] } })`. The response has no fields. Check only `kind`.
- Choosing events and wiring the game's log sending: `axyl-integrate-analytics-log`. Its event definitions and required fields win over this section.
- Every event carries `eventName`, `eventTime`, `deviceId`, `identifierProvider: 'hive'` and its own `guid` (`crypto.randomUUID()`; where it is missing, build a UUID v4 from `crypto.getRandomValues()`). Analytics sets the log aside, unprocessed, when a required field is missing. This is an Analytics processing rule, not an SDK rule: it applies even though the installed package's types and examples mark these fields optional or leave them out.
- `eventTime` is the time the event happened, in RFC 3339, such as `new Date().toISOString()` taken at that moment.
- `deviceId` is `axyl.auth.deviceKey()` when `auth` is registered. It works before sign-in. Without `auth`, send `'unknown'`, the same fallback as the Unity sample. Never create another key or register `auth` only for this.
- Never put `userId`, `appId` or `appIdGroup` on the event. The SDK and the server fill them.
- Other fields are attributes the game defines, as plain numbers or strings. Put them directly on the event. Never JSON-encode a value or nest objects.
- A log that is not `success` is not shown to the player and is never sent again automatically: it may already have reached the server. Log its `eventName` and `guid` with the result's code and trace ID, which can be missing. These two fields are an Analytics exception to "Log only" under Results. The SDK logger masks them.
- Declare a named event shape with `type`, not `interface`. TypeScript rejects an `interface` there.
- Requests go out with `keepalive` when they fit the browser limit, so closing the tab right after the call does not cancel a request that has already gone out. A call still waiting for a token refresh or a retry can be lost. Firefox supports `keepalive` from version 133. Sending logs needs no `pagehide` handler. A game that disposes the client on `pagehide` for shared computers cancels logs still being sent (`axyl-js-guest-login`).
- The limit is 64 KiB in total for `keepalive` bodies in progress on one page. Every SDK client, `navigator.sendBeacon` and your own `keepalive` requests share it. A larger log goes out without `keepalive`, and closing the tab can cancel it. Calling `dispose()` when the tab closes cancels logs still being sent.
- Never send the SDK's `logger` output through `analytics`. Each analytics call is a request, so it logs again.

## Account APIs

- Pass passwords to `changeUsernamePassword` as the player typed them. The SDK hashes them. Hashing them yourself hashes them twice. Never store or log either password, and never keep one to send again or to sign the player back in after the session ends.
- An empty password ends as `failure` with `InvalidArgument`, and nothing is sent. A missing `body` or a password that is not a string throws `AxylUsageError`.
- A successful `changeUsernamePassword` or `withdrawPlayer` clears the session that started the call. A sign-in that finished while it ran stays. The server revokes the sessions on every device. Switch screens on `change`. Any other result does not end the session by itself, so the player can try again. A token refresh can still end it: switch screens on `change`. Right after a password change, a sign-in can end as `invalid_grant`. Ask the player to sign in again a moment later.
- A withdrawn guest cannot sign back in. Read `axyl.session.playerId()` before `withdrawPlayer`. On `success`, clear the guest credential holder (`axyl-js-guest-login`) when its `guestPlayerId` equals that ID, so the next "Play as guest" press creates a new guest. Other results keep the holder. A `Cancelled` or `DeadlineExceeded` result does not tell whether the server deleted the account. If that guest's next `restoreGuest()` ends as `invalid_guest_token`, the credential no longer works: the account may have been deleted, or linked, for example in another tab. Offer starting over and, where the game has provider or username sign-in, that sign-in too.
- Unlinking a provider: `axyl-js-link-provider`. Sign out with the recipe's `login.logout()` (`axyl-js-logout`).
- Never use `loginWithAccessToken` to restore a session. The web SDK does not persist tokens (`axyl-js-session`).

## Verify

- [ ] Each module the game calls is registered in the one `createAxyl` call, and no unused module is.
- [ ] Every method name and request shape matches the installed type declarations.
- [ ] Every result branches on `kind`, and every `switch` on `kind`, `code`, `error.code`, `reason`, `step` or an enum value has a `default` branch. Messages come from `code` or `error.code`.
- [ ] Declared `outcome` codes have their own messages. `unknownOutcome` gets a general message and its code is logged.
- [ ] A failed query keeps the last data for the same player and offers a retry.
- [ ] No screen or cache shows the result of a call started for the previous player: each call that needs a player checks the counter from step 2 of "Wire it" in `axyl-js-session` and `axyl.isDisposed()` after its `await`, before it shows or caches the result. A `success` of `changeUsernamePassword` or `withdrawPlayer` is shown only under the check that step gives for it. Guest credential cleanup by the call's own player ID runs before any counter check returns.
- [ ] `Unauthenticated` alone never switches to the sign-in screen.
- [ ] A screen that waits for a call passes a `signal`.
- [ ] A resent action whose API declares an `Idempotency-Key` header reuses its own `idempotencyKey`. No key is empty or whitespace only.
- [ ] IDs stay strings.
- [ ] After `withdrawPlayer`, the guest credential is cleared only on `success` and only when its `guestPlayerId` equals the player ID read before the call.
- [ ] A `tcb` call handles `scf_invocation_failed` and `function_execution_failed` as separate `outcome` codes, not inside `success`.
- [ ] Every analytics event has `eventName`, an occurrence-time `eventTime`, `deviceId`, `identifierProvider: 'hive'` and its own `guid`, and no `userId`, `appId` or `appIdGroup`. A log that is not `success` is logged with its `eventName` and `guid`, not shown to the player, and not resent.
- [ ] After a coupon `failure`, the mailbox is checked before the coupon is redeemed again.
- [ ] Mail attachments are added to the player's game data by the game server, not by the page.
- [ ] Attachments of mail sent from the console (`senderType` `ADMIN`) can be claimed: the game server maps `referenceId` to an item or currency without branching on `attachmentType`.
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
