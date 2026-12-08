---
name: axyl-js-setup
description: 'Hive Axyl JS SDK setup for a web or HTML5 (H5) browser game: install `@com2usplatform/hiveaxyl` (npm, a pinned script-tag bundle or a release `.tgz`), one `createAxyl` call, the copied recipes and callback page, HTTPS, Content Security Policy, opener policy and portal iframe. Use first for adding, installing or initializing Hive Axyl in a Vite, other bundler or plain HTML game, including Phaser, PixiJS, Cocos Creator web builds and Next.js, for a Hive Axyl login request that names no method, registering modules or a `createAxyl` failure. Not for Unity, including WebGL builds.'
license: Apache-2.0
metadata:
  author: Com2uS Platform Corporation
  sdk-version: 1.0.1
  engine: Browser (H5), JS SDK
---

# Set up Hive Axyl in a browser game

Installs the SDK, creates one client at startup, copies the recipes the game needs and prepares the page.
The Installed SDK and Results sections below apply to every step.
Sign-in, session, payment and module calls have their own `axyl-js-*` skills. For a login request that names no method, set up the client here, then ask which methods the game offers: guest (`axyl-js-guest-login`), username and password (`axyl-js-username-login`), the game's own server (`axyl-js-custom-login`), or Google, X, Steam and Apple (`axyl-js-provider-login`).

**Inputs:** the App ID and Client ID from the Hive Axyl console, whether the game has a build tool, the sign-in methods and whether it sells items.
**App owns:** the startup path, the screens, where the client lives, the page's hosting headers and the console setup.

## Install

| Way               | When                             | How                                                              |
| ----------------- | -------------------------------- | ---------------------------------------------------------------- |
| npm               | The game has a build tool        | `npm install @com2usplatform/hiveaxyl`                           |
| `<script>` bundle | The game has no build tool       | `dist/hiveaxyl-sdk.iife.js` from the jsDelivr `/npm/` path       |
| Release asset     | The npm registry is out of reach | Download the `.tgz` from the GitHub release, `npm install ./<file>.tgz` |

