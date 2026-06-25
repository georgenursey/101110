import type { NativeStackNavigationProp } from '@react-navigation/native-stack';
import { useNavigation } from '@react-navigation/native';
import React, { useCallback, useEffect, useState } from 'react';
import {
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';

import { getCycles, getRecoveries, getSleeps } from '../api/whoopApi';
import { useAuth } from '../auth/AuthContext';
import type { RootStackParamList } from '../navigation/RootNavigator';
import { colors } from '../theme';
import type { Cycle, Recovery, Sleep } from '../types/whoop';
import { formatDuration, formatPercent } from '../utils/format';

function recoveryColor(score: number | undefined): string {
  if (score === undefined) return colors.textMuted;
  if (score >= 67) return colors.recovery.high;
  if (score >= 34) return colors.recovery.medium;
  return colors.recovery.low;
}

function MetricCard({ label, value, accent }: { label: string; value: string; accent?: string }) {
  return (
    <View style={styles.card}>
      <Text style={styles.cardLabel}>{label}</Text>
      <Text style={[styles.cardValue, accent ? { color: accent } : null]}>{value}</Text>
    </View>
  );
}

export default function DashboardScreen() {
  const { getAccessToken, logout } = useAuth();
  const navigation = useNavigation<NativeStackNavigationProp<RootStackParamList, 'Dashboard'>>();
  const [recovery, setRecovery] = useState<Recovery | null>(null);
  const [cycle, setCycle] = useState<Cycle | null>(null);
  const [sleep, setSleep] = useState<Sleep | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setError(null);
    const token = await getAccessToken();
    if (!token) {
      setError('Not authenticated');
      setLoading(false);
      return;
    }
    try {
      const [recoveries, cycles, sleeps] = await Promise.all([
        getRecoveries(token, 1),
        getCycles(token, 1),
        getSleeps(token, 1),
      ]);
      setRecovery(recoveries[0] ?? null);
      setCycle(cycles[0] ?? null);
      setSleep(sleeps[0] ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load WHOOP data');
    } finally {
      setLoading(false);
    }
  }, [getAccessToken]);

  useEffect(() => {
    load();
  }, [load]);

  const recoveryScore = recovery?.score?.recovery_score;
  const sleepPerf = sleep?.score?.sleep_performance_percentage;
  const sleepDuration = sleep?.score
    ? sleep.score.stage_summary.total_in_bed_time_milli - sleep.score.stage_summary.total_awake_time_milli
    : undefined;

  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={loading} onRefresh={load} tintColor={colors.accent} />}
    >
      <Text style={styles.heading}>Today</Text>

      {error && <Text style={styles.error}>{error}</Text>}

      <View style={styles.grid}>
        <MetricCard label="Recovery" value={formatPercent(recoveryScore)} accent={recoveryColor(recoveryScore)} />
        <MetricCard label="Strain" value={cycle?.score ? cycle.score.strain.toFixed(1) : '--'} accent={colors.accent} />
        <MetricCard
          label="Sleep Performance"
          value={formatPercent(sleepPerf)}
        />
        <MetricCard
          label="Time Asleep"
          value={sleepDuration !== undefined ? formatDuration(sleepDuration) : '--'}
        />
      </View>

      {recovery?.score && (
        <View style={styles.detailCard}>
          <Text style={styles.detailTitle}>Recovery details</Text>
          <Text style={styles.detailRow}>Resting heart rate: {recovery.score.resting_heart_rate} bpm</Text>
          <Text style={styles.detailRow}>HRV: {recovery.score.hrv_rmssd_milli.toFixed(0)} ms</Text>
        </View>
      )}

      <TouchableOpacity style={styles.workoutsButton} onPress={() => navigation.navigate('Workouts')}>
        <Text style={styles.workoutsText}>View Workouts</Text>
      </TouchableOpacity>

      <TouchableOpacity style={styles.logoutButton} onPress={logout}>
        <Text style={styles.logoutText}>Disconnect WHOOP</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background },
  content: { padding: 20, paddingTop: 60 },
  heading: { color: colors.text, fontSize: 28, fontWeight: '800', marginBottom: 20 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: 12, justifyContent: 'space-between' },
  card: {
    backgroundColor: colors.surface,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 16,
    width: '47%',
    marginBottom: 12,
  },
  cardLabel: { color: colors.textMuted, fontSize: 13, marginBottom: 8 },
  cardValue: { color: colors.text, fontSize: 28, fontWeight: '700' },
  detailCard: {
    backgroundColor: colors.surface,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 16,
    padding: 16,
    marginTop: 8,
  },
  detailTitle: { color: colors.text, fontSize: 16, fontWeight: '700', marginBottom: 10 },
  detailRow: { color: colors.textMuted, fontSize: 14, marginBottom: 4 },
  error: { color: colors.recovery.low, marginBottom: 16 },
  workoutsButton: {
    marginTop: 24,
    backgroundColor: colors.surface,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 30,
    paddingVertical: 14,
    alignItems: 'center',
  },
  workoutsText: { color: colors.text, fontSize: 15, fontWeight: '600' },
  logoutButton: { marginTop: 16, alignItems: 'center', padding: 12 },
  logoutText: { color: colors.textMuted, fontSize: 14 },
});
