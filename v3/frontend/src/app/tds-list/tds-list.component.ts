import { Component, OnInit } from '@angular/core';
import { AuthService } from '../auth.service';

@Component({
  selector: 'app-tds-list',
  templateUrl: './tds-list.component.html',
  styleUrls: ['./tds-list.component.scss']
})
export class TdsListComponent implements OnInit {
  tds: any[] = [];
  isLoading = false;
  errorMessage = '';

  constructor(private authService: AuthService) {}

  ngOnInit(): void {
    this.isLoading = true;
    this.authService.getTds().subscribe({
      next: (data) => {
        console.log('data',data);
        this.tds = data;
        this.isLoading = false;
      },
      error: (err) => {
        this.errorMessage = 'Erreur lors du chargement des TDs';
        this.isLoading = false;
      }
    });
  }
}