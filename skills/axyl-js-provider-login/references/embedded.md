# In-app browsers, iframes and cut window links

Sign-in windows fail in some places a game runs: in-app browsers, portal iframes and pages with a strict `Cross-Origin-Opener-Policy`.
The SDK shows no message in any of them. The game tells the player what to do.

## Detect the environment

Call `detectEnvironment()` from `@com2usplatform/hiveaxyl` when the sign-in screen opens. It works at any time, also before `createAxyl`.

```ts
if (detectEnvironment().inAppBrowser !== null) screens.showError('open_in_browser') // APP: your own message
if (detectEnvironment().inIframe) {
  // APP: on WebAuthPopupBlocked or user_canceled here, ask the player to open the game in its own tab. Show its address.
}
```

- `inAppBrowser` is `kakaotalk`, `line`, `instagram`, `facebook`, `naver`, `androidWebView` or `null`. Accept unknown values.
- Detection reads the User-Agent and is best effort. An app that does not mark its User-Agent, such as many apps that wrap a WebView, reports `null`.

## In-app browsers

- In a known in-app browser, the sign-in window does not open. Outside an iframe, with `fallbackRedirectUri`, `provider()` tries to move the page. It returns `redirecting` when the move starts, or a `failure` when it cannot start. Without `fallbackRedirectUri`, the result is `WebAuthPopupBlocked`. Apple through Apple JS never moves the page, so a blocked Apple window is `WebAuthPopupBlocked` either way.
- Google refuses sign-in in many in-app browsers. The page move can then stop on a Google error page. Ask the player to open a regular browser before a Google sign-in.

## Portal iframes

- Inside an iframe the recipe never moves the page, even with `fallbackRedirectUri`. A blocked popup ends as `WebAuthPopupBlocked`. Providers such as Google refuse to show their sign-in pages inside a frame.
- The portal's `sandbox` needs `allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox`. Without `allow-same-origin`, sign-in ends as `user_canceled` even after the player signs in. Give the portal operator the tag from [Page security](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#page-security).
- When a portal page on another origin sends `Cross-Origin-Opener-Policy: same-origin`, sign-in ends as `WebAuthPopupBlocked`. A blank window stays open, and the SDK cannot close it. Allowing popups does not help.
- When `detectEnvironment().inIframe` is `true` and sign-in ends as `WebAuthPopupBlocked` or `user_canceled`, ask the player to open the game outside the portal, in its own tab. Other codes keep their own message. Show the game's address: a `sandbox` without `allow-popups` also stops the game from opening that tab.
- A guest does not carry over to the game outside the portal. Offer linking (`axyl-js-link-provider`) while the portal still lets windows open. When it cannot, warn a guest with progress or purchases before you suggest the game outside the portal.

## Cut window links

A `Cross-Origin-Opener-Policy` on the game page or the provider page can cut the link to the sign-in window. The window then looks closed at once, and the sign-in can end as `user_canceled`. The SDK cannot tell a cut link from a player who closed the window.

- Set the game page's policy to `same-origin-allow-popups` or weaker. When the game page itself sends a stricter policy, every popup sign-in fails the same way, also after a retry or in a regular browser. Report it to the developer as a hosting fix: weaken the policy, or, outside an iframe, offer the redirect sign-in, for Apple through the relay.
- When `user_canceled` comes right after the window opened, offer a redirect sign-in as another button. Offer it only for Google, X, Steam, and Apple through the relay. Apple JS has no redirect button: show a hint, not an error, to try again or to use a regular browser. When the game page's own policy is stricter, retrying or another browser does not help Apple JS: report the hosting fix above instead. The SDK sets no time limit for "right after". The game picks a short one, such as a second or two, and can also offer the button after any `user_canceled`. The recipe moves the page only when the popup is blocked, so this button is your own code.
- A page with cross-origin isolation, such as a multithreaded WebAssembly build, sends `Cross-Origin-Opener-Policy: same-origin`. Outside an iframe, offer the redirect sign-in as its only provider button. For Apple, this needs the relay.
- Never show the redirect button inside an iframe.

## Redirect button

Follow [Redirect button](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#redirect-button). The button calls `axyl.auth.startRedirectSignIn()`. `login.completeProviderRedirect()` finishes it on the next page load.

- `provider` is `'GOOGLE'`, `'X'`, `'STEAM'` or `'SIGNIN_APPLE'`. `redirectUri` is the game page, the same URL as `fallbackRedirectUri`.
- Google and X need a fresh PKCE pair from `axyl.auth.newPkce()`. The URL carries its `challenge`, and `codeVerifier` carries its `verifier`.
- Steam uses `protocol: 'steamOpenId'` and needs no verifier.
- Apple works only through the relay. The URL names `appleRelayUri` as its redirect URI. Pass the same `appleRelayUri` to `createLogin`, or `completeProviderRedirect()` cannot finish the sign-in. Its `state` is the game page, `|` and the SDK's `state`. Apple needs no verifier.
- The URL builders `oauthUrl()` and `steamLoginUrl()` are in your copy of the login recipe, which does not export them. Export them from that copy, or copy them next to the button.
- `startRedirectSignIn()` returns `undefined` once the page starts to move, or a `failure`. `newPkce()` returns a promise that rejects when Web Crypto fails, and throws `AxylUsageError` at once after `dispose()`. Wrap only `await axyl.auth.newPkce()` in `try`/`catch`. In the `catch`, throw the error again when it is an `AxylUsageError`. Otherwise show a retry message. Never wrap `startRedirectSignIn()` or the whole button.
- The SDK keeps the sign-in values in `sessionStorage` until the page returns. A return in another tab ends as `Auth_RedirectStateMissing`.

## Verify

- [ ] The sign-in screen checks `detectEnvironment()` and shows the game's own message for an in-app browser. Inside an iframe, `WebAuthPopupBlocked` and `user_canceled` show the game's address, and other codes keep their own message.
- [ ] Inside an iframe, nothing moves the page and no redirect button shows.
- [ ] Outside iframes only, and only for Google, X, Steam and Apple through the relay: the redirect button is offered after a `user_canceled` right after the window opened and when a strict game-page policy is kept, may be offered after any `user_canceled`, and is the only provider button on a cross-origin-isolated page.
- [ ] The redirect button passes a fresh PKCE verifier for Google and X, and for Apple goes through the relay.
- [ ] `completeProviderRedirect()` runs on page load whenever the redirect button exists.
