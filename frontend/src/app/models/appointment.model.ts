export interface Appointment {
  id: number;
  patient_id: number;
  doctor_id: number;
  appointment_date: string;
  appointment_time: string;
  symptoms: string | null;
  visit_nature: string | null;
  status: 'pending' | 'confirmed' | 'completed' | 'cancelled' | 'rejected';
  patient_name?: string;
  patient_mobile?: string;
  doctor_name?: string;
  doctor_specialty?: string;
  diagnosis?: string | null;
  prescriptions?: Prescription[];
  medical_tests?: MedicalTest[];
  consultation?: Consultation;
}

export interface Consultation {
  id: number;
  appointment_id: number;
  current_symptoms: string | null;
  physical_examination: string | null;
  treatment_plan: string | null;
  diagnosis: string | null;
  prescriptions?: Prescription[];
  medical_tests?: MedicalTest[];
}

export interface Prescription {
  id?: number;
  consultation_id?: number;
  medicine_name: string;
  dosage: string;
  timing: 'AF' | 'BF';
  duration_days?: number | null;
  notes?: string | null;
}

export interface MedicalTest {
  id?: number;
  consultation_id?: number;
  test_name: string;
  status?: string;
  notes?: string | null;
  result?: string | null;
}
