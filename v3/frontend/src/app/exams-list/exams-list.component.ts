import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-exams-list',
  templateUrl: './exams-list.component.html',
  styleUrls: ['./exams-list.component.scss']
})
export class ExamsListComponent implements OnInit {
  exams: any[] = [];
  isLoading = false;
  errorMessage = '';

  constructor(private authService: AuthService) {}
  parseExam(generated_exam: string): any {
  try {
    return JSON.parse(generated_exam);
  } catch {
    return null;
  }
}


  ngOnInit(): void {
    this.isLoading = true;
    this.authService.getExams().subscribe({
      next: (data) => {
        this.exams = data;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors du chargement des examens';
        this.isLoading = false;
      }
    });
  }
}

