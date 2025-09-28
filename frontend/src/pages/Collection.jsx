import React, { useState } from 'react';
import { 
  Search, 
  Filter, 
  Star, 
  Heart, 
  MessageCircle, 
  Edit,
  Trash2,
  Plus,
  Grid3X3,
  List,
  MoreVertical,
  Eye,
  Share
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const Collection = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedTab, setSelectedTab] = useState('all'); // 'all', 'created', 'favorites'
  const [viewMode, setViewMode] = useState('grid'); // 'grid' or 'list'
  const [sortBy, setSortBy] = useState('recent'); // 'recent', 'name', 'rating', 'chats'

  // Mock data for demonstration
  const characters = [
    {
      id: 1,
      name: 'Elara the Wise',
      description: 'Ancient mage with vast knowledge of mystical arts and magical lore. Specializes in spell crafting and ancient wisdom.',
      avatar: '🧙‍♀️',
      category: 'roleplay',
      rating: 4.8,
      chatCount: 1240,
      favoriteCount: 89,
      tags: ['Magic', 'Fantasy', 'Wisdom'],
      isOwned: true,
      isFavorite: true,
      lastChatTime: '2 hours ago',
      createdAt: '2024-01-15',
      status: 'public'
    },
    {
      id: 2,
      name: 'Tech Guru Alex',
      description: 'AI assistant specialized in programming, technology trends, and software development.',
      avatar: '🤖',
      category: 'assistant',
      rating: 4.9,
      chatCount: 2156,
      favoriteCount: 156,
      tags: ['Programming', 'Technology', 'AI'],
      isOwned: true,
      isFavorite: false,
      lastChatTime: '1 day ago',
      createdAt: '2024-01-10',
      status: 'public'
    },
    {
      id: 3,
      name: 'Luna the Artist',
      description: 'Creative companion for artistic inspiration, design guidance, and visual storytelling.',
      avatar: '🎨',
      category: 'creative',
      rating: 4.7,
      chatCount: 892,
      favoriteCount: 67,
      tags: ['Art', 'Design', 'Creativity'],
      isOwned: false,
      isFavorite: true,
      lastChatTime: '3 days ago',
      createdAt: '2024-01-08',
      status: 'public'
    },
    {
      id: 4,
      name: 'My Personal Assistant',
      description: 'Custom AI assistant tailored to my specific needs and preferences.',
      avatar: '🤵',
      category: 'assistant',
      rating: 0,
      chatCount: 45,
      favoriteCount: 0,
      tags: ['Personal', 'Custom', 'Private'],
      isOwned: true,
      isFavorite: false,
      lastChatTime: '1 week ago',
      createdAt: '2024-01-20',
      status: 'private'
    }
  ];

  const tabs = [
    { id: 'all', name: 'All Characters', count: characters.length },
    { id: 'created', name: 'Created by Me', count: characters.filter(c => c.isOwned).length },
    { id: 'favorites', name: 'Favorites', count: characters.filter(c => c.isFavorite).length }
  ];

  const filteredCharacters = characters.filter(character => {
    const matchesSearch = character.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         character.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         character.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()));
    
    let matchesTab = true;
    if (selectedTab === 'created') matchesTab = character.isOwned;
    if (selectedTab === 'favorites') matchesTab = character.isFavorite;
    
    return matchesSearch && matchesTab;
  });

  const sortedCharacters = [...filteredCharacters].sort((a, b) => {
    switch (sortBy) {
      case 'name':
        return a.name.localeCompare(b.name);
      case 'rating':
        return b.rating - a.rating;
      case 'chats':
        return b.chatCount - a.chatCount;
      case 'recent':
      default:
        return new Date(b.createdAt) - new Date(a.createdAt);
    }
  });

  const CharacterCard = ({ character, isListView = false }) => (
    <Card className={cn(
      "hover:shadow-lg transition-all duration-200 cursor-pointer border-border/50 group",
      isListView ? "hover:scale-100" : "hover:scale-105"
    )}>
      <CardContent className={cn("p-6", isListView && "flex items-center gap-6")}>
        <div className={cn("flex items-start gap-4", isListView && "flex-shrink-0")}>
          <div className="relative">
            <div className="text-4xl">{character.avatar}</div>
            {character.isOwned && (
              <div className="absolute -top-1 -right-1 w-4 h-4 bg-primary rounded-full flex items-center justify-center">
                <Edit className="w-2 h-2 text-primary-foreground" />
              </div>
            )}
          </div>
          <div className={cn("flex-1 min-w-0", !isListView && "")}>
            <div className="flex items-center gap-2 mb-2">
              <h3 className="font-semibold text-foreground truncate">{character.name}</h3>
              {character.isFavorite && (
                <Heart className="w-4 h-4 text-red-500 fill-current" />
              )}
              <Badge variant={character.status === 'public' ? 'default' : 'secondary'} className="text-xs">
                {character.status}
              </Badge>
            </div>
            <p className={cn(
              "text-sm text-muted-foreground mb-3",
              isListView ? "line-clamp-2" : "line-clamp-3"
            )}>
              {character.description}
            </p>
            <div className="flex flex-wrap gap-1 mb-3">
              {character.tags.slice(0, isListView ? 2 : 3).map((tag) => (
                <Badge key={tag} variant="outline" className="text-xs">
                  {tag}
                </Badge>
              ))}
            </div>
          </div>
        </div>
        
        <div className={cn(
          "space-y-3",
          isListView && "flex-shrink-0 w-64 space-y-2"
        )}>
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-1">
              {character.rating > 0 ? (
                <>
                  <Star className="w-4 h-4 text-yellow-500 fill-current" />
                  <span className="font-medium text-foreground">{character.rating}</span>
                </>
              ) : (
                <span className="text-muted-foreground">No ratings</span>
              )}
            </div>
            <div className="flex items-center gap-3 text-muted-foreground">
              <div className="flex items-center gap-1">
                <MessageCircle className="w-4 h-4" />
                <span>{character.chatCount}</span>
              </div>
              <div className="flex items-center gap-1">
                <Heart className="w-4 h-4" />
                <span>{character.favoriteCount}</span>
              </div>
            </div>
          </div>
          <div className="text-xs text-muted-foreground">
            Last chat: {character.lastChatTime}
          </div>
          <div className="flex gap-2">
            <Button size="sm" className="flex-1">
              <MessageCircle className="w-4 h-4 mr-2" />
              Chat
            </Button>
            <Button size="sm" variant="outline" className="opacity-0 group-hover:opacity-100 transition-opacity">
              <MoreVertical className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">My Collection</h1>
          <p className="text-muted-foreground">Manage your AI characters and favorites</p>
        </div>
        <Button>
          <Plus className="w-4 h-4 mr-2" />
          Create New Character
        </Button>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 bg-accent rounded-lg p-1">
        {tabs.map((tab) => (
          <Button
            key={tab.id}
            variant={selectedTab === tab.id ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setSelectedTab(tab.id)}
            className="flex-1"
          >
            {tab.name}
            <Badge variant="secondary" className="ml-2 text-xs">
              {tab.count}
            </Badge>
          </Button>
        ))}
      </div>

      {/* Search and Controls */}
      <div className="flex flex-col sm:flex-row gap-4">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
          <Input
            placeholder="Search your characters..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="pl-10"
          />
        </div>
        <div className="flex gap-2">
          <Button
            variant={viewMode === 'grid' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setViewMode('grid')}
          >
            <Grid3X3 className="w-4 h-4" />
          </Button>
          <Button
            variant={viewMode === 'list' ? 'default' : 'outline'}
            size="sm"
            onClick={() => setViewMode('list')}
          >
            <List className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* Sort Options */}
      <div className="flex items-center justify-between">
        <div className="text-sm text-muted-foreground">
          Showing {sortedCharacters.length} characters
        </div>
        <div className="flex items-center gap-2">
          <span className="text-sm text-muted-foreground">Sort by:</span>
          <Button
            variant={sortBy === 'recent' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setSortBy('recent')}
          >
            Recent
          </Button>
          <Button
            variant={sortBy === 'name' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setSortBy('name')}
          >
            Name
          </Button>
          <Button
            variant={sortBy === 'rating' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setSortBy('rating')}
          >
            <Star className="w-4 h-4 mr-1" />
            Rating
          </Button>
          <Button
            variant={sortBy === 'chats' ? 'default' : 'ghost'}
            size="sm"
            onClick={() => setSortBy('chats')}
          >
            <MessageCircle className="w-4 h-4 mr-1" />
            Chats
          </Button>
        </div>
      </div>

      {/* Characters Grid/List */}
      {sortedCharacters.length > 0 ? (
        <div className={cn(
          "gap-6",
          viewMode === 'grid' 
            ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3" 
            : "space-y-4"
        )}>
          {sortedCharacters.map((character) => (
            <CharacterCard 
              key={character.id} 
              character={character} 
              isListView={viewMode === 'list'}
            />
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <div className="text-6xl mb-4">
            {selectedTab === 'favorites' ? '💝' : selectedTab === 'created' ? '🎭' : '📚'}
          </div>
          <h3 className="text-lg font-semibold text-foreground mb-2">
            {selectedTab === 'favorites' 
              ? 'No favorite characters yet' 
              : selectedTab === 'created' 
                ? 'No characters created yet'
                : 'No characters found'
            }
          </h3>
          <p className="text-muted-foreground mb-4">
            {selectedTab === 'favorites' 
              ? 'Start exploring and add characters to your favorites'
              : selectedTab === 'created' 
                ? 'Create your first AI character to get started'
                : 'Try adjusting your search terms'
            }
          </p>
          <div className="flex gap-2 justify-center">
            {selectedTab === 'created' && (
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                Create Character
              </Button>
            )}
            {selectedTab === 'favorites' && (
              <Button variant="outline">
                <Search className="w-4 h-4 mr-2" />
                Discover Characters
              </Button>
            )}
            {searchQuery && (
              <Button variant="outline" onClick={() => setSearchQuery('')}>
                Clear Search
              </Button>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default Collection;
