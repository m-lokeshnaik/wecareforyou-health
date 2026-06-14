import { DatePipe } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';

import { Appointment } from '../../models/appointment.model';
import { AdminService, AdminStats } from '../../services/admin.service';
import { DoctorProfile, PatientProfile } from '../../models/user.model';
import { NavbarComponent } from '../../shared/navbar/navbar.component';

@Component({
  selector: 'app-admin-dashboard',
  imports: [ReactiveFormsModule, NavbarComponent, DatePipe],
  templateUrl: './admin-dashboard.component.html',
  styleUrl: './admin-dashboard.component.scss',
})
export class AdminDashboardComponent implements OnInit {
  private readonly adminService = inject(AdminService);
  private readonly fb = inject(FormBuilder);

  stats: AdminStats | null = null;
  doctors: (DoctorProfile & { email?: string })[] = [];
  patients: (PatientProfile & { email?: string })[] = [];
  appointments: Appointment[] = [];
  message = '';
  errorMessage = '';
  editingDoctorId: number | null = null;
  editingPatientId: number | null = null;

  doctorForm = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: [''],
    full_name: ['', Validators.required],
    specialty: ['', Validators.required],
    experience_years: [0],
    qualification: [''],
    designation: [''],
  });

  patientForm = this.fb.nonNullable.group({
    email: ['', [Validators.required, Validators.email]],
    password: [''],
    full_name: ['', Validators.required],
    mobile_number: [''],
    gender: [''],
    date_of_birth: [''],
  });

  ngOnInit(): void {
    this.loadAll();
  }

  loadAll(): void {
    this.adminService.getDashboard().subscribe({
      next: (res) => (this.stats = res.stats),
      error: () => this.showError('Unable to load dashboard stats.'),
    });
    this.adminService.listDoctors().subscribe({
      next: (res) => (this.doctors = res.doctors),
      error: () => this.showError('Unable to load doctors.'),
    });
    this.adminService.listPatients().subscribe({
      next: (res) => (this.patients = res.patients),
      error: () => this.showError('Unable to load patients.'),
    });
    this.adminService.listAppointments().subscribe({
      next: (res) => (this.appointments = res.appointments),
      error: () => this.showError('Unable to load appointment history.'),
    });
  }

  saveDoctor(): void {
    if (this.doctorForm.invalid) {
      this.doctorForm.markAllAsTouched();
      window.alert('Please enter valid doctor details.');
      return;
    }

    const payload = this.doctorForm.getRawValue();
    const request = this.editingDoctorId
      ? this.adminService.updateDoctor(this.editingDoctorId, payload)
      : this.adminService.addDoctor({ ...payload, password: payload.password || 'Admin@123' });

    request.subscribe({
      next: () => {
        this.message = this.editingDoctorId ? 'Doctor updated.' : 'Doctor added.';
        this.editingDoctorId = null;
        this.doctorForm.reset({ experience_years: 0 });
        this.loadAll();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to save doctor.');
      },
    });
  }

  editDoctor(doctor: DoctorProfile & { email?: string }): void {
    this.editingDoctorId = doctor.id;
    this.doctorForm.patchValue({
      email: doctor.email || '',
      full_name: doctor.full_name,
      specialty: doctor.specialty,
      experience_years: doctor.experience_years,
      qualification: doctor.qualification || '',
      designation: doctor.designation || '',
      password: '',
    });
  }

  deleteDoctor(id: number): void {
    if (!confirm('Delete this doctor?')) return;
    this.adminService.deleteDoctor(id).subscribe({
      next: () => {
        this.message = 'Doctor deleted.';
        this.loadAll();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to delete doctor.');
      },
    });
  }

  savePatient(): void {
    if (this.patientForm.invalid) {
      this.patientForm.markAllAsTouched();
      window.alert('Please enter valid patient details.');
      return;
    }

    const payload = this.patientForm.getRawValue();
    const request = this.editingPatientId
      ? this.adminService.updatePatient(this.editingPatientId, payload)
      : this.adminService.addPatient({ ...payload, password: payload.password || 'Patient@123' });

    request.subscribe({
      next: () => {
        this.message = this.editingPatientId ? 'Patient updated.' : 'Patient added.';
        this.editingPatientId = null;
        this.patientForm.reset();
        this.loadAll();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to save patient.');
      },
    });
  }

  editPatient(patient: PatientProfile & { email?: string }): void {
    this.editingPatientId = patient.id;
    this.patientForm.patchValue({
      email: patient.email || '',
      full_name: patient.full_name,
      mobile_number: patient.mobile_number || '',
      gender: patient.gender || '',
      date_of_birth: patient.date_of_birth || '',
      password: '',
    });
  }

  deletePatient(id: number): void {
    if (!confirm('Delete this patient?')) return;
    this.adminService.deletePatient(id).subscribe({
      next: () => {
        this.message = 'Patient deleted.';
        this.loadAll();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to delete patient.');
      },
    });
  }

  cancelAppointment(id: number): void {
    this.adminService.updateAppointment(id, { status: 'cancelled' }).subscribe({
      next: () => {
        this.message = 'Appointment cancelled.';
        this.loadAll();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to update appointment.');
      },
    });
  }

  private showError(message: string): void {
    this.errorMessage = message;
    window.alert(message);
  }
}
