import { DatePipe } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { FormArray, FormBuilder, FormsModule, ReactiveFormsModule, Validators } from '@angular/forms';
import { HttpErrorResponse } from '@angular/common/http';

import { Appointment } from '../../models/appointment.model';
import { AppointmentService } from '../../services/appointment.service';
import { NavbarComponent } from '../../shared/navbar/navbar.component';

@Component({
  selector: 'app-doctor-dashboard',
  imports: [ReactiveFormsModule, FormsModule, NavbarComponent, DatePipe],
  templateUrl: './doctor-dashboard.component.html',
  styleUrl: './doctor-dashboard.component.scss',
})
export class DoctorDashboardComponent implements OnInit {
  private readonly appointmentService = inject(AppointmentService);
  private readonly fb = inject(FormBuilder);

  appointments: Appointment[] = [];
  selectedAppointment: Appointment | null = null;
  message = '';
  errorMessage = '';
  readonly visitNatureLabels: Record<string, string> = {
    general_checkup: 'General check-up',
    follow_up: 'Follow-up',
    consultation: 'Consultation',
    routine_checkup: 'Routine check-up',
    emergency: 'Emergency',
    other: 'Other',
  };
  readonly medicineNames = [
    'Acetaminophen',
    'Amlodipine',
    'Amoxicillin',
    'Aspirin',
    'Atorvastatin',
    'Azithromycin',
    'Cefixime',
    'Cetirizine',
    'Ciprofloxacin',
    'Clopidogrel',
    'Diclofenac',
    'Dolo 650',
    'Domperidone',
    'Doxycycline',
    'Ecosprin',
    'Fexofenadine',
    'Ibuprofen',
    'Losartan',
    'Levocetirizine',
    'Metformin',
    'Montelukast',
    'Naproxen',
    'Omeprazole',
    'Pantoprazole',
    'Paracetamol',
    'Prednisolone',
    'Ranitidine',
    'Salbutamol',
    'Vitamin D3',
    'Zincovit',
  ];
  filteredMedicineNames = this.medicineNames;
  medicineSearch = '';

  consultationForm = this.fb.nonNullable.group({
    current_symptoms: ['', Validators.required],
    physical_examination: ['', Validators.required],
    treatment_plan: ['', Validators.required],
    diagnosis: ['', Validators.required],
    medicines: this.fb.array([this.createMedicineGroup()]),
    test_name: [''],
  });

  get medicines(): FormArray {
    return this.consultationForm.controls.medicines;
  }

  ngOnInit(): void {
    this.loadAppointments();
  }

  loadAppointments(): void {
    this.appointmentService.getDoctorAppointments().subscribe({
      next: (res) => (this.appointments = res.appointments),
      error: () => this.showError('Unable to load appointments.'),
    });
  }

  upcoming(): Appointment[] {
    return this.appointments.filter((a) => ['pending', 'confirmed'].includes(a.status));
  }

  completed(): Appointment[] {
    return this.appointments.filter((a) => a.status === 'completed');
  }

  approve(id: number): void {
    this.appointmentService.approve(id).subscribe({
      next: () => {
        this.message = 'Appointment approved.';
        this.loadAppointments();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to approve.');
      },
    });
  }

  reject(id: number): void {
    this.appointmentService.reject(id).subscribe({
      next: () => {
        this.message = 'Appointment rejected.';
        this.loadAppointments();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to reject.');
      },
    });
  }

  startConsultation(appointment: Appointment): void {
    this.selectedAppointment = appointment;
    this.consultationForm.patchValue({
      current_symptoms: appointment.symptoms || '',
    });
    this.resetMedicines();
  }

  submitConsultation(): void {
    if (!this.selectedAppointment || this.consultationForm.invalid) {
      this.consultationForm.markAllAsTouched();
      window.alert('Please enter valid consultation details.');
      return;
    }

    const form = this.consultationForm.getRawValue();
    const prescriptions = form.medicines
      .filter((medicine) => medicine.medicine_name.trim())
      .map((medicine) => ({
        medicine_name: medicine.medicine_name.trim(),
        dosage: medicine.dosage || '0-0-1',
        timing: medicine.timing,
      }));

    const payload: Record<string, unknown> = {
      appointment_id: this.selectedAppointment.id,
      current_symptoms: form.current_symptoms,
      physical_examination: form.physical_examination,
      treatment_plan: form.treatment_plan,
      diagnosis: form.diagnosis,
      prescriptions,
    };

    if (form.test_name) {
      payload['medical_tests'] = [{ test_name: form.test_name }];
    }

    this.appointmentService.createConsultation(payload).subscribe({
      next: () => {
        this.message = 'Consultation recorded successfully.';
        this.selectedAppointment = null;
        this.consultationForm.reset();
        this.resetMedicines();
        this.loadAppointments();
      },
      error: (err: HttpErrorResponse) => {
        this.showError(err.error?.message || 'Unable to save consultation.');
      },
    });
  }

  visitNatureLabel(value: string | null): string {
    return value ? this.visitNatureLabels[value] || value : '—';
  }

  addMedicine(): void {
    this.medicines.push(this.createMedicineGroup());
  }

  removeMedicine(index: number): void {
    if (this.medicines.length > 1) {
      this.medicines.removeAt(index);
    }
  }

  searchMedicines(): void {
    const term = this.medicineSearch.trim().toLowerCase();
    this.filteredMedicineNames = term
      ? this.medicineNames.filter((name) => name.toLowerCase().includes(term))
      : this.medicineNames;
  }

  private createMedicineGroup() {
    return this.fb.nonNullable.group({
      medicine_name: ['', Validators.required],
      dosage: ['0-0-1'],
      timing: ['AF' as 'AF' | 'BF'],
    });
  }

  private resetMedicines(): void {
    this.medicines.clear();
    this.addMedicine();
  }

  private showError(message: string): void {
    this.errorMessage = message;
    window.alert(message);
  }
}
