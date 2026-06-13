import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { Appointment } from '../models/appointment.model';
import { DoctorProfile, PatientProfile } from '../models/user.model';

export interface AdminStats {
  users: number;
  patients: number;
  doctors: number;
  appointments: number;
  pending_appointments: number;
}

@Injectable({ providedIn: 'root' })
export class AdminService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  getDashboard(): Observable<{ stats: AdminStats; user: unknown }> {
    return this.http.get<{ stats: AdminStats; user: unknown }>(`${this.baseUrl}/admin/dashboard`);
  }

  listDoctors(): Observable<{ doctors: (DoctorProfile & { email?: string })[] }> {
    return this.http.get<{ doctors: (DoctorProfile & { email?: string })[] }>(
      `${this.baseUrl}/admin/doctors`,
    );
  }

  listPatients(): Observable<{ patients: (PatientProfile & { email?: string })[] }> {
    return this.http.get<{ patients: (PatientProfile & { email?: string })[] }>(
      `${this.baseUrl}/admin/patients`,
    );
  }

  listAppointments(status?: string): Observable<{ appointments: Appointment[] }> {
    const url = status
      ? `${this.baseUrl}/admin/appointments?status=${status}`
      : `${this.baseUrl}/admin/appointments`;
    return this.http.get<{ appointments: Appointment[] }>(url);
  }

  updateAppointment(id: number, payload: Record<string, unknown>): Observable<{ appointment: Appointment }> {
    return this.http.put<{ appointment: Appointment }>(
      `${this.baseUrl}/admin/appointments/${id}`,
      payload,
    );
  }

  addDoctor(payload: Record<string, unknown>): Observable<{ doctor: DoctorProfile }> {
    return this.http.post<{ doctor: DoctorProfile }>(`${this.baseUrl}/admin/doctors`, payload);
  }

  updateDoctor(id: number, payload: Record<string, unknown>): Observable<{ doctor: DoctorProfile }> {
    return this.http.put<{ doctor: DoctorProfile }>(`${this.baseUrl}/admin/doctors/${id}`, payload);
  }

  deleteDoctor(id: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.baseUrl}/admin/doctors/${id}`);
  }

  addPatient(payload: Record<string, unknown>): Observable<{ patient: PatientProfile }> {
    return this.http.post<{ patient: PatientProfile }>(`${this.baseUrl}/admin/patients`, payload);
  }

  updatePatient(id: number, payload: Record<string, unknown>): Observable<{ patient: PatientProfile }> {
    return this.http.put<{ patient: PatientProfile }>(`${this.baseUrl}/admin/patients/${id}`, payload);
  }

  deletePatient(id: number): Observable<{ message: string }> {
    return this.http.delete<{ message: string }>(`${this.baseUrl}/admin/patients/${id}`);
  }
}
