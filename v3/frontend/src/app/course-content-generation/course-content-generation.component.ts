import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';
import { Router } from '@angular/router';

@Component({
  selector: 'app-course-content-generation',
  templateUrl: './course-content-generation.component.html',
  styleUrls: ['./course-content-generation.component.scss']
})
export class CourseContentGenerationComponent implements OnInit {
  planSections: any[] = [];
  text: string = '';
  courseResult: string = '';
  isLoading: boolean = false;
  errorMessage: string = '';

  constructor(private authService: AuthService, private router: Router) {
    const nav = this.router.getCurrentNavigation();
    if (nav?.extras.state) {
      this.planSections = nav.extras.state['plan'];
      this.text = nav.extras.state['text'];
    }
  }

  ngOnInit(): void {
    if (this.planSections.length > 0) {
      this.genererContenu();
    }
  }

  genererContenu(): void {
    this.isLoading = true;
    this.authService.generateCourseContent(this.planSections, this.text).subscribe({
      next: (response) => {
        this.courseResult = response.result;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors de la génération du contenu';
        this.isLoading = false;
      }
    });
  }
}

