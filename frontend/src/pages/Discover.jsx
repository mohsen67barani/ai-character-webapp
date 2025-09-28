import React, { useState } from 'react';
import { 
  Search, 
  Filter, 
  Star, 
  Heart, 
  MessageCircle, 
  Users,
  Sparkles,
  TrendingUp,
  Clock,
  Grid3X3,
  List
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const Discover = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [viewMode, setViewMode] = useState('grid'); // 'grid' or 'list'
  const [sortBy, setSortBy] = useState('popular'); // 'popular', 'newest', 'rating'

  // Mock data for demonstration
  const categories = [
    { id: 'all', name: 'All Characters', count: 156 },
    { id: 'assistant', name: 'Assistants', count: 45 },
    { id: 'creative', name: 'Creative', count: 32 },
    { id: 'educational', name: 'Educational', count: 28 },
    { id: 'entertainment', name: 'Entertainment', count: 25 },
    { id: 'roleplay', name: 'Roleplay', count: 26 }
  ];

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
      tags: ['Magic', 'Fantasy', 'Wisdom', 'Storytelling'],
      creator: 'MysticMaker',
      isNew: false,
      isTrending: true
    },
    {
      id: 2,
      name: 'Tech Guru Alex',
      description: 'AI assistant specialized in programming, technology trends, and software development. Always up-to-date with the latest tech.',
      avatar: '🤖',
      category: 'assistant',
      rating: 4.9,
      chatCount: 2156,
      favoriteCount: 156,
      tags: ['Programming', 'Technology', 'AI', 'Development'],
      creator: 'CodeCrafter',
      isNew: false,
      isTrending: true
    },
    {
      id: 3,
      name: 'Luna the Artist',
      description: 'Creative companion for artistic inspiration, design guidance, and visual storytelling. Passionate about all forms of art.',
      avatar: '🎨',
      category: 'creative',
      rating: 4.7,
      chatCount: 892,
      favoriteCount: 67,
      tags: ['Art', 'Design', 'Creativity', 'Inspiration'],
      creator: 'ArtisticSoul',
      isNew: true,
      isTrending: false
    },
    {
      id: 4,
      name: 'Professor Newton',
      description: 'Educational mentor specializing in physics, mathematics, and scientific research. Makes complex concepts easy to understand.',
      avatar: '👨‍🔬',
      category: 'educational',
      rating: 4.6,
      chatCount: 756,
      favoriteCount: 43,
      tags: ['Science', 'Physics', 'Math', 'Education'],
      creator: 'ScienceTeacher',
      isNew: false,
      isTrending: false
    },
    {
      id: 5,
      name: 'Captain Stardust',
      description: 'Space explorer and adventure guide for interstellar journeys. Expert in cosmic phenomena and alien cultures.',
      avatar: '🚀',
      category: 'entertainment',
      rating: 4.5,
      chatCount: 634,
      favoriteCount: 52,
      tags: ['Space', 'Adventure', 'Sci-Fi', 'Exploration'],
      creator: 'SpaceExplorer',
      isNew: true,
      isTrending: false
    },
    {
      id: 6,
      name: 'Chef Bella',
      description: 'Culinary expert and cooking instructor. Specializes in international cuisine and healthy meal planning.',
      avatar: '👩‍🍳',
      category: 'assistant',
      rating: 4.4,
      chatCount: 445,
      favoriteCount: 38,
      tags: ['Cooking', 'Recipes', 'Nutrition', 'Food'],
      creator: 'FoodLover',
      isNew: false,
      isTrending: false
    }
  ];

  const filteredCharacters = characters.filter(character => {
    const matchesSearch = character.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         character.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
                         character.tags.some(tag => tag.toLowerCase().includes(searchQuery.toLowerCase()));
    const matchesCategory = selectedCategory === 'all' || character.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  const sortedCharacters = [...filteredCharacters].sort((a, b) => {
    switch (sortBy) {
      case 'newest':
        return b.isNew - a.isNew;
      case 'rating':
        return b.rating - a.rating;
      case 'popular':
      default:
        return b.chatCount - a.chatCount;
    }
  });

  const CharacterCard = ({ character, isListView = false }) => (
    <Card className={cn(
      "hover:shadow-lg transition-all duration-200 hover:scale-105 cursor-pointer border-border/50",
      isListView && "hover:scale-100"
    )}>
      <CardContent className={cn("p-6", isListView && "flex items-center gap-6")}>
        <div className={cn("flex items-start gap-4", isListView && "flex-shrink-0")}>
          <div className="text-4xl">{character.avatar}</div>
          <div className={cn("flex-1 min-w-0", !isListView && "")}>
            <div className="flex items-center gap-2 mb-2">
              <h3 className="font-semibold text-foreground truncate">{character.name}</h3>
              {character.isNew && (
                <Badge variant="secondary" className="text-xs">
                  <Sparkles className="w-3 h-3 mr-1" />
                  New
                </Badge>
              )}
              {character.isTrending && (
                <Badge variant="outline" className="text-xs">
                  <TrendingUp className="w-3 h-3 mr-1" />
                  Trending
                </Badge>
              )}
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
              {character.tags.length > (isListView ? 2 : 3) && (
                <Badge variant="outline" className="text-xs">
                  +{character.tags.length - (isListView ? 2 : 3)}
                </Badge>
              )}
            </div>
          </div>
        </div>
        
        <div className={cn(
          "space-y-3",
          isListView && "flex-shrink-0 w-48 space-y-2"
        )}>
          <div className="flex items-center justify-between text-sm">
            <div className="flex items-center gap-1">
              <Star className="w-4 h-4 text-yellow-500 fill-current" />
              <span className="font-medium text-foreground">{character.rating}</span>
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
            by {character.creator}
          </div>
          <div className="flex gap-2">
            <Button size="sm" className="flex-1">
              <MessageCircle className="w-4 h-4 mr-2" />
              Chat
            </Button>
            <Button size="sm" variant="outline">
              <Heart className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );

  return (
    <div className="space-y-6">
      {/* Search and Filters */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-muted-foreground" />
            <Input
              placeholder="Search characters, tags, or descriptions..."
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

        {/* Categories */}
        <div className="flex flex-wrap gap-2">
          {categories.map((category) => (
            <Button
              key={category.id}
              variant={selectedCategory === category.id ? 'default' : 'outline'}
              size="sm"
              onClick={() => setSelectedCategory(category.id)}
              className="text-sm"
            >
              {category.name}
              <Badge variant="secondary" className="ml-2 text-xs">
                {category.count}
              </Badge>
            </Button>
          ))}
        </div>

        {/* Sort Options */}
        <div className="flex items-center justify-between">
          <div className="text-sm text-muted-foreground">
            Showing {sortedCharacters.length} characters
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm text-muted-foreground">Sort by:</span>
            <Button
              variant={sortBy === 'popular' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSortBy('popular')}
            >
              Popular
            </Button>
            <Button
              variant={sortBy === 'newest' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSortBy('newest')}
            >
              <Clock className="w-4 h-4 mr-1" />
              Newest
            </Button>
            <Button
              variant={sortBy === 'rating' ? 'default' : 'ghost'}
              size="sm"
              onClick={() => setSortBy('rating')}
            >
              <Star className="w-4 h-4 mr-1" />
              Rating
            </Button>
          </div>
        </div>
      </div>

      {/* Characters Grid/List */}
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

      {/* Empty State */}
      {sortedCharacters.length === 0 && (
        <div className="text-center py-12">
          <div className="text-6xl mb-4">🔍</div>
          <h3 className="text-lg font-semibold text-foreground mb-2">No characters found</h3>
          <p className="text-muted-foreground mb-4">
            Try adjusting your search terms or filters
          </p>
          <Button variant="outline" onClick={() => {
            setSearchQuery('');
            setSelectedCategory('all');
          }}>
            Clear Filters
          </Button>
        </div>
      )}
    </div>
  );
};

export default Discover;
