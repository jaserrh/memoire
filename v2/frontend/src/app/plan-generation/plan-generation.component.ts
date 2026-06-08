import { Component } from '@angular/core';
import { AuthService } from '../auth.service';
import { Router } from '@angular/router';

interface PlanSection {
  level_label: string;
  title: string;
  description: string;
  sections: PlanSection[] | null;
}

@Component({
  selector: 'app-plan-generation',
  templateUrl: './plan-generation.component.html',
  styleUrls: ['./plan-generation.component.scss']
})
export class PlanGenerationComponent {
  text: string = '';
  plan: string = '';
  planSections: PlanSection[] = [];
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService, private router: Router) {}

  genererPlan(): void {
    this.isLoading = true;
    this.authService.generatePlan(this.text, this.plan).subscribe({
      next: (response) => {
        console.log('=== PLAN RESULT ===', response.plan);
        this.planSections = response.plan;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors de la génération du plan';
        this.isLoading = false;
      }
    });
  }

  supprimerSection(parent: PlanSection[], index: number): void {
    parent.splice(index, 1);
  }

  ajouterSectionRacine(): void {
    this.planSections.push({
      level_label: '',
      title: '',
      description: '',
      sections: null
    });
  }

  ajouterSection(parent: PlanSection[], index: number): void {
    const newSection: PlanSection = {
      level_label: '',
      title: '',
      description: '',
      sections: null
    };
    parent.splice(index + 1, 0, newSection);
  }

  ajouterSousSection(section: PlanSection): void {
    const newChild: PlanSection = {
      level_label: '',
      title: '',
      description: '',
      sections: null
    };
    if (!section.sections) {
      section.sections = [];
    }
    section.sections.push(newChild);
  }

  validerPlan(): void {
    this.router.navigate(['/course-content-generation'], {
      state: { plan: this.planSections, text: this.text }
    });
  }
}
