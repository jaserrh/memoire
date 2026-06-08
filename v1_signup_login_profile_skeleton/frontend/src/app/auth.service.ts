import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Router } from '@angular/router';
import { Observable, BehaviorSubject } from 'rxjs';
import { tap } from 'rxjs/operators';
import { environment } from '../environments/environment';


@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private baseUrl = environment.apiUrl;

  private loggedInSubject: BehaviorSubject<boolean>;
  public loggedIn$: Observable<boolean>;

  constructor(private http: HttpClient, private router: Router) {
    this.loggedInSubject = new BehaviorSubject<boolean>(this.isLoggedIn());
    this.loggedIn$ = this.loggedInSubject.asObservable();
  }

  private isLoggedIn(): boolean {
    return !!localStorage.getItem('token');
  }

  private getHeaders(): HttpHeaders {
    const token = this.getToken();
    return new HttpHeaders().set('Authorization', `Token ${token}`);
  }

  // ============================================
  // AUTHENTICATION
  // ============================================

  login(username: string, password: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}login/`, { username, password })
      .pipe(
        tap(response => {
          localStorage.setItem('token', response.token);
          this.loggedInSubject.next(true);
        })
      );
  }

  signup(userData: any): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}signup/`, userData);
  }

  logout(): void {
    localStorage.removeItem('token');
    this.loggedInSubject.next(false);
    this.router.navigate(['/login']);
  }

  getToken(): string | null {
    return localStorage.getItem('token');
  }

  isAuthenticated(): boolean {
    return this.isLoggedIn();
  }

  // ============================================
  // PROFILE
  // ============================================

  getProfile(): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}profile/`, { headers: this.getHeaders() });
  }

  updateProfile(profileData: any): Observable<any> {
    return this.http.put<any>(`${this.baseUrl}profile/`, profileData, { headers: this.getHeaders() });
  }

  getFullUrl(relativePath: string): string {
    const baseWithoutSlash = this.baseUrl.endsWith('/') ? this.baseUrl.slice(0, -1) : this.baseUrl;
    return `${baseWithoutSlash}${relativePath}`;
  }

}
