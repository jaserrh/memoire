import { Component } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-course-generation',
  templateUrl: './course-generation.component.html',
  styleUrls: ['./course-generation.component.scss']
})
export class CourseGenerationComponent {
  text: string = '';
  plan: string = '';
  courseResult: string = '';
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService) {}

  genererCourse(): void {
    this.isLoading = true;
    this.errorMessage = '';
    this.courseResult = '';
    this.authService.generateCourse(this.text, this.plan).subscribe({
      next: (response) => {
        this.courseResult = response.result;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors de la génération du cours';
        this.isLoading = false;
      }
    });
  }
}