# Apple

Apple signs in with Apple JS by default, the script Apple publishes for the web. Apple JS opens Apple's window itself and hands the answer back to the game page. It never moves the page.
The Hive Axyl server exchanges the code. The Hive Axyl relay is an optional second way.

```ts
const apple = {
  provider: 'SIGNIN_APPLE',
  authorizeEndpoint: 'https://appleid.apple.com/auth/authorize', // used only by the relay
  clientId: 'YOUR_APPLE_SERVICES_ID',
  scope: 'name email',
  redirectUri: `${location.origin}/callback.html`,
  fallbackRedirectUri: `${location.origin}/play`, // used only by the relay
} satisfies ProviderSignIn
```

## Setup

- `clientId` is the Services ID with Sign in with Apple.
- In the Services ID, add the game domain and register `redirectUri` as a Return URL. The recipe sends the same `redirectUri` with the code exchange, character for character.
- `redirectUri` must be an `https:` page on a domain name, on the game page origin, without `#` or user info.
- In the Hive Axyl console, the developer enters the Services ID and the Sign in with Apple private key (`.p8`) with its Key ID and Team ID.
- `scope` defaults to `name email`. An empty scope asks for neither. Any other scope fails with `InvalidArgument`. The recipe does not return the name or the email.
- Apple rejects loopback addresses such as `127.0.0.1` or `localhost`. Test Apple sign-in on a deployed `https:` page.

## Apple JS

- Call `preloadAppleJs()` from the login recipe each time the sign-in screen opens. Call it only on pages that offer Apple sign-in through Apple JS.
- Apple JS is a third-party script. On a page that a redirect sign-in can return to, call `preloadAppleJs()` only after `completeProviderRedirect()` returned.
- Allow `https://appleid.cdn-apple.com` in `script-src`. Apple JS then runs with the same rights as the SDK. The recipe loads it without an `integrity` hash, because Apple can change the file behind the URL.
- A click before Apple JS has loaded returns `Unavailable` with `Auth_AppleJsNotLoaded`. The recipe starts to load it. Ask the player to try again in a moment. If it repeats, check that `script-src` allows `https://appleid.cdn-apple.com`.
- When the browser blocks Apple's window, the result is `WebAuthPopupBlocked`, even with `fallbackRedirectUri`. Ask the player to allow popups.
- A Cancel button stops the wait, but Apple's window stays open. The recipe ignores its later answer.
- A newer Apple JS sign-in on the page ends an older one as `Cancelled`, even from another login flow. Keep one Apple button busy at a time, including a sign-in and a link button.
- `completeProviderRedirect()` cannot finish an Apple sign-in without the relay. There is no redirect button for Apple JS.

Apple JS adds these `externalCode` values to `failure`:

| `externalCode`                 | Meaning                                         | App does                       |
| ------------------------------ | ----------------------------------------------- | ------------------------------ |
| `Auth_AppleJsNotLoaded`        | Apple JS is still loading                       | Ask to try again in a moment   |
| `Auth_AppleStateMismatch`      | Apple's answer did not belong to this sign-in   | Offer a retry                  |
| `Auth_AppleResponseInvalid`    | Apple's answer lacked the code or identity token | Offer a retry                  |
| `Auth_AppleJsStartFailed`      | Apple JS failed to start the sign-in            | Offer a retry                  |
| `Auth_AppleAuthorizationError` | Apple returned an error without a usable code   | Offer a retry                  |

## Optional relay

Pass `appleRelayUri` to `createLogin` to sign in with Apple through the Hive Axyl relay instead: `/auth/v1/provider/callback` on the Hive Axyl server, such as `https://core-api.hiveaxyl.com/auth/v1/provider/callback`. You host nothing for it.

- Apple then returns to the relay, which sends the player on to `redirectUri`, or to `fallbackRedirectUri` after a page move.
- Add the relay's domain to the Services ID's domains, and register the relay as its Return URL instead of the game pages.
- Register the callback page and the game page for the app in the Hive Axyl console, so the relay can send the player there.
- `redirectUri` and `fallbackRedirectUri` must not contain `|`. `appleRelayUri` must be `https:`, without `#`, and not on a loopback host. Otherwise the call ends as `InvalidArgument`.
- With the relay, the recipe uses `authorizeEndpoint` and `fallbackRedirectUri`, and a redirect button for Apple works (see `embedded.md`).
- Apple's code in the address works without a verifier. Load third-party scripts only after `completeProviderRedirect()`, so no script reads it.
- With the relay, Apple JS is not used. Skip `preloadAppleJs()` and its `script-src` entry.

## Verify

- [ ] Without the relay, the sign-in screen calls `preloadAppleJs()` when it opens, after `completeProviderRedirect()` returned on a page that calls it, and `script-src` allows `https://appleid.cdn-apple.com`.
- [ ] With Apple JS, the Services ID lists the game domain and `redirectUri` as a Return URL. Through the relay, it lists the relay's domain and the relay URL as the Return URL.
- [ ] Apple sign-in was tested on a deployed `https:` page, not on `localhost`.
- [ ] Every Apple `externalCode` above maps to a message, and unknown codes get a general one.
