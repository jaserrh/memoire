import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ExamGenerationComponent } from './exam-generation.component';

describe('ExamGenerationComponent', () => {
  let component: ExamGenerationComponent;
  let fixture: ComponentFixture<ExamGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [ExamGenerationComponent]
    });
    fixture = TestBed.createComponent(ExamGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
