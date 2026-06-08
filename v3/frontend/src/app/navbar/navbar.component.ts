 // navbar.component.ts
import { Component, OnInit, OnDestroy } from '@angular/core';
import { Router, NavigationEnd } from '@angular/router';
import { Subscription } from 'rxjs';
import { filter } from 'rxjs/operators';
import { AuthService } from '../auth.service';
import { ThemeService } from '../services/theme.service';

@Component({
  selector: 'app-navbar',
  templateUrl: './navbar.component.html',
  styleUrls: ['./navbar.component.scss']
})
export class NavbarComponent implements OnInit, OnDestroy {
  isMenuOpen = false;
  isLoggedIn = false;
  isDarkMode = false;
  sidebarOpen = true;
  showSidebarToggle = false;
  private authSubscription: Subscription = new Subscription();
  private themeSubscription: Subscription = new Subscription();
  private sidebarSubscription: Subscription = new Subscription();
  private routerSubscription: Subscription = new Subscription();

  constructor(
    private authService: AuthService,
    private themeService: ThemeService,
    private router: Router
  ) {}

  ngOnInit() {
    // Subscribe to the authentication state from AuthService
    this.authSubscription = this.authService.loggedIn$.subscribe(
      (loggedIn: boolean) => {
        this.isLoggedIn = loggedIn;
      }
    );

    // Subscribe to theme changes
    this.themeSubscription = this.themeService.theme$.subscribe(
      (theme) => {
        this.isDarkMode = theme === 'dark';
      }
    );


    // Subscribe to route changes to show/hide sidebar toggle
    this.routerSubscription = this.router.events.pipe(
      filter(event => event instanceof NavigationEnd)
    ).subscribe((event: any) => {
      this.showSidebarToggle = event.url.includes('/chat');
    });

    // Set initial state
    this.showSidebarToggle = this.router.url.includes('/chat');
  }

  ngOnDestroy() {
    // Clean up subscription to prevent memory leaks
    this.authSubscription.unsubscribe();
    this.themeSubscription.unsubscribe();
    this.sidebarSubscription.unsubscribe();
    this.routerSubscription.unsubscribe();
  }

  toggleMenu() {
    this.isMenuOpen = !this.isMenuOpen;
  }

  toggleTheme() {
    this.themeService.toggleTheme();
  }


  logout() {
    // Use AuthService logout method
    this.authService.logout();
  }
}