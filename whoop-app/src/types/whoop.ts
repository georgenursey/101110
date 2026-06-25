export interface PaginatedResponse<T> {
  records: T[];
  next_token?: string | null;
}

export interface WhoopProfile {
  user_id: number;
  email: string;
  first_name: string;
  last_name: string;
}

export interface BodyMeasurement {
  height_meter: number;
  weight_kilogram: number;
  max_heart_rate: number;
}

export type CycleScoreState = 'SCORED' | 'PENDING_SCORE' | 'UNSCORABLE';

export interface Cycle {
  id: number;
  user_id: number;
  start: string;
  end: string | null;
  timezone_offset: string;
  score_state: CycleScoreState;
  score?: {
    strain: number;
    kilojoule: number;
    average_heart_rate: number;
    max_heart_rate: number;
  };
}

export interface Recovery {
  cycle_id: number;
  sleep_id: number;
  user_id: number;
  score_state: CycleScoreState;
  score?: {
    user_calibrating: boolean;
    recovery_score: number;
    resting_heart_rate: number;
    hrv_rmssd_milli: number;
    spo2_percentage?: number;
    skin_temp_celsius?: number;
  };
}

export interface SleepStageSummary {
  total_in_bed_time_milli: number;
  total_awake_time_milli: number;
  total_light_sleep_time_milli: number;
  total_slow_wave_sleep_time_milli: number;
  total_rem_sleep_time_milli: number;
  sleep_cycle_count: number;
  disturbance_count: number;
}

export interface Sleep {
  id: number;
  user_id: number;
  start: string;
  end: string;
  nap: boolean;
  score_state: CycleScoreState;
  score?: {
    stage_summary: SleepStageSummary;
    sleep_performance_percentage?: number;
    sleep_efficiency_percentage?: number;
    respiratory_rate?: number;
  };
}

export interface Workout {
  id: number;
  user_id: number;
  start: string;
  end: string;
  sport_id: number;
  score_state: CycleScoreState;
  score?: {
    strain: number;
    average_heart_rate: number;
    max_heart_rate: number;
    kilojoule: number;
    percent_recorded: number;
  };
}
