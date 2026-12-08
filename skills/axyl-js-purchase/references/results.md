# Payment recipe results

What the game does with each result of the payment recipe. Branch on `kind`, then on `code` or `error.code` and `error.externalCode`. Every `switch` needs a `default` branch. "Look again on return" means: call `recoverPurchases()` once more when the player next returns to the game.

## `openPayment()`

When the result has no `purchase`, keep the buy button usable. Only `Auth_SessionChanged` requires a recovery lookup before offering a new payment.

| Result                                                                | What it means                                                                                                            | What the game does                                                                                                                                                                                                               |
| --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `success`                                                             | The server lists an open purchase of this product, and it is recorded. It can be an earlier purchase of the same product | Send `purchase` to the game server with the checks of step 4 in the skill's "Wire it", and close it only after a confirmed grant. Then call `recoverPurchases()`, even if it stayed open. Look again on return                                                                                                               |
| `notFound`                                                            | The window looked closed and the server has no open purchase of this product. No `step`                                  | Show "not found yet" with a "check again" button that calls `recoverPurchases()`. Look again on return. Not an error. The buy button stays usable                                                                                |
| `businessOutcome`, `payment_resource_not_found`, no `purchase`        | The server has no open purchase at all                                                                                   | Same as `notFound`                                                                                                                                                                                                               |
| `businessOutcome` with `purchase`                                     | The payment was found, but recording failed. Not granted yet                                                             | Show a message by code, then call `recoverPurchases()`. Look again on return                                                                                                                                                     |
| `failure` with `purchase`                                             | The payment was found, but `signal`, `dispose()` or an error ended the call. Not granted yet                             | Show a message by code. Do not send or close it now. Leave it open: the next return to the game, sign-in or "check again" finds it                                                                       |
| `failure`, `Unavailable`, `externalCode` `WebAuthPopupBlocked`        | The browser blocked the window                                                                                           | Ask the player to press the button again or to allow popups. Inside a portal iframe, warn an unlinked guest first that the game outside the portal starts a new guest, then suggest opening it there and show the game's address |
| `failure`, `Unavailable`, no `externalCode`, `step` `storePurchase`   | The payment page did not open. Nothing was paid in it                                                                    | Ask the player to try again from a click                                                                                                                                                                                         |
| `failure`, `Aborted`, `externalCode` `Payment_InProgress`             | Another `openPayment()` is still running. Nothing was sent                                                               | Wait for the open payment to end                                                                                                                                                                                                 |
| `failure`, `FailedPrecondition`, `externalCode` `Auth_SessionChanged` | The sign-in state changed during the payment. The recipe sent no further request                                         | Do not send or close any purchase of that payment. Call `recoverPurchases()` once the player who paid is signed in. Offer a new payment once that lookup returns `payment_resource_not_found`, or `success` and each purchase it returned was closed after its grant. Otherwise keep the "check again" button, which looks again for that player. The player may already have paid in the old window |
| `failure` at `restore`                                                | The lookup failed. It says nothing about the payment                                                                     | Show a message by code. Look again on return                                                                                                                                                                                     |
| `failure`, `Cancelled`, `step` `storePurchase`                        | `signal` or `dispose()` ended the call. In Chromium and WebKit the window can stay open                                  | Look again on return. The player can still pay in that window                                                                                                                                                                    |
| `failure`, `InvalidArgument`, `step` `validate`                       | The order is invalid. Nothing was sent                                                                                   | Fix the code. See the input rules below                                                                                                                                                                                          |
| Any other `businessOutcome` or `failure`                              | See the step table below                                                                                                 | Show a message by code. Log the code and `step`                                                                                                                                                                                  |

- Input rules: an empty `productId`, a `quantity` that is not a whole number from 1 to 999 (left out, it is 1), a `price` that is not a finite number of 0 or more, an empty `currency` or an `order` that is not an object returns `InvalidArgument`.
- `Auth_SessionChanged` before the payment page opened: the recipe closed the window and nothing was paid. After the page opened: the recipe returns only after the player closes the window. Until then a new `openPayment()` returns `Payment_InProgress`, even for the player now signed in. Abort the old call with its `signal` if you need to stop waiting. In Chromium and WebKit the window can stay open, and the player can still pay there. One exception: when a purchase was already found while the window was open, the recipe returns at once, the window stays open and a new `openPayment()` is not blocked.
- A purchase found while the window is open ends the call. The window stays open, and a payment there may finish later.

## `recoverPurchases()`

| Result                                                                | What the game does                                                                                      |
| --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `success`                                                             | Send each purchase to the game server one at a time with the checks of step 4 in the skill's "Wire it", then close it after the grant. An empty `purchases` list is normal |
| `businessOutcome`, `payment_resource_not_found`                       | Nothing to recover. Show nothing                                                                        |
| `failure`, `FailedPrecondition`, `externalCode` `Auth_SessionChanged` | The list would belong to the previous player. Call it again for the player now signed in                |
| Any other `businessOutcome` or `failure`                              | Not an empty list. Show a message by code and try again later. The purchases stay open                  |

## `closePurchase()`

| Result                                                         | What the game does                                                                                                               |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| `success`                                                      | The transaction is closed. It carries `orderId` and `storeTransactionId`. It does not confirm the payment                        |
| `failure`, `InvalidArgument`, `step` `validate`                | Neither `{ receipt }` nor the purchase's `axylReceipt` was there. Nothing was sent. Fix the code                                 |
| `failure`, `Aborted`, `externalCode` `Payment_CloseInProgress` | A close of the same purchase is still running. Nothing was sent. Use the result of the first call, even after you cancelled it   |
| Any other `businessOutcome` or `failure`                       | The game server already granted the items. Do not grant again. Leave the purchase open: the next `recoverPurchases()` returns it |

## `step`

`businessOutcome` and `failure` carry `step`, where the call stopped. Log it with the code. Handle unknown steps in a `default` branch.

| `step`          | What already happened                                                                                  |
| --------------- | ------------------------------------------------------------------------------------------------------ |
| `validate`      | The input was checked, another payment was running, or the purchase was being closed. Nothing was sent |
| `products`      | The product list request                                                                               |
| `prePurchase`   | The pre-purchase record. Nothing was paid                                                              |
| `storePurchase` | The payment URL request or the payment window. The player may have paid only if the window opened      |
| `restore`       | The lookup of open purchases. The player may have paid                                                 |
| `record`        | The purchase was found and is still not granted                                                        |
| `finalize`      | The close request. The items were already granted. Do not grant them again                             |

## Windows that stay open

- In Chromium and WebKit browsers a window that shows the payment page stays open after `signal` or `dispose()`. Firefox closes it.
- The next `openPayment()` then opens a second window. If the player pays in both, `recoverPurchases()` finds both purchases, and the game server grants each one.
- The payment window has no time limit of its own. To limit how long `openPayment()` waits, call `abort()` from `setTimeout` on the `AbortController` whose `signal` you pass, and clear the timer when the call returns. When a button or the game also stops the call, use that same controller: the call takes one `signal`, so a separate `AbortSignal.timeout(ms)` passed instead leaves the other stop unable to end the wait. The copied payment recipe's `signal` comment still suggests `AbortSignal.timeout(ms)` and names only Safari before 16: follow this paragraph instead. Once the call has returned, the signal no longer closes the window.
- When a portal page on another origin sends `Cross-Origin-Opener-Policy: same-origin`, the payment ends as `WebAuthPopupBlocked` and a blank window stays open that the SDK cannot close. Allowing popups does not help.
