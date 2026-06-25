import * as AuthSession from 'expo-auth-session';
import * as SecureStore from 'expo-secure-store';
import * as WebBrowser from 'expo-web-browser';
import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react';

import {
  WHOOP_CLIENT_ID,
  WHOOP_DISCOVERY,
  WHOOP_REDIRECT_URI,
  WHOOP_SCOPES,
} from '../config/whoopConfig';

WebBrowser.maybeCompleteAuthSession();

const TOKEN_STORE_KEY = 'whoop.tokens';

interface StoredTokens {
  accessToken: string;
  refreshToken?: string;
  expiresAt: number; // epoch millis
}

interface AuthContextValue {
  isReady: boolean;
  isAuthenticated: boolean;
  isAuthenticating: boolean;
  error: string | null;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  getAccessToken: () => Promise<string | null>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

async function readTokens(): Promise<StoredTokens | null> {
  const raw = await SecureStore.getItemAsync(TOKEN_STORE_KEY);
  return raw ? (JSON.parse(raw) as StoredTokens) : null;
}

async function writeTokens(tokens: StoredTokens | null): Promise<void> {
  if (!tokens) {
    await SecureStore.deleteItemAsync(TOKEN_STORE_KEY);
    return;
  }
  await SecureStore.setItemAsync(TOKEN_STORE_KEY, JSON.stringify(tokens));
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [isReady, setIsReady] = useState(false);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const tokensRef = useRef<StoredTokens | null>(null);

  const [request, response, promptAsync] = AuthSession.useAuthRequest(
    {
      clientId: WHOOP_CLIENT_ID,
      scopes: WHOOP_SCOPES,
      redirectUri: WHOOP_REDIRECT_URI,
      responseType: AuthSession.ResponseType.Code,
      usePKCE: true,
    },
    WHOOP_DISCOVERY,
  );

  useEffect(() => {
    readTokens().then((tokens) => {
      tokensRef.current = tokens;
      setIsAuthenticated(!!tokens);
      setIsReady(true);
    });
  }, []);

  useEffect(() => {
    if (!response) return;
    if (response.type === 'success') {
      setIsAuthenticating(true);
      AuthSession.exchangeCodeAsync(
        {
          clientId: WHOOP_CLIENT_ID,
          code: response.params.code,
          redirectUri: WHOOP_REDIRECT_URI,
          extraParams: { code_verifier: request?.codeVerifier ?? '' },
        },
        WHOOP_DISCOVERY,
      )
        .then(async (result) => {
          const tokens: StoredTokens = {
            accessToken: result.accessToken,
            refreshToken: result.refreshToken,
            expiresAt: Date.now() + (result.expiresIn ?? 3600) * 1000,
          };
          await writeTokens(tokens);
          tokensRef.current = tokens;
          setIsAuthenticated(true);
          setError(null);
        })
        .catch((err) => setError(err.message ?? 'Token exchange failed'))
        .finally(() => setIsAuthenticating(false));
    } else if (response.type === 'error') {
      setError(response.error?.message ?? 'Authorization failed');
      setIsAuthenticating(false);
    } else if (response.type === 'cancel' || response.type === 'dismiss') {
      setIsAuthenticating(false);
    }
  }, [response, request]);

  const login = useCallback(async () => {
    setError(null);
    setIsAuthenticating(true);
    try {
      await promptAsync();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Login failed');
      setIsAuthenticating(false);
    }
  }, [promptAsync]);

  const logout = useCallback(async () => {
    await writeTokens(null);
    tokensRef.current = null;
    setIsAuthenticated(false);
  }, []);

  const getAccessToken = useCallback(async (): Promise<string | null> => {
    const tokens = tokensRef.current ?? (await readTokens());
    if (!tokens) return null;

    const isExpiringSoon = tokens.expiresAt - Date.now() < 60_000;
    if (!isExpiringSoon) return tokens.accessToken;
    if (!tokens.refreshToken) return tokens.accessToken;

    try {
      const refreshed = await AuthSession.refreshAsync(
        { clientId: WHOOP_CLIENT_ID, refreshToken: tokens.refreshToken },
        WHOOP_DISCOVERY,
      );
      const next: StoredTokens = {
        accessToken: refreshed.accessToken,
        refreshToken: refreshed.refreshToken ?? tokens.refreshToken,
        expiresAt: Date.now() + (refreshed.expiresIn ?? 3600) * 1000,
      };
      await writeTokens(next);
      tokensRef.current = next;
      return next.accessToken;
    } catch (err) {
      await writeTokens(null);
      tokensRef.current = null;
      setIsAuthenticated(false);
      return null;
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ isReady, isAuthenticated, isAuthenticating, error, login, logout, getAccessToken }),
    [isReady, isAuthenticated, isAuthenticating, error, login, logout, getAccessToken],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within an AuthProvider');
  return ctx;
}
