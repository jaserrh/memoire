import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-exam-evaluations-list',
  templateUrl: './exam-evaluations-list.component.html',
  styleUrls: ['./exam-evaluations-list.component.scss']
})
export class ExamEvaluationsListComponent implements OnInit {
  evaluations: any[] = [];
  isLoading = false;
  errorMessage = '';

  constructor(private authService: AuthService) {}

  parseEvaluation(generated_evaluation: string): any {
    try {
      return JSON.parse(generated_evaluation);
    } catch {
      return null;
    }
  }

  ngOnInit(): void {
    this.isLoading = true;
    this.authService.getExamEvaluations().subscribe({
      next: (data) => {
        this.evaluations = data;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors du chargement des évaluations';
        this.isLoading = false;
      }
    });
  }
}

