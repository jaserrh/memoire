import { Component } from '@angular/core';
import { AuthService } from '../auth.service';

interface SubQuestion {
  numero: string;
  enonce: string;
  points: number;
}

interface Exercice {
  numero: number;
  titre: string;
  points_total: number;
  sous_questions: SubQuestion[];
}

interface ExamResult {
  institution: string;
  type_epreuve: string;
  enseignant: string;
  matiere: string;
  annee_universitaire: string;
  semestre: string;
  classe: string;
  documents_autorises: string;
  duree: string;
  nombre_pages: number;
  exercices: Exercice[];
}

@Component({
  selector: 'app-exam-generation',
  templateUrl: './exam-generation.component.html',
  styleUrls: ['./exam-generation.component.scss']
})
export class ExamGenerationComponent {
  currentStep: number = 1;

  // Step 1
  prompt: string = '';
  chapitre: string = '';
  matiere: string = '';
  classe: string = '';
  duree: string = '';
  nombre_exercices: number = 3;
  bareme: number = 20;
  type_epreuve: string = 'Examen Session Principale';
  documents_autorises: boolean = false;

  // Résultat
  examResult: ExamResult | null = null;
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService) {}

  validerExam(): void {
    this.currentStep = 4;
  }

  retourStep3(): void {
    this.currentStep = 3;
  }
    ajouterExercice(): void {
    if (!this.examResult) return;
    const newNumero = this.examResult.exercices.length + 1;
    this.examResult.exercices.push({
      numero: newNumero,
      titre: '',
      points_total: 0,
      sous_questions: [
        { numero: '1', enonce: '', points: 0 }
      ]
    });
  }

  supprimerExercice(index: number): void {
    if (!this.examResult) return;
    this.examResult.exercices.splice(index, 1);
    this.examResult.exercices.forEach((ex, i) => ex.numero = i + 1);
  }

  ajouterSousQuestion(exerciceIndex: number): void {
    if (!this.examResult) return;
    const sqs = this.examResult.exercices[exerciceIndex].sous_questions;
    const newNumero = (sqs.length + 1).toString();
    sqs.push({ numero: newNumero, enonce: '', points: 0 });
  }

  supprimerSousQuestion(exerciceIndex: number, sqIndex: number): void {
    if (!this.examResult) return;
    const sqs = this.examResult.exercices[exerciceIndex].sous_questions;
    sqs.splice(sqIndex, 1);
    sqs.forEach((sq, i) => sq.numero = (i + 1).toString());
  }


  genererExam(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.examResult = null;

    this.authService.generateExam({
      prompt: this.prompt,
      chapitre: this.chapitre,
      matiere: this.matiere,
      classe: this.classe,
      duree: this.duree,
      nombre_exercices: this.nombre_exercices,
      bareme: this.bareme,
      type_epreuve: this.type_epreuve,
      documents_autorises: this.documents_autorises,
    }).subscribe(
      response => {
        this.isLoading = false;
        this.examResult = response.result;
        this.currentStep = 3;
      },
      error => {
        this.isLoading = false;
        this.errorMessage = 'Erreur lors de la génération de l\'examen.';
      }
    );
  }

  nouvelExam(): void {
    this.currentStep = 1;
    this.prompt = '';
    this.chapitre = '';
    this.matiere = '';
    this.classe = '';
    this.duree = '';
    this.nombre_exercices = 3;
    this.bareme = 20;
    this.type_epreuve = 'Examen Session Principale';
    this.documents_autorises = false;
    this.examResult = null;
    this.errorMessage = '';
  }
}
