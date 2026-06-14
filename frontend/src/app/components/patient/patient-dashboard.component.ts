import { DatePipe } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import {
  AbstractControl,
  FormBuilder,
  FormsModule,
  ReactiveFormsModule,
  ValidationErrors,
  ValidatorFn,
  Validators,
} from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';

import { Appointment } from '../../models/appointment.model';
import { DoctorProfile } from '../../models/user.model';
import { AppointmentService } from '../../services/appointment.service';
import { DoctorService } from '../../services/doctor.service';
import { NavbarComponent } from '../../shared/navbar/navbar.component';

interface VisitNatureOption {
  value: string;
  label: string;
}

function formatDate(value: Date): string {
  const year = value.getFullYear();
  const month = `${value.getMonth() + 1}`.padStart(2, '0');
  const day = `${value.getDate()}`.padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function addYears(value: Date, years: number): Date {
  const copy = new Date(value);
  copy.setFullYear(copy.getFullYear() + years);
  return copy;
}

function dateRangeValidator(min: string, max: string): ValidatorFn {
  return (control: AbstractControl): ValidationErrors | null => {
    const value = control.value as string;
    if (!value) return null;
    if (value < min || value > max) {
      return { dateRange: true };
    }
    return null;
  };
}

@Component({
  selector: 'app-patient-dashboard',
  imports: [ReactiveFormsModule, FormsModule, NavbarComponent, DatePipe],
  templateUrl: './patient-dashboard.component.html',
  styleUrl: './patient-dashboard.component.scss',
})
export class PatientDashboardComponent implements OnInit {
  private readonly appointmentService = inject(AppointmentService);
  private readonly doctorService = inject(DoctorService);
  private readonly fb = inject(FormBuilder);

  doctors: DoctorProfile[] = [];
  upcoming: Appointment[] = [];
  completed: Appointment[] = [];
  message = '';
  errorMessage = '';
  loading = false;
  rescheduleId: number | null = null;
  showBookingForm = false;

  searchDoctor = '';
  availableTimes: string[] = [];
  readonly today = formatDate(new Date());
  readonly minDateOfBirth = formatDate(addYears(new Date(), -100));
  readonly maxDateOfBirth = this.today;
  readonly minAppointmentDate = this.today;
  readonly visitNatures: VisitNatureOption[] = [
    { value: 'general_checkup', label: 'General check-up' },
    { value: 'follow_up', label: 'Follow-up' },
    { value: 'consultation', label: 'Consultation' },
    { value: 'routine_checkup', label: 'Routine check-up' },
    { value: 'emergency', label: 'Emergency' },
    { value: 'other', label: 'Other' },
  ];

  bookForm = this.fb.nonNullable.group({
    doctor_id: ['', Validators.required],
    full_name: ['', Validators.required],
    date_of_birth: ['', dateRangeValidator(this.minDateOfBirth, this.maxDateOfBirth)],
    gender: [''],
    mobile_number: ['', Validators.required],
    symptoms: ['', Validators.required],
    visit_nature: ['', Validators.required],
    appointment_date: ['', [Validators.required, dateRangeValidator(this.minAppointmentDate, '9999-12-31')]],
    appointment_time: ['', Validators.required],
  });

  rescheduleForm = this.fb.nonNullable.group({
    appointment_date: ['', Validators.required],
    appointment_time: ['', Validators.required],
  });

  ngOnInit(): void {
    this.loadDoctors();
    this.loadAppointments();
    this.bookForm.controls.doctor_id.valueChanges.subscribe(() => this.loadAvailableTimes());
    this.bookForm.controls.appointment_date.valueChanges.subscribe(() => this.loadAvailableTimes());
  }

  loadDoctors(): void {
    this.doctorService.listDoctors(this.searchDoctor || undefined, true).subscribe({
      next: (res) => (this.doctors = res.doctors),
      error: () => this.showError('Unable to load doctors.'),
    });
  }

  loadAvailableTimes(): void {
    const doctorId = Number(this.bookForm.controls.doctor_id.value);
    const date = this.bookForm.controls.appointment_date.value;
    this.availableTimes = [];
    this.bookForm.controls.appointment_time.setValue('', { emitEvent: false });
    if (!doctorId || !date || this.bookForm.controls.appointment_date.invalid) {
      return;
    }

    this.doctorService.getAvailability(doctorId, date).subscribe({
      next: (res) => (this.availableTimes = res.slots),
      error: () => this.showError('Unable to load doctor availability.'),
    });
  }

  loadAppointments(): void {
    this.appointmentService.getUpcoming().subscribe({
      next: (res) => (this.upcoming = res.appointments),
      error: () => this.showError('Unable to load upcoming appointments.'),
    });
    this.appointmentService.getCompletedConsultations().subscribe({
      next: (res) => (this.completed = res.consultations),
      error: () => this.showError('Unable to load appointment history.'),
    });
  }

  bookAppointment(): void {
    if (this.bookForm.invalid) {
      this.bookForm.markAllAsTouched();
      window.alert('Please enter valid appointment details.');
      return;
    }

    this.loading = true;
    this.errorMessage = '';
    this.message = '';

    this.appointmentService.bookAppointment(this.bookForm.getRawValue()).subscribe({
      next: () => {
        this.loading = false;
        this.message = 'Appointment request submitted successfully.';
        this.bookForm.reset();
        this.availableTimes = [];
        this.showBookingForm = false;
        this.loadAppointments();
      },
      error: (err: HttpErrorResponse) => {
        this.loading = false;
        this.showError(err.error?.message || 'Unable to book appointment.');
      },
    });
  }

  startReschedule(appointment: Appointment): void {
    if (this.isChangeLocked(appointment)) {
      window.alert('Appointments cannot be changed within 1 hour of the scheduled time.');
      return;
    }
    this.rescheduleId = appointment.id;
    this.rescheduleForm.patchValue({
      appointment_date: appointment.appointment_date,
      appointment_time: appointment.appointment_time.slice(0, 5),
    });
  }

  submitReschedule(): void {
    if (!this.rescheduleId || this.rescheduleForm.invalid) {
      window.alert('Please enter valid reschedule details.');
      return;
    }

    this.appointmentService
      .reschedule(this.rescheduleId, this.rescheduleForm.getRawValue())
      .subscribe({
        next: () => {
          this.message = 'Appointment rescheduled successfully.';
          this.rescheduleId = null;
          this.loadAppointments();
        },
        error: (err: HttpErrorResponse) => {
          this.showError(err.error?.message || 'Unable to reschedule.');
        },
      });
  }

  cancelAppointment(id: number): void {
    this.appointmentService.cancel(id).subscribe({
      next: () => {
        this.message = 'Appointment cancelled.';
        this.loadAppointments();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to cancel appointment.');
      },
    });
  }

  statusBadge(status: string): string {
    const map: Record<string, string> = {
      pending: 'warning',
      confirmed: 'success',
      completed: 'secondary',
      cancelled: 'dark',
      rejected: 'danger',
    };
    return map[status] || 'secondary';
  }

  visitNatureLabel(value: string | null): string {
    return this.visitNatures.find((item) => item.value === value)?.label || value || '—';
  }

  openBookingForm(): void {
    this.showBookingForm = true;
    this.message = '';
    this.errorMessage = '';
  }

  isChangeLocked(appointment: Appointment): boolean {
    const scheduledAt = new Date(`${appointment.appointment_date}T${appointment.appointment_time}`);
    return scheduledAt.getTime() - Date.now() <= 60 * 60 * 1000;
  }

  private showError(message: string): void {
    this.errorMessage = message;
    window.alert(message);
  }
}
