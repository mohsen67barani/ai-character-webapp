import React from 'react';
import { Outlet, Link, useLocation } from 'react-router-dom';
import { 
  Search, 
  Heart, 
  Plus, 
  MessageCircle, 
  User, 
  Settings,
  Sparkles,
  Home
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

const Layout = () => {
  const location = useLocation();

  const navigationItems = [
    {
      name: 'Home',
      href: '/',
      icon: Home,
      description: 'Dashboard overview'
    },
    {
      name: 'Discover',
      href: '/discover',
      icon: Search,
      description: 'Find new AI characters'
    },
    {
      name: 'My Collection',
      href: '/collection',
      icon: Heart,
      description: 'Your saved characters'
    },
    {
      name: 'Create Character',
      href: '/create',
      icon: Plus,
      description: 'Build a new AI character'
    },
    {
      name: 'Chat',
      href: '/chat',
      icon: MessageCircle,
      description: 'Active conversations'
    }
  ];

  const isActive = (path) => {
    if (path === '/') {
      return location.pathname === '/';
    }
    return location.pathname.startsWith(path);
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 z-50 w-64 bg-card border-r border-border">
        {/* Logo/Brand */}
        <div className="flex items-center gap-2 p-6 border-b border-border">
          <div className="flex items-center justify-center w-8 h-8 bg-primary rounded-lg">
            <Sparkles className="w-5 h-5 text-primary-foreground" />
          </div>
          <div>
            <h1 className="text-lg font-semibold text-foreground">AI Characters</h1>
            <p className="text-xs text-muted-foreground">Discover & Create</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="p-4 space-y-2">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            return (
              <Link
                key={item.name}
                to={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-200 group",
                  isActive(item.href)
                    ? "bg-primary text-primary-foreground shadow-sm"
                    : "text-muted-foreground hover:text-foreground hover:bg-accent"
                )}
              >
                <Icon className={cn(
                  "w-4 h-4 transition-transform duration-200",
                  isActive(item.href) ? "scale-110" : "group-hover:scale-105"
                )} />
                <div className="flex-1">
                  <div className="font-medium">{item.name}</div>
                  <div className={cn(
                    "text-xs opacity-70",
                    isActive(item.href) ? "text-primary-foreground/70" : "text-muted-foreground"
                  )}>
                    {item.description}
                  </div>
                </div>
              </Link>
            );
          })}
        </nav>

        {/* User Profile Section */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-border">
          <div className="flex items-center gap-3 p-3 rounded-lg bg-accent/50 hover:bg-accent transition-colors cursor-pointer">
            <div className="flex items-center justify-center w-8 h-8 bg-primary rounded-full">
              <User className="w-4 h-4 text-primary-foreground" />
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-foreground truncate">
                User Profile
              </div>
              <div className="text-xs text-muted-foreground">
                Manage account
              </div>
            </div>
            <Settings className="w-4 h-4 text-muted-foreground" />
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="pl-64">
        {/* Top Header */}
        <header className="sticky top-0 z-40 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b border-border">
          <div className="flex items-center justify-between px-6 py-4">
            <div className="flex items-center gap-4">
              <h2 className="text-xl font-semibold text-foreground">
                {navigationItems.find(item => isActive(item.href))?.name || 'AI Characters'}
              </h2>
            </div>
            <div className="flex items-center gap-2">
              <Button variant="outline" size="sm">
                <Plus className="w-4 h-4 mr-2" />
                Quick Create
              </Button>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default Layout;
