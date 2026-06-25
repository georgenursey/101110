import * as AuthSession from 'expo-auth-session';

export const WHOOP_API_BASE = 'https://api.prod.whoop.com/developer';

export const WHOOP_DISCOVERY: AuthSession.DiscoveryDocument = {
  authorizationEndpoint: 'https://api.prod.whoop.com/oauth/oauth2/auth',
  tokenEndpoint: 'https://api.prod.whoop.com/oauth/oauth2/token',
};

// WHOOP scopes: https://developer.whoop.com/docs/developing/oauth
// `offline` is required to receive a refresh_token.
export const WHOOP_SCOPES = [
  'read:recovery',
  'read:cycles',
  'read:sleep',
  'read:workout',
  'read:profile',
  'read:body_measurement',
  'offline',
];

export const WHOOP_CLIENT_ID = process.env.EXPO_PUBLIC_WHOOP_CLIENT_ID ?? '';

// Custom scheme deep link back into the app, e.g. whoopapp://redirect.
// Must exactly match a redirect URI registered on your WHOOP developer app.
export const WHOOP_REDIRECT_URI =
  process.env.EXPO_PUBLIC_WHOOP_REDIRECT_URI ??
  AuthSession.makeRedirectUri({ scheme: 'whoopapp', path: 'redirect' });
