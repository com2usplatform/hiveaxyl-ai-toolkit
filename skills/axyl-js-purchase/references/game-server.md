# What the game server does with a purchase

The SDK never confirms a payment. Any player can read and change browser code and memory, so the game server decides whether items are granted.
This page states the server's duties, not the requests it sends.
See also [What your game server does](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#what-your-game-server-does) in the integration guide.

## What the game sends

- The `purchase` from `openPayment()` or `recoverPurchases()`, with `await axyl.session.getAccessToken()` read just before each request. When it is `null`, send and close nothing, leave the purchase open, and call `recoverPurchases()` once more on the player's next return, also for a purchase that came from `recoverPurchases()`.
- Send the access token only to your own game server. Never put it in URLs, logs or analytics.
- Do not send a purchase when the sign-in state changed since the call that returned it. Its player's next `recoverPurchases()` returns it.
- Send one purchase at a time from one recovery.

## Verify the receipt

- Verify `purchase.axylReceipt` with the Hive Axyl receipt verification API. It is a server API, but it does not take your server credentials.
- Call it with the access token of the player who paid. With server credentials it fails with `payment_resource_not_found`.
- Check the account, the product and the price yourself. The client sends the `price` and `currency` from `listProducts()`, but the client values are never the authority.
- `iapPayload` reaches the game server unchanged. Put your own order reference there with `JSON.stringify` if the server needs to match the purchase.
- The console lists a purchase in its payment history only after this verification.
- `axylReceipt` is for the game server only. Never log it, and never log the access token.

## Grant once per transaction

- Grant the items once per transaction. Keep a record of granted transactions on the server.
- A purchase that was already granted is confirmed again without granting twice. Recovery returns every purchase that is not closed, and two recoveries can overlap.
- A player who paid in two windows has two purchases. Grant each one.
- Answer the game with a confirmation only when the grant of this purchase is confirmed, now or before. Any other answer must leave the purchase open. The usage example's `DeliveryConfirmation` uses `granted: true` for this.
- Return a closing receipt with the confirmation when the server gets a newer one. The game passes it as `closePurchase(purchase, { receipt })`. Without it, the recipe closes with the purchase's own `axylReceipt`.
- After a failed close, the next `recoverPurchases()` returns the purchase and the game sends it again. The server confirms it without granting twice.

## Account UUID

`accountUuid(namespace, playerId)` in the payment recipe builds the optional `accountUuid` of a purchase order.

- It is the UUIDv5 of the player ID under your game's namespace. It matches `AccountUuid` in the Hive Axyl SDK for Unity, so the same player gets the same value on every platform.
- Choose the namespace once and never change it.
- Pass the player ID from `axyl.session.playerId()` as is.
- It returns `null` when the namespace is not a UUID, the player ID is not a plain decimal number or is outside the 64-bit range, or the page is not secure. Never replace a `null` with another value. Omit `accountUuid` instead, and report a `null` for a signed-in player as a configuration error.
- It can reject when Web Crypto fails. It takes no client, so a rejection is never an `AxylUsageError`. Build it after sign-in inside `try`/`catch`, and omit `accountUuid` when it rejects.
- The SDK does not add it. Pass it in the order to `openPayment()`.
- It is async. Build it after sign-in, before the player presses the buy button. Awaiting it inside the click handler before `openPayment()` lets the browser block the window. Build it again after every sign-in.
- Store it with the `playerId` it was built from, and only while the check from step 2 of "Wire it" in `axyl-js-session` passes for the counter read when the build started. In the click handler, use it only when the stored `playerId` equals `axyl.session.playerId()`. Clear it on sign-out.
