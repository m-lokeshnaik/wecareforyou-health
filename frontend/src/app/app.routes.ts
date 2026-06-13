import { Routes } from '@angular/router';

import { AdminDashboardComponent } from './components/admin/admin-dashboard.component';
import { DoctorDashboardComponent } from './components/doctor/doctor-dashboard.component';
import { LoginComponent } from './components/login/login.component';
import { PatientDashboardComponent } from './components/patient/patient-dashboard.component';
import { RegisterComponent } from './components/register/register.component';
import { authGuard, guestGuard } from './guards/auth.guard';
import { adminGuard, doctorGuard, patientGuard } from './guards/role.guard';

export const routes: Routes = [
  { path: '', pathMatch: 'full', redirectTo: 'login' },
  { path: 'login', component: LoginComponent, canActivate: [guestGuard] },
  { path: 'register', component: RegisterComponent, canActivate: [guestGuard] },
  {
    path: 'patient/dashboard',
    component: PatientDashboardComponent,
    canActivate: [authGuard, patientGuard],
  },
  {
    path: 'doctor/dashboard',
    component: DoctorDashboardComponent,
    canActivate: [authGuard, doctorGuard],
  },
  {
    path: 'admin/dashboard',
    component: AdminDashboardComponent,
    canActivate: [authGuard, adminGuard],
  },
  { path: '**', redirectTo: 'login' },
];
