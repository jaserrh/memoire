import { NgModule } from '@angular/core';
import { Routes, RouterModule } from '@angular/router';
import { SignupComponent } from './signup/signup.component';
import { LoginComponent } from './login/login.component';
import { ProfileComponent } from './profile/profile.component';
import { TestComponent } from './test/test.component';
import { TdGenerationComponent } from './td-generation/td-generation.component';
import { TpGenerationComponent } from './tp-generation/tp-generation.component';
import { TdsListComponent } from './tds-list/tds-list.component';
import { TpsListComponent } from './tps-list/tps-list.component';
import { CourseGenerationComponent } from './course-generation/course-generation.component';
import { PlanGenerationComponent } from './plan-generation/plan-generation.component';
import { CourseContentGenerationComponent } from './course-content-generation/course-content-generation.component';
import { CoursesListComponent } from './courses-list/courses-list.component';
import { ExamGenerationComponent } from './exam-generation/exam-generation.component';
import { ExamsListComponent } from './exams-list/exams-list.component';
import { ExamEvaluationComponent } from './exam-evaluation/exam-evaluation.component';
import { ExamEvaluationsListComponent } from './exam-evaluations-list/exam-evaluations-list.component';
import { ChatComponent } from './chat/chat.component';

















const routes: Routes = [
  { path: 'login', component: LoginComponent },
  { path: 'signup', component: SignupComponent },
  { path: 'profile', component: ProfileComponent },
  { path: 'test123', component: TestComponent },
  { path: 'td-generation', component: TdGenerationComponent },
  { path: 'tp-generation', component: TpGenerationComponent },
  { path: 'tds-list', component: TdsListComponent },
  { path: 'tps-list', component: TpsListComponent },
  { path: 'course-generation', component: CourseGenerationComponent },
  { path: 'plan-generation', component: PlanGenerationComponent },
  { path: 'course-content-generation', component: CourseContentGenerationComponent },
  { path: 'courses-list', component: CoursesListComponent },
  { path: 'exam-generation', component: ExamGenerationComponent },
  { path: 'exams-list', component: ExamsListComponent },
  { path: 'exam-evaluation', component: ExamEvaluationComponent },
  { path: 'exam-evaluations-list', component: ExamEvaluationsListComponent },
  { path: 'chat', component: ChatComponent },

  




  { path: '', redirectTo: '/login', pathMatch: 'full' }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
