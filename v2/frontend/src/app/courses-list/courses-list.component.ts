import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';
import { DomSanitizer, SafeHtml } from '@angular/platform-browser';
import { marked } from 'marked';

interface PlanSection {
  level_label: string;
  title: string;
  description: string;
  sections: PlanSection[] | null;
}

interface Course {
  id: number;
  text: string;
  plan: PlanSection[];
  generated_course: string;
  created_at: string;
}

@Component({
  selector: 'app-courses-list',
  templateUrl: './courses-list.component.html',
  styleUrls: ['./courses-list.component.scss']
})
export class CoursesListComponent implements OnInit {
  courses: Course[] = [];
  selectedCourse: Course | null = null;
  renderedContent: SafeHtml = '';
  isLoading = false;
  errorMessage = '';

  constructor(
    private authService: AuthService,
    private sanitizer: DomSanitizer
  ) {}

  ngOnInit(): void {
    this.isLoading = true;
    this.authService.getCourses().subscribe({
      next: (data) => {
        this.courses = data.map((c: any) => ({
          ...c,
          plan: this.parsePlan(c.plan)
        }));
        if (this.courses.length > 0) {
          this.selectCourse(this.courses[0]);
        }
        this.isLoading = false;
      },
      error: () => {
        this.errorMessage = 'Erreur lors du chargement des cours';
        this.isLoading = false;
      }
    });
  }

  selectCourse(course: Course): void {
    this.selectedCourse = course;
    const html = marked.parse(course.generated_course) as string;
    this.renderedContent = this.sanitizer.bypassSecurityTrustHtml(html);
  }

  private parsePlan(plan: any): PlanSection[] {
    if (Array.isArray(plan)) return plan;
    if (typeof plan === 'string') {
      try { return JSON.parse(plan); } catch { return []; }
    }
    return [];
  }
}

