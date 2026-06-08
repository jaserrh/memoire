import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { FormBuilder, FormGroup, Validators } from '@angular/forms';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-signup',
  templateUrl: './signup.component.html',
  styleUrls: ['./signup.component.scss']
})
export class SignupComponent {
  signupForm: FormGroup;
  avatar: File | null = null;
  errorMessage: string = '';
  isLoading: boolean = false;

  constructor(
    private authService: AuthService,
    private router: Router,
    private formBuilder: FormBuilder
  ) {
    this.signupForm = this.formBuilder.group({
      // User fields
      first_name: ['', [Validators.required]],
      last_name: ['', [Validators.required]],
      username: ['', [Validators.required]],
      email: ['', [Validators.required, Validators.email]],
      password: ['', [Validators.required, Validators.minLength(6)]],
      // Profile fields (optional)
      phone_number: ['']
    });
  }

  signup(): void {
    if (this.signupForm.valid) {
      this.isLoading = true;
      this.errorMessage = '';

      const formData = new FormData();
      const formValues = this.signupForm.value;

      Object.keys(formValues).forEach(key => {
        if (formValues[key]) {
          formData.append(key, formValues[key]);
        }
      });

      if (this.avatar) {
        formData.append('avatar', this.avatar, this.avatar.name);
      }

      this.authService.signup(formData).subscribe(
        () => {
          this.isLoading = false;
          this.router.navigate(['/login']);
        },
        error => {
          this.isLoading = false;
          // Handle structured errors from Django
          if (error.error) {
            const errors = error.error;
            // Get first error message from user or profile errors
            const firstKey = Object.keys(errors)[0];
            if (firstKey && Array.isArray(errors[firstKey])) {
              this.errorMessage = errors[firstKey][0];
            } else if (typeof errors === 'string') {
              this.errorMessage = errors;
            } else {
              this.errorMessage = 'An error occurred during signup.';
            }
          } else {
            this.errorMessage = 'An error occurred during signup.';
          }
        }
      );
    } else {
      this.markFormGroupTouched();
    }
  }

  private markFormGroupTouched(): void {
    Object.keys(this.signupForm.controls).forEach(key => {
      const control = this.signupForm.get(key);
      control?.markAsTouched();
    });
  }

  getErrorMessage(fieldName: string): string {
    const control = this.signupForm.get(fieldName);
    if (control?.hasError('required')) {
      return `${fieldName.replace('_', ' ').charAt(0).toUpperCase() + fieldName.replace('_', ' ').slice(1)} is required`;
    }
    if (control?.hasError('email')) {
      return 'Please enter a valid email address';
    }
    if (control?.hasError('minlength')) {
      return `${fieldName.charAt(0).toUpperCase() + fieldName.slice(1)} must be at least 6 characters`;
    }
    return '';
  }

  onFileSelected(event: any): void {
    this.avatar = event.target.files[0] as File;

    // Add visual feedback for file selection
    const wrapper = event.target.closest('.file-input-wrapper');
    if (wrapper) {
      if (this.avatar) {
        wrapper.classList.add('file-selected');
        // Update the label text to show file name
        const textElement = wrapper.querySelector('.file-text');
        if (textElement) {
          const fileName = this.avatar.name;
          const truncatedName = fileName.length > 20 ? fileName.substring(0, 20) + '...' : fileName;
          textElement.textContent = `📁 ${truncatedName}`;
        }
      } else {
        wrapper.classList.remove('file-selected');
        const textElement = wrapper.querySelector('.file-text');
        if (textElement) {
          textElement.textContent = 'Choose profile picture';
        }
      }
    }
  }

  // Add password strength validation
  onPasswordChange(event: any): void {
    const password = event.target.value;
    const formGroup = event.target.closest('.form-group');

    if (formGroup) {
      // Remove existing strength classes
      formGroup.classList.remove('weak', 'medium', 'strong', 'very-strong');

      if (password.length > 0) {
        const strength = this.calculatePasswordStrength(password);
        formGroup.classList.add(strength);
      }
    }
  }

  private calculatePasswordStrength(password: string): string {
    let score = 0;

    // Length check
    if (password.length >= 8) score++;
    if (password.length >= 12) score++;

    // Character variety checks
    if (/[a-z]/.test(password)) score++;
    if (/[A-Z]/.test(password)) score++;
    if (/[0-9]/.test(password)) score++;
    if (/[^A-Za-z0-9]/.test(password)) score++;

    if (score <= 2) return 'weak';
    if (score <= 4) return 'medium';
    if (score <= 5) return 'strong';
    return 'very-strong';
  }

  // Add email validation
  onEmailChange(event: any): void {
    const email = event.target.value;
    const input = event.target;

    if (email && this.isValidEmail(email)) {
      input.classList.add('checking');

      // Simulate email validation check
      setTimeout(() => {
        input.classList.remove('checking');
        input.classList.add('valid');
      }, 1000);
    } else {
      input.classList.remove('checking', 'valid');
      if (email) {
        input.classList.add('invalid');
      } else {
        input.classList.remove('invalid');
      }
    }
  }

  private isValidEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
  }
}
