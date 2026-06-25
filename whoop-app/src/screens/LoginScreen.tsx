import React from 'react';
import { ActivityIndicator, StyleSheet, Text, TouchableOpacity, View } from 'react-native';

import { useAuth } from '../auth/AuthContext';
import { WHOOP_CLIENT_ID } from '../config/whoopConfig';
import { colors } from '../theme';

export default function LoginScreen() {
  const { login, isAuthenticating, error } = useAuth();

  return (
    <View style={styles.container}>
      <Text style={styles.title}>WHOOP</Text>
      <Text style={styles.subtitle}>Connect your WHOOP account to see recovery, sleep, and strain.</Text>

      {!WHOOP_CLIENT_ID && (
        <Text style={styles.warning}>
          Set EXPO_PUBLIC_WHOOP_CLIENT_ID in .env before logging in. See README.md.
        </Text>
      )}

      <TouchableOpacity
        style={[styles.button, (isAuthenticating || !WHOOP_CLIENT_ID) && styles.buttonDisabled]}
        onPress={login}
        disabled={isAuthenticating || !WHOOP_CLIENT_ID}
      >
        {isAuthenticating ? (
          <ActivityIndicator color={colors.background} />
        ) : (
          <Text style={styles.buttonText}>Connect WHOOP</Text>
        )}
      </TouchableOpacity>

      {error && <Text style={styles.error}>{error}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
    alignItems: 'center',
    justifyContent: 'center',
    padding: 24,
  },
  title: {
    color: colors.accent,
    fontSize: 40,
    fontWeight: '800',
    letterSpacing: 2,
    marginBottom: 12,
  },
  subtitle: {
    color: colors.textMuted,
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 32,
  },
  warning: {
    color: colors.recovery.medium,
    fontSize: 13,
    textAlign: 'center',
    marginBottom: 16,
  },
  button: {
    backgroundColor: colors.accent,
    paddingVertical: 16,
    paddingHorizontal: 32,
    borderRadius: 30,
    minWidth: 220,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    color: colors.background,
    fontSize: 16,
    fontWeight: '700',
  },
  error: {
    color: colors.recovery.low,
    marginTop: 20,
    textAlign: 'center',
  },
});
