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
  generateTd(prompt: string, chapitre: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}td-generation/`, { prompt, chapitre }, { headers: this.getHeaders() });
  }
  generateTp(prompt: string, chapitre: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}tp-generation/`, { prompt, chapitre }, { headers: this.getHeaders() });
  }
  generateCourse(text: string, plan: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}course-generation/`, { text, plan }, { headers: this.getHeaders() });
  }
  getCourses(): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}courses/`, { headers: this.getHeaders() });
  }
  generatePlan(text: string, plan: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}plan-generation/`, { text, plan }, { headers: this.getHeaders() });
  }
  generateCourseContent(plan: any[], text: string): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}course-content-generation/`, { plan, text }, { headers: this.getHeaders() });    
  }
  generateExam(data: {
    prompt: string,
    chapitre: string,
    matiere: string,
    classe: string,
    duree: string,
    nombre_exercices: number,
    bareme: number,
    type_epreuve: string,
    documents_autorises: boolean
    }): Observable<any> {
      return this.http.post<any>(`${this.baseUrl}exam-generation/`, data, { headers: this.getHeaders() });
    }
  getExamEvaluations(): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}exam-evaluations/`, { headers: this.getHeaders() });
  }

    evaluateExam(data: {
    exam_reference: string,
    copie_etudiant: string,
    matiere: string,
    bareme: number
  }): Observable<any> {
    return this.http.post<any>(`${this.baseUrl}exam-evaluation/`, data, { headers: this.getHeaders() });
  }

  getExams(): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}exams/`, {
      headers: { Authorization: `Token ${localStorage.getItem('token')}` }
    });
  }
           
  getFullUrl(relativePath: string): string {
    const baseWithoutSlash = this.baseUrl.endsWith('/') ? this.baseUrl.slice(0, -1) : this.baseUrl;
    return `${baseWithoutSlash}${relativePath}`;
  }
  getTds(): Observable<any> {
  return this.http.get<any>(`${this.baseUrl}tds/`, {
    headers: { Authorization: `Token ${localStorage.getItem('token')}` }
  });
  }
  getTps(): Observable<any> {
  return this.http.get<any>(`${this.baseUrl}tps/`, {
    headers: { Authorization: `Token ${localStorage.getItem('token')}` }
  });
  }
    // ============================================
  // STUDY CHATBOT
  // ============================================

  createConversation(pdfFile: File): Observable<any> {
    const formData = new FormData();
    formData.append('pdf_file', pdfFile);
    const headers = new HttpHeaders().set('Authorization', `Token ${this.getToken()}`);
    return this.http.post<any>(`${this.baseUrl}conversations/create/`, formData, { headers });
  }


  getConversations(): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}conversations/`, { headers: this.getHeaders() });
  }

  getConversationDetail(conversationId: number): Observable<any> {
    return this.http.get<any>(`${this.baseUrl}conversations/${conversationId}/`, { headers: this.getHeaders() });
  }

  deleteConversation(conversationId: number): Observable<any> {
    return this.http.delete<any>(`${this.baseUrl}conversations/${conversationId}/`, { headers: this.getHeaders() });
  }

  /**
   * Send a chat message and get a streaming response using fetch API.
   * Returns the full bot response as a Promise<string>.
   * onChunk callback is called for each streamed text chunk.
   */
  async sendChatMessage(
    conversationId: number,
    message: string,
    onChunk: (chunk: string) => void
  ): Promise<string> {
    const token = this.getToken();
    const response = await fetch(`${this.baseUrl}conversations/${conversationId}/chat/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Token ${token}`
      },
      body: JSON.stringify({ message })
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    const reader = response.body!.getReader();
    const decoder = new TextDecoder();
    let fullText = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const chunk = decoder.decode(value, { stream: true });
      fullText += chunk;
      onChunk(chunk);
    }

    return fullText;
  }
}