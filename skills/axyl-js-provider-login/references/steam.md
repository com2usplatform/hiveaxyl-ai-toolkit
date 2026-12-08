# Steam

Steam signs in through an OpenID 2.0 popup. The Hive Axyl server verifies the signed answer with Steam's Web API.
The recipe holds the call order. This page covers what the game and the developer set up.

```ts
const steam = {
  provider: 'STEAM',
  redirectUri: `${location.origin}/callback.html`,
  fallbackRedirectUri: `${location.origin}/play`,
} satisfies ProviderSignIn
```

Steam takes no client ID, scope or endpoint. Steam needs no redirect URI registration.

## Steam Web API Key

The Hive Axyl server calls Steam with the key in the Hive Axyl console. The developer sets it up. The agent cannot.

- Use a Steamworks Publisher Web API Key. Steam rejects a user Web API Key from the Steam Community registration page.
- With a user Web API Key, every Steam sign-in ends as `businessOutcome` `provider_request_failed`.
- Only a Steamworks partner account can create a Publisher Web API Key. A Steamworks administrator creates it.
- In Steamworks, open Users & Permissions > Manage Groups. Select or create a group, then select Create WebAPI Key. Select the General permission.
- Do not limit the key to IP addresses. The Hive Axyl server's addresses are not published, so a limited key fails every Steam sign-in.
- Treat the key as a secret. Enter it only in the console. Never put it in the game.

See [Steam Web API Key](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#steam-web-api-key).

## Addresses that load without a redirect

After a popup sign-in, Steam returns to `redirectUri`. After a sign-in that moves the whole page, Steam returns to `fallbackRedirectUri`.

- Use the address each page loads at without a redirect, character for character.
- OpenID 2.0 requires the arrival address to match `openid.return_to`.
- If the host redirects the page, for example by removing `.html` or adding a trailing `/`, Steam sign-in fails with `WebAuthCallbackURLParseFailed`. Google and X still work, so this trap shows only on Steam.
- Check the hosting rules for clean URLs and trailing slashes before you choose the two addresses.

## Traps

- `provider_request_failed` often means the console holds a user Web API Key instead of a Publisher Web API Key. Show the player a sign-in error, and report it to the developer as console work. Do not change the game code.
- A redirect button for Steam uses the `steamOpenId` protocol and needs no verifier (see `embedded.md`).
- `completeProviderRedirect()` removes every `openid.*` parameter from the address. Do not use them for anything else on the game page.

## Verify

- [ ] The console holds a Steamworks Publisher Web API Key without an IP limit. No key is in the game source.
- [ ] `redirectUri` and `fallbackRedirectUri` load without a redirect, character for character.
- [ ] `provider_request_failed` is shown as a sign-in error and reported as possible console key work.
