import { Component, inject, signal } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';

import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-register',
  imports: [ReactiveFormsModule, RouterLink],
  templateUrl: './register.component.html',
  styleUrl: './register.component.scss',
})
export class RegisterComponent {
  private readonly auth = inject(AuthService);
  private readonly router = inject(Router);
  private readonly fb = inject(FormBuilder);

  loading = false;
  errorMessage = '';
  fieldErrors: Record<string, string> = {};
  passwordStrength = signal('');

  form = this.fb.nonNullable.group(
    {
      full_name: ['', Validators.required],
      email: ['', [Validators.required, Validators.email]],
      password: ['', [Validators.required, Validators.minLength(8)]],
      confirm_password: ['', Validators.required],
      role: ['patient' as 'patient' | 'doctor', Validators.required],
      mobile_number: [''],
      gender: [''],
      specialty: [''],
      experience_years: [0],
      qualification: [''],
      designation: [''],
    },
    {
      validators: (group) =>
        group.get('password')?.value === group.get('confirm_password')?.value
          ? null
          : { passwordMismatch: true },
    },
  );

  constructor() {
    this.form.controls.password.valueChanges.subscribe((value) => {
      this.passwordStrength.set(this.calculateStrength(value));
    });
  }

  get isDoctor(): boolean {
    return this.form.controls.role.value === 'doctor';
  }

  strengthClass(): string {
    const strength = this.passwordStrength();
    if (strength === 'Strong') return 'bg-success';
    if (strength === 'Medium') return 'bg-warning';
    return 'bg-danger';
  }

  strengthWidth(): string {
    const strength = this.passwordStrength();
    if (strength === 'Strong') return '100%';
    if (strength === 'Medium') return '66%';
    if (strength === 'Weak') return '33%';
    return '0%';
  }

  submit(): void {
    if (this.form.invalid) {
      this.form.markAllAsTouched();
      window.alert('Please enter valid registration details.');
      return;
    }

    this.loading = true;
    this.errorMessage = '';
    this.fieldErrors = {};

    const raw = this.form.getRawValue();
    const payload: Record<string, unknown> = {
      full_name: raw.full_name,
      email: raw.email,
      password: raw.password,
      role: raw.role,
      mobile_number: raw.mobile_number || undefined,
      gender: raw.gender || undefined,
    };

    if (raw.role === 'doctor') {
      payload['specialty'] = raw.specialty;
      payload['experience_years'] = raw.experience_years;
      payload['qualification'] = raw.qualification || undefined;
      payload['designation'] = raw.designation || undefined;
    }

    this.auth.register(payload).subscribe({
      next: () => {
        this.loading = false;
        this.router.navigate(['/login'], {
          queryParams: { registered: '1' },
        });
      },
      error: (err: HttpErrorResponse) => {
        this.loading = false;
        this.errorMessage = err.error?.message || 'Registration failed. Please try again.';
        this.fieldErrors = err.error?.errors || {};
        window.alert(this.errorMessage);
      },
    });
  }

  private calculateStrength(password: string): string {
    if (!password) return '';
    let score = 0;
    if (password.length >= 8) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;
    if (score >= 4) return 'Strong';
    if (score >= 2) return 'Medium';
    return 'Weak';
  }
}
