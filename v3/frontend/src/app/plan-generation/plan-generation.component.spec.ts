import { ComponentFixture, TestBed } from '@angular/core/testing';

import { PlanGenerationComponent } from './plan-generation.component';

describe('PlanGenerationComponent', () => {
  let component: PlanGenerationComponent;
  let fixture: ComponentFixture<PlanGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [PlanGenerationComponent]
    });
    fixture = TestBed.createComponent(PlanGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
