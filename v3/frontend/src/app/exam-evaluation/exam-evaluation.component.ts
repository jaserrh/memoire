import { Component } from '@angular/core';
import { AuthService } from '../auth.service';

interface CorrectionSousQuestion {
  numero: string;
  reponse_etudiant: string;
  reponse_correcte: string;
  est_correct: boolean;
  points_obtenus: number;
  points_max: number;
  commentaire: string;
}

interface CorrectionExercice {
  numero: number;
  titre: string;
  sous_questions: CorrectionSousQuestion[];
  points_obtenus: number;
  points_max: number;
  commentaire_exercice: string;
}

interface EvaluationResult {
  nom_etudiant: string;
  matiere: string;
  exercices: CorrectionExercice[];
  note_finale: number;
  bareme_total: number;
  appreciation_generale: string;
  points_forts: string[];
  points_a_ameliorer: string[];
}

@Component({
  selector: 'app-exam-evaluation',
  templateUrl: './exam-evaluation.component.html',
  styleUrls: ['./exam-evaluation.component.scss']
})
export class ExamEvaluationComponent {
  currentStep: number = 1;

  // Step 1 - Inputs
  exam_reference: string = '';
  copie_etudiant: string = '';
  matiere: string = '';
  bareme: number = 20;

  // Résultat
  evaluationResult: EvaluationResult | null = null;
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService) {}

  evaluerExam(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.evaluationResult = null;

    this.authService.evaluateExam({
      exam_reference: this.exam_reference,
      copie_etudiant: this.copie_etudiant,
      matiere: this.matiere,
      bareme: this.bareme,
    }).subscribe(
      response => {
        this.isLoading = false;
        this.evaluationResult = response.result;
        this.currentStep = 2;
      },
      error => {
        this.isLoading = false;
        this.errorMessage = "Erreur lors de l'évaluation de l'examen.";
      }
    );
  }

  nouvelleEvaluation(): void {
    this.currentStep = 1;
    this.exam_reference = '';
    this.copie_etudiant = '';
    this.matiere = '';
    this.bareme = 20;
    this.evaluationResult = null;
    this.errorMessage = '';
  }
}

