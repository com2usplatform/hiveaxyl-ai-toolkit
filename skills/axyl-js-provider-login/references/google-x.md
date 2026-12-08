# Google and X

Both sign in through an OAuth popup with PKCE. The Hive Axyl server exchanges the code with the provider.
The recipe holds the call order. This page covers what the game and the developer set up.

## Provider setup

| Provider | At the provider                                                                                  | Scope                   | Authorization endpoint                         |
| -------- | ------------------------------------------------------------------------------------------------ | ----------------------- | ---------------------------------------------- |
| Google   | A "Web application" OAuth client                                                                 | `openid`                | `https://accounts.google.com/o/oauth2/v2/auth` |
| X        | An OAuth 2.0 app of the Web App type, a confidential client with a client secret                 | `users.read tweet.read` | `https://x.com/i/oauth2/authorize`             |

- Google needs `openid` to return an ID token. X needs `users.read tweet.read` to read the user.
- Enter each provider's settings, such as the client secret, in the Hive Axyl console. The game never holds the secret.
- `clientId` is the client ID from that OAuth client. It is not the Hive Axyl client ID.
- `authorizeEndpoint` must be an `https:` URL. The recipe holds no provider endpoints of its own.

```ts
const google = {
  provider: 'GOOGLE',
  authorizeEndpoint: 'https://accounts.google.com/o/oauth2/v2/auth',
  clientId: 'YOUR_GOOGLE_WEB_CLIENT_ID', // from your Google "Web application" OAuth client
  scope: 'openid',
  redirectUri: `${location.origin}/callback.html`,
  fallbackRedirectUri: `${location.origin}/play`,
} satisfies ProviderSignIn
```

## Redirect URIs

Register two redirect URIs with Google and with X, character for character:

- The callback page, such as `https://game.example.com/callback.html`. Pass it as `redirectUri`.
- The game page, such as `https://game.example.com/play`. Pass it as `fallbackRedirectUri`. The recipe returns there when it moves the whole page. Use the game's real page path: for a game at the site root, that is `https://game.example.com/`, with its trailing `/`.

- Keep both URLs the same across builds and releases. Do not put a build or version ID in their paths.
- The provider rejects a redirect URI it does not know. Register a new URL before you use it.
- Both must be on the game page origin. A wrong `redirectUri` fails with `InvalidArgument` after the window opens, and the window closes. A wrong `fallbackRedirectUri` fails only when the popup is blocked and the page would move. Test that path.
- With the Vite dev server, set `server.port` and `server.strictPort: true`. Otherwise Vite moves to the next free port, and the provider rejects the redirect URI.

## Traps

- Google refuses sign-in in many in-app browsers. Check `detectEnvironment()` before you start a Google sign-in (see `embedded.md`).
- A provider page can send its own `Cross-Origin-Opener-Policy`. A sign-in that ends as `user_canceled` right after the window opened may have lost its link to the window (see `embedded.md`).
- A redirect button for Google or X needs a fresh PKCE pair from `axyl.auth.newPkce()` (see `embedded.md`).
- Extra parameters that a provider adds to the game page address, such as Google's `scope` or `authuser`, can stay after `completeProviderRedirect()`.

## Verify

- [ ] Both redirect URIs are registered with each provider, character for character, and are the same in every build.
- [ ] `scope` is `openid` for Google and `users.read tweet.read` for X.
- [ ] `clientId` is the provider's client ID. The client secret is only in the Hive Axyl console.
