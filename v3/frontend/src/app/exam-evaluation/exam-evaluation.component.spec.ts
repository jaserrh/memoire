import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ExamEvaluationComponent } from './exam-evaluation.component';

describe('ExamEvaluationComponent', () => {
  let component: ExamEvaluationComponent;
  let fixture: ComponentFixture<ExamEvaluationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [ExamEvaluationComponent]
    });
    fixture = TestBed.createComponent(ExamEvaluationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
