export type UserRole = 'admin' | 'doctor' | 'patient';

export interface PatientProfile {
  id: number;
  user_id: number;
  full_name: string;
  date_of_birth: string | null;
  gender: string | null;
  mobile_number: string | null;
  medical_history: string | null;
}

export interface DoctorProfile {
  id: number;
  user_id: number;
  full_name: string;
  specialty: string;
  experience_years: number;
  qualification: string | null;
  designation: string | null;
  is_available: boolean;
}

export interface User {
  id: number;
  email: string;
  role: UserRole;
  is_active: boolean;
  created_at?: string;
  profile?: PatientProfile | DoctorProfile;
}

export interface AuthResponse {
  message: string;
  access_token: string;
  token_type: string;
  user: User;
}

export interface ApiMessage {
  message: string;
  errors?: Record<string, string>;
}
