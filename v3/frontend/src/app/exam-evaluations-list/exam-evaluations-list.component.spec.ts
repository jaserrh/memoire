import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ExamEvaluationsListComponent } from './exam-evaluations-list.component';

describe('ExamEvaluationsListComponent', () => {
  let component: ExamEvaluationsListComponent;
  let fixture: ComponentFixture<ExamEvaluationsListComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [ExamEvaluationsListComponent]
    });
    fixture = TestBed.createComponent(ExamEvaluationsListComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
