import { TitleCasePipe } from '@angular/common';
import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';

import { AuthService } from '../../services/auth.service';
import { User } from '../../models/user.model';

@Component({
  selector: 'app-navbar',
  imports: [RouterLink, TitleCasePipe],
  templateUrl: './navbar.component.html',
  styleUrl: './navbar.component.scss',
})
export class NavbarComponent {
  private readonly auth = inject(AuthService);

  user: User | null = this.auth.getCurrentUser();

  dashboardLink(): string {
    if (this.user?.role === 'admin') return '/admin/dashboard';
    if (this.user?.role === 'doctor') return '/doctor/dashboard';
    return '/patient/dashboard';
  }

  logout(): void {
    this.auth.logout().subscribe({
      error: () => this.auth.logoutLocal(),
    });
  }
}
