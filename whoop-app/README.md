# WHOOP App

A React Native (Expo) app that connects to a user's real WHOOP account via
OAuth 2.0 + PKCE and displays recovery, sleep, strain, and workout data from
the [WHOOP API v2](https://developer.whoop.com/api/).

## Features

- Login with WHOOP (OAuth 2.0 Authorization Code + PKCE, no client secret on
  device)
- Secure token storage (`expo-secure-store`), with automatic refresh-token
  exchange
- Dashboard: today's recovery score, strain, sleep performance, time asleep,
  resting heart rate, HRV
- Workouts list with strain per workout

## 1. Register a WHOOP developer app

1. Go to the [WHOOP Developer Dashboard](https://developer.whoop.com) and
   create an app.
2. Add a redirect URI of `whoopapp://redirect` (must match exactly).
3. Copy the generated **Client ID**. The client secret is not needed by this
   app — never put it in mobile client code.
4. Request scopes: `read:recovery read:cycles read:sleep read:workout
   read:profile read:body_measurement offline`.

## 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env`:

```
EXPO_PUBLIC_WHOOP_CLIENT_ID=<your client id>
EXPO_PUBLIC_WHOOP_REDIRECT_URI=whoopapp://redirect
```

Expo inlines any `EXPO_PUBLIC_`-prefixed variable into the JS bundle, so no
extra config is required.

## 3. Run the app

```bash
npm install
npm run ios      # or npm run android
```

OAuth redirects via custom URL scheme (`whoopapp://redirect`) require a
native build context (development client or standalone build) — the
in-browser Expo Go web preview cannot complete the redirect back into the
app. Use `npx expo run:ios` / `npx expo run:android`, or build a dev client
with EAS, to test the full login flow on a device/simulator.

## Project structure

```
src/
  api/whoopApi.ts        WHOOP v2 endpoint calls (profile, cycles, recovery, sleep, workouts)
  api/whoopClient.ts      fetch wrapper + pagination handling
  auth/AuthContext.tsx    PKCE login, token storage, refresh
  config/whoopConfig.ts   OAuth endpoints, scopes, client id/redirect uri
  navigation/             stack navigator (Login -> Dashboard -> Workouts)
  screens/                LoginScreen, DashboardScreen, WorkoutsScreen
  types/whoop.ts          WHOOP API response types
```
