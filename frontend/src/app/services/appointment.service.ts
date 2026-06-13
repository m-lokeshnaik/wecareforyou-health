import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { Appointment, Consultation, MedicalTest, Prescription } from '../models/appointment.model';

@Injectable({ providedIn: 'root' })
export class AppointmentService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  bookAppointment(payload: Record<string, unknown>): Observable<{ appointment: Appointment }> {
    return this.http.post<{ appointment: Appointment }>(`${this.baseUrl}/appointments`, payload);
  }

  getUpcoming(): Observable<{ appointments: Appointment[] }> {
    return this.http.get<{ appointments: Appointment[] }>(`${this.baseUrl}/appointments/upcoming`);
  }

  reschedule(id: number, payload: Record<string, unknown>): Observable<{ appointment: Appointment }> {
    return this.http.put<{ appointment: Appointment }>(
      `${this.baseUrl}/appointments/${id}/reschedule`,
      payload,
    );
  }

  cancel(id: number): Observable<{ appointment: Appointment }> {
    return this.http.put<{ appointment: Appointment }>(
      `${this.baseUrl}/appointments/${id}/cancel`,
      {},
    );
  }

  approve(id: number): Observable<{ appointment: Appointment }> {
    return this.http.put<{ appointment: Appointment }>(
      `${this.baseUrl}/appointments/${id}/approve`,
      {},
    );
  }

  reject(id: number): Observable<{ appointment: Appointment }> {
    return this.http.put<{ appointment: Appointment }>(
      `${this.baseUrl}/appointments/${id}/reject`,
      {},
    );
  }

  getDoctorAppointments(status?: string): Observable<{ appointments: Appointment[] }> {
    const url = status
      ? `${this.baseUrl}/doctor/appointments?status=${status}`
      : `${this.baseUrl}/doctor/appointments`;
    return this.http.get<{ appointments: Appointment[] }>(url);
  }

  getCompletedConsultations(): Observable<{ consultations: Appointment[] }> {
    return this.http.get<{ consultations: Appointment[] }>(`${this.baseUrl}/consultations/completed`);
  }

  createConsultation(payload: Record<string, unknown>): Observable<{ consultation: Consultation }> {
    return this.http.post<{ consultation: Consultation }>(`${this.baseUrl}/consultations`, payload);
  }

  addPrescription(payload: Prescription & { consultation_id: number }): Observable<{ prescription: Prescription }> {
    return this.http.post<{ prescription: Prescription }>(`${this.baseUrl}/prescriptions`, payload);
  }

  addMedicalTest(payload: MedicalTest & { consultation_id: number }): Observable<{ medical_test: MedicalTest }> {
    return this.http.post<{ medical_test: MedicalTest }>(`${this.baseUrl}/medical-tests`, payload);
  }
}
