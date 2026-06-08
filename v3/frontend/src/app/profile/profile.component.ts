import { Component, OnInit, OnDestroy } from '@angular/core';
import { AuthService } from '../auth.service';
import { ChangeDetectorRef } from '@angular/core';

@Component({
  selector: 'app-profile',
  templateUrl: './profile.component.html',
  styleUrls: ['./profile.component.scss']
})
export class ProfileComponent implements OnInit, OnDestroy {
  profile: any = {};
  errorMessage: string = '';
  successMessage: string = '';
  isSubmitting: boolean = false;
  selectedAvatar: File | null = null;
  previewUrl: string | null = null;

  constructor(private authService: AuthService, private cd: ChangeDetectorRef) {}

  ngOnInit(): void {
    this.fetchProfile();
  }

  ngOnDestroy(): void {

  }

  fetchProfile(): void {
    this.authService.getProfile().subscribe(
      data => {
        this.profile = data;
        if (this.profile.profile.avatar) {
          this.profile.profile.avatar = this.authService.getFullUrl(this.profile.profile.avatar);
        }
      },
      error => {
        this.errorMessage = error.error?.error || 'Failed to fetch profile.';
      }
    );
  }

  onFileSelected(event: any): void {
    const file = event.target.files[0] as File;
    if (file) {
      this.errorMessage = '';
      this.successMessage = '';

      const maxSize = 5 * 1024 * 1024; // 5MB
      if (file.size > maxSize) {
        this.errorMessage = 'File size must be less than 5MB';
        return;
      }

      const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
      if (!allowedTypes.includes(file.type)) {
        this.errorMessage = 'Please select a valid image file (JPEG, PNG, GIF, or WebP)';
        return;
      }

      this.selectedAvatar = file;

      const reader = new FileReader();
      reader.onload = (e: any) => {
        this.previewUrl = e.target.result;
        this.cd.detectChanges();
      };
      reader.readAsDataURL(file);
    }
  }

  clearSelectedAvatar(): void {
    this.selectedAvatar = null;
    this.previewUrl = null;
    this.errorMessage = '';

    const fileInput = document.getElementById('avatar') as HTMLInputElement;
    if (fileInput) {
      fileInput.value = '';
    }
  }

  triggerFileInput(): void {
    const fileInput = document.getElementById('avatar') as HTMLInputElement;
    if (fileInput) {
      fileInput.click();
    }
  }

  removeCurrentAvatar(): void {
    if (confirm('Are you sure you want to remove your current profile picture?')) {
      const updatedData = new FormData();
      updatedData.append('profile[avatar]', '');

      this.authService.updateProfile(updatedData).subscribe(
        updatedProfile => {
          this.profile.profile.avatar = null;
          this.successMessage = 'Profile picture removed successfully!';
          this.clearMessages();
          this.cd.detectChanges();
        },
        error => {
          this.errorMessage = error.error?.error || 'Failed to remove profile picture.';
        }
      );
    }
  }

  updateProfile(): void {
    this.errorMessage = '';
    this.successMessage = '';
    this.isSubmitting = true;

    const updatedData = new FormData();

    // User fields
    updatedData.append('user[first_name]', this.profile.user.first_name || '');
    updatedData.append('user[last_name]', this.profile.user.last_name || '');
    updatedData.append('user[email]', this.profile.user.email || '');

    // Profile fields
    updatedData.append('profile[phone_number]', this.profile.profile.phone_number || '');

    // Handle avatar
    if (this.selectedAvatar) {
      updatedData.append('profile[avatar]', this.selectedAvatar);
    }

    this.authService.updateProfile(updatedData).subscribe(
      updatedProfile => {
        this.isSubmitting = false;
        this.profile = updatedProfile;

        if (this.profile.profile.avatar) {
          this.profile.profile.avatar = this.authService.getFullUrl(this.profile.profile.avatar);
        }

        this.clearSelectedAvatar();
        this.successMessage = 'Profile updated successfully!';
        this.clearMessages();
        this.cd.detectChanges();
      },
      error => {
        this.isSubmitting = false;
        this.errorMessage = this.extractErrorMessage(error);
      }
    );
  }

  private extractErrorMessage(error: any): string {
    if (error.error) {
      if (error.error.user_errors || error.error.profile_errors) {
        const userErrors = error.error.user_errors || {};
        const profileErrors = error.error.profile_errors || {};

        const allErrors = { ...userErrors, ...profileErrors };
        const firstErrorKey = Object.keys(allErrors)[0];
        if (firstErrorKey) {
          const errorArray = allErrors[firstErrorKey];
          return Array.isArray(errorArray) ? errorArray[0] : errorArray;
        }
      }

      return error.error.error || error.error.detail || 'Failed to update profile.';
    }
    return 'Network error. Please try again.';
  }

  private clearMessages(): void {
    setTimeout(() => {
      this.successMessage = '';
      this.cd.detectChanges();
    }, 3000);
  }

  onImageError(event: any): void {
    console.error('Image failed to load:', event.target.src);
  }

}
