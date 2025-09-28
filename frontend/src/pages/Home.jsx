import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Search, 
  Heart, 
  Plus, 
  MessageCircle, 
  TrendingUp,
  Users,
  Sparkles,
  ArrowRight,
  Star
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

const Home = () => {
  // Mock data for demonstration
  const stats = [
    {
      title: 'Characters Created',
      value: '12',
      change: '+3 this week',
      icon: Plus,
      color: 'text-blue-600'
    },
    {
      title: 'Conversations',
      value: '48',
      change: '+12 today',
      icon: MessageCircle,
      color: 'text-green-600'
    },
    {
      title: 'Favorites',
      value: '7',
      change: '+2 this week',
      icon: Heart,
      color: 'text-red-600'
    },
    {
      title: 'Discoveries',
      value: '156',
      change: '+24 this week',
      icon: Search,
      color: 'text-purple-600'
    }
  ];

  const recentCharacters = [
    {
      id: 1,
      name: 'Elara the Wise',
      description: 'Ancient mage with vast knowledge of mystical arts',
      avatar: '🧙‍♀️',
      lastChat: '2 hours ago',
      rating: 4.8,
      isOwned: true
    },
    {
      id: 2,
      name: 'Tech Guru Alex',
      description: 'AI assistant specialized in programming and technology',
      avatar: '🤖',
      lastChat: '1 day ago',
      rating: 4.9,
      isOwned: true
    },
    {
      id: 3,
      name: 'Luna the Artist',
      description: 'Creative companion for artistic inspiration and guidance',
      avatar: '🎨',
      lastChat: '3 days ago',
      rating: 4.7,
      isOwned: false
    }
  ];

  const quickActions = [
    {
      title: 'Discover New Characters',
      description: 'Explore the latest AI personalities created by the community',
      icon: Search,
      href: '/discover',
      color: 'bg-blue-500 hover:bg-blue-600'
    },
    {
      title: 'Create Character',
      description: 'Build your own AI character with unique personality and capabilities',
      icon: Plus,
      href: '/create',
      color: 'bg-green-500 hover:bg-green-600'
    },
    {
      title: 'Continue Chatting',
      description: 'Resume conversations with your favorite AI characters',
      icon: MessageCircle,
      href: '/chat',
      color: 'bg-purple-500 hover:bg-purple-600'
    }
  ];

  return (
    <div className="space-y-8">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-primary/10 via-primary/5 to-transparent rounded-xl p-6 border border-border">
        <div className="flex items-center gap-3 mb-4">
          <div className="flex items-center justify-center w-12 h-12 bg-primary rounded-xl">
            <Sparkles className="w-6 h-6 text-primary-foreground" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-foreground">Welcome back!</h1>
            <p className="text-muted-foreground">Ready to explore the world of AI characters?</p>
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {quickActions.map((action) => {
            const Icon = action.icon;
            return (
              <Link key={action.title} to={action.href}>
                <Card className="hover:shadow-md transition-all duration-200 hover:scale-105 cursor-pointer border-border/50">
                  <CardContent className="p-4">
                    <div className="flex items-start gap-3">
                      <div className={`flex items-center justify-center w-10 h-10 rounded-lg text-white ${action.color}`}>
                        <Icon className="w-5 h-5" />
                      </div>
                      <div className="flex-1">
                        <h3 className="font-semibold text-foreground mb-1">{action.title}</h3>
                        <p className="text-sm text-muted-foreground">{action.description}</p>
                      </div>
                      <ArrowRight className="w-4 h-4 text-muted-foreground" />
                    </div>
                  </CardContent>
                </Card>
              </Link>
            );
          })}
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon;
          return (
            <Card key={stat.title} className="border-border/50">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-muted-foreground">{stat.title}</p>
                    <p className="text-2xl font-bold text-foreground">{stat.value}</p>
                    <p className="text-xs text-muted-foreground flex items-center gap-1 mt-1">
                      <TrendingUp className="w-3 h-3" />
                      {stat.change}
                    </p>
                  </div>
                  <div className={`flex items-center justify-center w-12 h-12 rounded-xl bg-accent ${stat.color}`}>
                    <Icon className="w-6 h-6" />
                  </div>
                </div>
              </CardContent>
            </Card>
          );
        })}
      </div>

      {/* Recent Characters */}
      <div>
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-semibold text-foreground">Recent Characters</h2>
            <p className="text-muted-foreground">Your latest interactions and creations</p>
          </div>
          <Button variant="outline" asChild>
            <Link to="/collection">
              View All
              <ArrowRight className="w-4 h-4 ml-2" />
            </Link>
          </Button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {recentCharacters.map((character) => (
            <Card key={character.id} className="hover:shadow-md transition-all duration-200 hover:scale-105 cursor-pointer border-border/50">
              <CardContent className="p-6">
                <div className="flex items-start gap-4">
                  <div className="text-3xl">{character.avatar}</div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="font-semibold text-foreground truncate">{character.name}</h3>
                      {character.isOwned && (
                        <div className="flex items-center justify-center w-5 h-5 bg-primary rounded-full">
                          <Users className="w-3 h-3 text-primary-foreground" />
                        </div>
                      )}
                    </div>
                    <p className="text-sm text-muted-foreground mb-3 line-clamp-2">
                      {character.description}
                    </p>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-1">
                        <Star className="w-4 h-4 text-yellow-500 fill-current" />
                        <span className="text-sm font-medium text-foreground">{character.rating}</span>
                      </div>
                      <span className="text-xs text-muted-foreground">{character.lastChat}</span>
                    </div>
                  </div>
                </div>
                <div className="mt-4 pt-4 border-t border-border">
                  <Button size="sm" className="w-full">
                    <MessageCircle className="w-4 h-4 mr-2" />
                    Continue Chat
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
};

export default Home;
