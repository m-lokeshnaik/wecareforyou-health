import { HttpClient } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, tap } from 'rxjs';

import { environment } from '../../environments/environment';
import { ApiMessage, AuthResponse, User, UserRole } from '../models/user.model';

const TOKEN_KEY = 'wecare_token';
const USER_KEY = 'wecare_user';

@Injectable({ providedIn: 'root' })
export class AuthService {
  private readonly http = inject(HttpClient);
  private readonly router = inject(Router);
  private readonly baseUrl = environment.apiUrl;

  login(email: string, password: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${this.baseUrl}/auth/login`, { email, password })
      .pipe(tap((response) => this.persistSession(response)));
  }

  register(payload: Record<string, unknown>): Observable<{ message: string; user: User }> {
    return this.http.post<{ message: string; user: User }>(
      `${this.baseUrl}/auth/register`,
      payload,
    );
  }

  logout(): Observable<ApiMessage> {
    return this.http.post<ApiMessage>(`${this.baseUrl}/auth/logout`, {}).pipe(
      tap(() => {
        this.clearSession();
        this.router.navigate(['/login']);
      }),
    );
  }

  logoutLocal(): void {
    this.clearSession();
    this.router.navigate(['/login']);
  }

  getToken(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  }

  getCurrentUser(): User | null {
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) {
      return null;
    }
    try {
      return JSON.parse(raw) as User;
    } catch {
      return null;
    }
  }

  getRole(): UserRole | null {
    return this.getCurrentUser()?.role ?? null;
  }

  isLoggedIn(): boolean {
    return !!this.getToken();
  }

  redirectByRole(): void {
    const role = this.getRole();
    if (role === 'admin') {
      this.router.navigate(['/admin/dashboard']);
    } else if (role === 'doctor') {
      this.router.navigate(['/doctor/dashboard']);
    } else if (role === 'patient') {
      this.router.navigate(['/patient/dashboard']);
    } else {
      this.router.navigate(['/login']);
    }
  }

  refreshProfile(): Observable<{ user: User }> {
    return this.http.get<{ user: User }>(`${this.baseUrl}/auth/me`).pipe(
      tap(({ user }) => {
        localStorage.setItem(USER_KEY, JSON.stringify(user));
      }),
    );
  }

  private persistSession(response: AuthResponse): void {
    localStorage.setItem(TOKEN_KEY, response.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(response.user));
  }

  private clearSession(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }
}
