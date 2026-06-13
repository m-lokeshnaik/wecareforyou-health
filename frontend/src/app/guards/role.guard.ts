import { inject } from '@angular/core';
import { CanActivateFn, Router } from '@angular/router';

import { AuthService } from '../services/auth.service';
import { UserRole } from '../models/user.model';

export function roleGuard(...roles: UserRole[]): CanActivateFn {
  return () => {
    const auth = inject(AuthService);
    const router = inject(Router);

    if (!auth.isLoggedIn()) {
      return router.createUrlTree(['/login']);
    }

    const role = auth.getRole();
    if (role && roles.includes(role)) {
      return true;
    }

    if (role) {
      auth.redirectByRole();
    } else {
      router.navigate(['/login']);
    }
    return false;
  };
}

export const adminGuard = roleGuard('admin');
export const doctorGuard = roleGuard('doctor');
export const patientGuard = roleGuard('patient');
