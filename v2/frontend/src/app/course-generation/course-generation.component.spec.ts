import { ComponentFixture, TestBed } from '@angular/core/testing';

import { CourseGenerationComponent } from './course-generation.component';

describe('CourseGenerationComponent', () => {
  let component: CourseGenerationComponent;
  let fixture: ComponentFixture<CourseGenerationComponent>;

  beforeEach(() => {
    TestBed.configureTestingModule({
      declarations: [CourseGenerationComponent]
    });
    fixture = TestBed.createComponent(CourseGenerationComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