- To reproduce SDK 1.0.1 exactly, such as for a QA run: in a build-tool project that does not list the package yet, install it with `npm install --save-exact @com2usplatform/hiveaxyl@1.0.1`. A `<script>` bundle puts `@1.0.1` in its URL.
- With npm, import `createAxyl` from `@com2usplatform/hiveaxyl` and each module from its own path, such as `@com2usplatform/hiveaxyl/auth`.
- The bundle defines the global `HiveAxylSDK`. It holds `createAxyl` and every module.
- Pin the bundle to an exact version. Never use a range or `latest`.
- Use the `/npm/` path only. A `/gh/` path serves the Git repository, which has no `dist/` folder.
- Set `integrity` to the hash of that exact version and set `crossorigin="anonymous"`.
- Compute the hash from the file in the npm package, not from the CDN. The [Install](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#install) section shows the tag and the `openssl` command.
- Do not install from a Git URL. It has no `dist/` folder, so the package does not work.

## Wire it

1. Choose the modules. The login recipe needs `auth` and `token`. The payment recipe needs `payment`. Add `service`, `mailbox`, `coupon`, `analytics` or `tcb` only when the game calls them. With a bundler, unregistered modules stay out of the bundle. The `<script>` bundle holds every module.
2. Create the client once at startup, in browser code only. With server rendering, such as Next.js, create it in a client component's effect or a module loaded with `ssr: false`. Keep it in a module or closure variable, never on `window` or another global.

   ```ts
   const created = createAxyl({ appId, clientId, modules: { auth: auth(), token: token() } })
   if (created.kind === 'failure') {
     showError(created.error.code) // APP: no HTTPS, or no Web Crypto. Retrying does not help.
     return null
   }
   const axyl = created.client
   axyl.session.on('storagefallback', () => {}) // right after createAxyl, before any await
   ```

3. On a `createAxyl` failure, show an error screen and stop. The game does not go on without a client.
4. Copy the [login recipe](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipes/login.ts) and, for payments, the [payment recipe](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipes/payment.ts) into the game source. They are not in the npm package.
5. Without a build tool, remove the type annotations with the `tsc` command in [Using a recipe](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipes/README.md#using-a-recipe). Load the result with `<script type="module">` and import it with a path that ends in `.js`, such as `./login.js`. A classic `<script>` cannot load it.
6. Create one login flow with `createLogin(axyl, { clientId })` and share it across the game. Use the same `clientId` as `createAxyl`. For payments, create one flow with `createPayment(axyl)`.
7. For provider sign-in, host the [callback page](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/tree/v1.1.0/callback) (`callback.html`, `callback.js`, `callback.css`) on the game origin. With a build tool, put the three files in the folder it serves as they are, such as `public/` in Vite. With the Vite dev server, set `server.port` and `server.strictPort: true`.
8. Show the sign-in screen at start. Read the state with `axyl.session.isSignedIn()` and switch screens on `axyl.session.on('change', ...)`. [`initialization.ts`](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/recipe-examples/initialization.ts) shows the whole start-up as `initAxyl`. Its `APP:` comment says to clear the player's cached data and drop results of calls started for the previous player only on `signedOut`, and its `change` listener does not read `playerId`. Also clear that data and drop results of calls started for the previous player on `signedIn` with a new `playerId`, as step 2 of "Wire it" in `axyl-js-session` says. That step also says how to drop those results.

- `appId` and `clientId` are strings. Pass a numeric App ID from the console as a string, such as `'1001234'`.
- The usage examples in `recipe-examples/` import their screen types and `enterGameUnlessBlocked` from `initialization.ts`. Copy it with them, or replace those imports with the game's own code. Its `initAxyl` registers only `auth` and `token`: add the other modules the game calls there.
- A copied recipe does not receive SDK fixes. When a new release changes a recipe, apply that change to the copy.
- Do not write your own sign-in call order. The recipes hold it.

## Prepare the page

- Serve the game over HTTPS. `localhost` also works. Elsewhere `createAxyl` returns `FailedPrecondition` with `externalCode` `Env_InsecureContext`.
- Allow the Hive Axyl hosts in the Content Security Policy:

  ```text
  connect-src 'self' https://core-api.hiveaxyl.com https://app-api.hiveaxyl.com https://commerce-api.hiveaxyl.com https://data-api.hiveaxyl.com
  ```

- Add `https://sandbox-commerce-api.hiveaxyl.com` only in builds that test payments in the sandbox, never in the release build (`axyl-js-purchase`). For Apple sign-in with Apple JS, add `https://appleid.cdn-apple.com` to `script-src`.
- The callback page loads its own script and style sheet, so `script-src 'self'` and `style-src 'self'` allow it.
- Set the game page's `Cross-Origin-Opener-Policy` to `same-origin-allow-popups` or weaker. A stricter value cuts the link to sign-in and payment windows.
- A page that needs cross-origin isolation, such as a multithreaded WebAssembly build, cannot do this. Follow [When the link to the window is cut](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#when-the-link-to-the-window-is-cut), with the sign-in limits in `axyl-js-provider-login` (Embedded pages: redirect only outside an iframe, Apple only through the relay) and payment recovery in `axyl-js-purchase`.
- A portal `<iframe>` with `sandbox` needs `allow-scripts allow-same-origin allow-popups allow-popups-to-escape-sandbox`. The portal page's own `Cross-Origin-Opener-Policy` must also be `same-origin-allow-popups` or weaker. Give the portal operator the complete tag from [Page security](https://github.com/com2usplatform/hiveaxyl-sdk-js/blob/v1.0.1/README.md#page-security).
- For a game shown inside a portal `<iframe>`, a `frame-ancestors` directive in the game page's Content Security Policy, if present, must allow the portal origin, and the page must not send `X-Frame-Options: DENY` or `SAMEORIGIN`.
- Do not let a service worker handle requests to the Hive Axyl hosts.
- Load the SDK and call `createAxyl` before third-party scripts such as ads, analytics or chat widgets. On a page that a redirect sign-in returns to, load them after `completeProviderRedirect()`.
- Supported browsers: Chrome and Edge 93, Firefox 92, Safari and iOS 15.4, or later. An older browser fails with a `TypeError` or cannot load the bundle, and the SDK shows no message.

## Lifecycle

- One client is enough for most games. Several clients on one page each keep their own session.
- When a development server reloads your code, call `dispose()` on the old client before you create a new one. With Vite, call it from `import.meta.hot?.dispose()` in the module that keeps the client, such as the caller of `initAxyl`.
- `dispose()` sends no `change` event. Code that calls it owns the next screen.
- A module call after `dispose()` fails with `AxylUsageError`: most methods that return a promise reject, and the others, `axyl.auth.newPkce()` included, throw at once. Check `axyl.isDisposed()` in code that can outlive the client.
- A page with two copies of the SDK, such as the bundle and an npm copy, cannot mix their modules. Check `error.name === 'AxylUsageError'` instead of `instanceof`.

## Hand to a person

Report these as the developer's work. The agent cannot do them.

- Register the game as a web app (platform `WEBGL`) in the Hive Axyl console. Pass its App ID and Client ID to `createAxyl`.
- Enter provider settings, such as client secrets, in the console. The game never holds them. See [Prepare the console](https://github.com/com2usplatform/hiveaxyl-sdk-example-js/blob/v1.1.0/INTEGRATION.md#prepare-the-console).
- Register PG products on the same App ID.
- Set the hosting headers: HTTPS, the Content Security Policy and `Cross-Origin-Opener-Policy`.

## Verify

- [ ] The only Hive Axyl package is `@com2usplatform/hiveaxyl`. A `<script>` bundle is pinned to an exact version with `integrity` and `crossorigin="anonymous"`.
- [ ] `createAxyl` runs once, with only the modules the game calls, before third-party scripts.
- [ ] A `createAxyl` failure shows an error, and the game does not go on.
- [ ] On `signedOut` and on `signedIn` with a new `playerId`, the game clears the player's cached data and drops results of calls started for the previous player, as step 2 of "Wire it" in `axyl-js-session` says.
- [ ] The client is in a module or closure variable, not on `window`.
- [ ] The recipes are copied from the example repository. One `createLogin` flow is shared.
- [ ] The page is served over HTTPS or `localhost`, and `connect-src` lists the Hive Axyl hosts.
- [ ] `Cross-Origin-Opener-Policy` is `same-origin-allow-popups` or weaker, or a page that needs cross-origin isolation follows "When the link to the window is cut" within the limits of `axyl-js-provider-login` and `axyl-js-purchase`. A portal that embeds the game uses `same-origin-allow-popups` or weaker. No service worker handles Hive Axyl requests.
- [ ] A development reload disposes the old client first.
- [ ] Source review, type checks and a browser run are reported separately. Console setup is reported as the developer's work.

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
