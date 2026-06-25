import { fetchCollection, fetchResource } from './whoopClient';
import type {
  BodyMeasurement,
  Cycle,
  Recovery,
  Sleep,
  WhoopProfile,
  Workout,
} from '../types/whoop';

export function getProfile(accessToken: string): Promise<WhoopProfile> {
  return fetchResource<WhoopProfile>('/v2/user/profile/basic', accessToken);
}

export function getBodyMeasurement(accessToken: string): Promise<BodyMeasurement> {
  return fetchResource<BodyMeasurement>('/v2/user/measurement/body', accessToken);
}

export function getCycles(accessToken: string, limit = 7): Promise<Cycle[]> {
  return fetchCollection<Cycle>('/v2/cycle', accessToken, { limit });
}

export function getRecoveries(accessToken: string, limit = 7): Promise<Recovery[]> {
  return fetchCollection<Recovery>('/v2/recovery', accessToken, { limit });
}

export function getSleeps(accessToken: string, limit = 7): Promise<Sleep[]> {
  return fetchCollection<Sleep>('/v2/activity/sleep', accessToken, { limit });
}

export function getWorkouts(accessToken: string, limit = 20): Promise<Workout[]> {
  return fetchCollection<Workout>('/v2/activity/workout', accessToken, { limit });
}
