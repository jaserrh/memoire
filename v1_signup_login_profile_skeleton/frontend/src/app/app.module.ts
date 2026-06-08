import { NgModule } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { FormsModule, ReactiveFormsModule } from '@angular/forms';
import { HttpClientModule } from '@angular/common/http';

import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { SignupComponent } from './signup/signup.component';
import { LoginComponent } from './login/login.component';
import { ProfileComponent } from './profile/profile.component';
import { NavbarComponent } from './navbar/navbar.component';

// Lucide Angular imports
import { LucideAngularModule, Edit, Edit2, Trash2, User, Search, MessageCircle, MessageSquare, Folder, FileText, FileType, Plus, Minus, RefreshCw, Mic, MicOff, Send, X, Menu, LogIn, LogOut, UserPlus, Settings, Check, Info, Upload, Download, Eye, EyeOff, Copy, Share, Archive, Clock, Calendar, Save, AlertCircle, ChevronDown, ChevronUp, ChevronLeft, ChevronRight, Star, Zap, Database, Shield, Lock, Mail, Phone, Heart, MoreHorizontal, ExternalLink, Lightbulb, Home, Bot, Sun, Moon, PauseCircle, Loader2, CheckCircle, XCircle, Loader, Activity, CheckSquare, XSquare, Unlink, Brain, ScrollText, MessagesSquare, LibraryBig, Files, Square, BotOff, Filter, LayoutGrid, List, MoreVertical, ArrowUp, ArrowDown, Building, DollarSign, Percent, MapPin, CreditCard, ArrowLeft, Voicemail, Camera, Briefcase, Hash, Globe, Share2, Linkedin, Facebook, Instagram, Youtube, Palette, Image, Bell, Plug, Users, TrendingUp, ArrowRight, GripVertical, Banknote, Tag, GitBranch, PlusCircle, FileCheck, FilePlus, Table, BarChart2, BarChart3, PieChart, TrendingDown, Target, Funnel, FileBarChart, Play, Pause, RotateCcw, Repeat, Layers, Calculator, PlayCircle, Pencil, FileStack, FunctionSquare, Wrench, FileSpreadsheet } from 'lucide-angular';



@NgModule({
  declarations: [
    AppComponent,
    SignupComponent,
    LoginComponent,
    ProfileComponent,
    NavbarComponent,

    
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    FormsModule,
    ReactiveFormsModule,
    HttpClientModule,
    LucideAngularModule.pick({ Edit, Edit2, Trash2, User, Search, MessageCircle, MessageSquare, Folder, FileText, FileType, Plus, Minus, RefreshCw, Mic, MicOff, Send, X, Menu, LogIn, LogOut, UserPlus, Settings, Check, Info, Upload, Download, Eye, EyeOff, Copy, Share, Archive, Clock, Calendar, Save, AlertCircle, ChevronDown, ChevronUp, ChevronLeft, ChevronRight, Star, Zap, Database, Shield, Lock, Mail, Phone, Heart, MoreHorizontal, ExternalLink, Lightbulb, Home, Bot, Sun, Moon, PauseCircle, Loader2, CheckCircle, XCircle, Loader, Activity, CheckSquare, XSquare, Unlink, Brain, ScrollText, MessagesSquare, LibraryBig, Files, Square, BotOff, Filter, LayoutGrid, List, MoreVertical, ArrowUp, ArrowDown, Building, DollarSign, Percent, MapPin, CreditCard, ArrowLeft, Voicemail, Camera, Briefcase, Hash, Globe, Share2, Linkedin, Facebook, Instagram, Youtube, Palette, Image, Bell, Plug, Users, TrendingUp, ArrowRight, GripVertical, Banknote, Tag, GitBranch, PlusCircle, FileCheck, FilePlus, Table, BarChart2, BarChart3, PieChart, TrendingDown, Target, Funnel, FileBarChart, Play, Pause, RotateCcw, Repeat, Layers, Calculator, PlayCircle, Pencil, FileStack, FunctionSquare, Wrench, FileSpreadsheet }),
  ],
  providers: [],
  bootstrap: [AppComponent]
})
export class AppModule { }
