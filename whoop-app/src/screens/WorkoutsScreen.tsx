import React, { useCallback, useEffect, useState } from 'react';
import { FlatList, RefreshControl, StyleSheet, Text, View } from 'react-native';

import { getWorkouts } from '../api/whoopApi';
import { useAuth } from '../auth/AuthContext';
import { colors } from '../theme';
import type { Workout } from '../types/whoop';
import { formatDate } from '../utils/format';

function WorkoutRow({ workout }: { workout: Workout }) {
  const strain = workout.score?.strain;
  const durationMin = Math.round(
    (new Date(workout.end).getTime() - new Date(workout.start).getTime()) / 60_000,
  );

  return (
    <View style={styles.row}>
      <View style={styles.rowHeader}>
        <Text style={styles.rowDate}>{formatDate(workout.start)}</Text>
        <Text style={styles.rowStrain}>{strain !== undefined ? strain.toFixed(1) : '--'}</Text>
      </View>
      <Text style={styles.rowMeta}>{durationMin} min · sport #{workout.sport_id}</Text>
    </View>
  );
}

export default function WorkoutsScreen() {
  const { getAccessToken } = useAuth();
  const [workouts, setWorkouts] = useState<Workout[]>([]);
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
      setWorkouts(await getWorkouts(token));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load workouts');
    } finally {
      setLoading(false);
    }
  }, [getAccessToken]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <View style={styles.container}>
      <Text style={styles.heading}>Workouts</Text>
      {error && <Text style={styles.error}>{error}</Text>}
      <FlatList
        data={workouts}
        keyExtractor={(item) => String(item.id)}
        renderItem={({ item }) => <WorkoutRow workout={item} />}
        contentContainerStyle={styles.listContent}
        refreshControl={<RefreshControl refreshing={loading} onRefresh={load} tintColor={colors.accent} />}
        ListEmptyComponent={!loading ? <Text style={styles.empty}>No workouts found.</Text> : null}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.background, paddingTop: 60, paddingHorizontal: 20 },
  heading: { color: colors.text, fontSize: 28, fontWeight: '800', marginBottom: 16 },
  listContent: { paddingBottom: 40 },
  row: {
    backgroundColor: colors.surface,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 14,
    padding: 16,
    marginBottom: 10,
  },
  rowHeader: { flexDirection: 'row', justifyContent: 'space-between' },
  rowDate: { color: colors.text, fontSize: 15, fontWeight: '600' },
  rowStrain: { color: colors.accent, fontSize: 15, fontWeight: '700' },
  rowMeta: { color: colors.textMuted, fontSize: 13, marginTop: 6 },
  error: { color: colors.recovery.low, marginBottom: 16 },
  empty: { color: colors.textMuted, textAlign: 'center', marginTop: 40 },
});
