import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { DoctorProfile } from '../models/user.model';

@Injectable({ providedIn: 'root' })
export class DoctorService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = environment.apiUrl;

  listDoctors(search?: string, availableOnly = false): Observable<{ doctors: DoctorProfile[] }> {
    let params = new HttpParams();
    if (search) {
      params = params.set('q', search);
    }
    if (availableOnly) {
      params = params.set('available', 'true');
    }
    return this.http.get<{ doctors: DoctorProfile[] }>(`${this.baseUrl}/doctors`, { params });
  }

  getAvailability(doctorId: number, date: string): Observable<{ slots: string[] }> {
    const params = new HttpParams().set('date', date);
    return this.http.get<{ slots: string[] }>(
      `${this.baseUrl}/doctors/${doctorId}/availability`,
      { params },
    );
  }

  getDoctor(id: number): Observable<{ doctor: DoctorProfile }> {
    return this.http.get<{ doctor: DoctorProfile }>(`${this.baseUrl}/doctors/${id}`);
  }
}
