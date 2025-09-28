import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, 
  Image, 
  Paperclip, 
  MoreVertical, 
  Star, 
  Heart,
  Copy,
  Download,
  Loader2,
  Bot,
  User
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const Chat = () => {
  const [selectedCharacter, setSelectedCharacter] = useState(null);
  const [message, setMessage] = useState('');
  const [isTyping, setIsTyping] = useState(false);
  const [messages, setMessages] = useState([]);
  const messagesEndRef = useRef(null);

  // Mock data for demonstration
  const characters = [
    {
      id: 1,
      name: 'Elara the Wise',
      avatar: '🧙‍♀️',
      status: 'online',
      lastMessage: 'I can help you with magical knowledge...',
      lastMessageTime: '2 min ago',
      unreadCount: 0
    },
    {
      id: 2,
      name: 'Tech Guru Alex',
      avatar: '🤖',
      status: 'online',
      lastMessage: 'Let me help you debug that code...',
      lastMessageTime: '1 hour ago',
      unreadCount: 2
    },
    {
      id: 3,
      name: 'Luna the Artist',
      avatar: '🎨',
      status: 'away',
      lastMessage: 'Here\'s some creative inspiration for you!',
      lastMessageTime: '3 hours ago',
      unreadCount: 0
    }
  ];

  const mockMessages = [
    {
      id: 1,
      sender: 'character',
      content: 'Greetings, traveler! I am Elara, a keeper of ancient wisdom and magical knowledge. How may I assist you on your journey today?',
      timestamp: new Date(Date.now() - 1000 * 60 * 30),
      type: 'text'
    },
    {
      id: 2,
      sender: 'user',
      content: 'Hi Elara! I\'m interested in learning about different types of magic spells. Can you tell me about elemental magic?',
      timestamp: new Date(Date.now() - 1000 * 60 * 25),
      type: 'text'
    },
    {
      id: 3,
      sender: 'character',
      content: 'Ah, elemental magic! One of the fundamental schools of magical arts. There are four primary elements: Fire, Water, Earth, and Air. Each element has its own unique properties and applications...',
      timestamp: new Date(Date.now() - 1000 * 60 * 20),
      type: 'text'
    },
    {
      id: 4,
      sender: 'character',
      content: 'Let me show you a visualization of a fire spell in action.',
      timestamp: new Date(Date.now() - 1000 * 60 * 18),
      type: 'text'
    },
    {
      id: 5,
      sender: 'character',
      content: 'https://example.com/fire-spell-image.jpg',
      timestamp: new Date(Date.now() - 1000 * 60 * 17),
      type: 'image',
      imageUrl: 'https://via.placeholder.com/400x300/ff6b35/ffffff?text=Fire+Spell+Visualization'
    },
    {
      id: 6,
      sender: 'user',
      content: 'That\'s amazing! Can you show me a water spell too?',
      timestamp: new Date(Date.now() - 1000 * 60 * 15),
      type: 'text'
    },
    {
      id: 7,
      sender: 'character',
      content: 'Of course! Water magic is known for its healing and protective properties. I\'m generating an image of a water healing spell for you...',
      timestamp: new Date(Date.now() - 1000 * 60 * 10),
      type: 'text'
    }
  ];

  useEffect(() => {
    if (characters.length > 0 && !selectedCharacter) {
      setSelectedCharacter(characters[0]);
      setMessages(mockMessages);
    }
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSendMessage = () => {
    if (!message.trim()) return;

    const newMessage = {
      id: messages.length + 1,
      sender: 'user',
      content: message,
      timestamp: new Date(),
      type: 'text'
    };

    setMessages(prev => [...prev, newMessage]);
    setMessage('');
    setIsTyping(true);

    // Simulate AI response
    setTimeout(() => {
      const aiResponse = {
        id: messages.length + 2,
        sender: 'character',
        content: 'Thank you for your message! I\'m processing your request and will respond shortly with helpful information.',
        timestamp: new Date(),
        type: 'text'
      };
      setMessages(prev => [...prev, aiResponse]);
      setIsTyping(false);
    }, 2000);
  };

  const formatTime = (timestamp) => {
    return new Intl.DateTimeFormat('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    }).format(timestamp);
  };

  const MessageBubble = ({ message }) => {
    const isUser = message.sender === 'user';
    
    return (
      <div className={cn(
        "flex gap-3 mb-4",
        isUser ? "flex-row-reverse" : "flex-row"
      )}>
        <div className={cn(
          "flex items-center justify-center w-8 h-8 rounded-full flex-shrink-0",
          isUser ? "bg-primary text-primary-foreground" : "bg-accent"
        )}>
          {isUser ? (
            <User className="w-4 h-4" />
          ) : (
            <span className="text-sm">{selectedCharacter?.avatar}</span>
          )}
        </div>
        
        <div className={cn(
          "max-w-[70%] space-y-1",
          isUser ? "items-end" : "items-start"
        )}>
          <div className={cn(
            "rounded-2xl px-4 py-2 break-words",
            isUser 
              ? "bg-primary text-primary-foreground ml-auto" 
              : "bg-accent text-accent-foreground"
          )}>
            {message.type === 'image' ? (
              <div className="space-y-2">
                <img 
                  src={message.imageUrl} 
                  alt="Generated content"
                  className="rounded-lg max-w-full h-auto"
                />
                <div className="flex gap-2">
                  <Button size="sm" variant="ghost" className="h-6 px-2">
                    <Download className="w-3 h-3" />
                  </Button>
                  <Button size="sm" variant="ghost" className="h-6 px-2">
                    <Heart className="w-3 h-3" />
                  </Button>
                </div>
              </div>
            ) : (
              <p className="text-sm leading-relaxed">{message.content}</p>
            )}
          </div>
          <div className={cn(
            "text-xs text-muted-foreground px-2",
            isUser ? "text-right" : "text-left"
          )}>
            {formatTime(message.timestamp)}
          </div>
        </div>
      </div>
    );
  };

  return (
    <div className="flex h-[calc(100vh-8rem)] bg-background rounded-lg border border-border overflow-hidden">
      {/* Characters Sidebar */}
      <div className="w-80 border-r border-border flex flex-col">
        <div className="p-4 border-b border-border">
          <h2 className="font-semibold text-foreground">Conversations</h2>
          <p className="text-sm text-muted-foreground">Your active chats</p>
        </div>
        
        <div className="flex-1 overflow-y-auto">
          {characters.map((character) => (
            <div
              key={character.id}
              onClick={() => {
                setSelectedCharacter(character);
                setMessages(mockMessages);
              }}
              className={cn(
                "p-4 border-b border-border cursor-pointer hover:bg-accent transition-colors",
                selectedCharacter?.id === character.id && "bg-accent"
              )}
            >
              <div className="flex items-center gap-3">
                <div className="relative">
                  <div className="text-2xl">{character.avatar}</div>
                  <div className={cn(
                    "absolute -bottom-1 -right-1 w-3 h-3 rounded-full border-2 border-background",
                    character.status === 'online' ? "bg-green-500" : "bg-gray-400"
                  )} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between">
                    <h3 className="font-medium text-foreground truncate">{character.name}</h3>
                    <span className="text-xs text-muted-foreground">{character.lastMessageTime}</span>
                  </div>
                  <p className="text-sm text-muted-foreground truncate">{character.lastMessage}</p>
                </div>
                {character.unreadCount > 0 && (
                  <Badge variant="default" className="text-xs">
                    {character.unreadCount}
                  </Badge>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Chat Area */}
      {selectedCharacter ? (
        <div className="flex-1 flex flex-col">
          {/* Chat Header */}
          <div className="p-4 border-b border-border bg-card">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="text-2xl">{selectedCharacter.avatar}</div>
                <div>
                  <h3 className="font-semibold text-foreground">{selectedCharacter.name}</h3>
                  <p className="text-sm text-muted-foreground flex items-center gap-1">
                    <div className={cn(
                      "w-2 h-2 rounded-full",
                      selectedCharacter.status === 'online' ? "bg-green-500" : "bg-gray-400"
                    )} />
                    {selectedCharacter.status}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <Button variant="ghost" size="sm">
                  <Star className="w-4 h-4" />
                </Button>
                <Button variant="ghost" size="sm">
                  <MoreVertical className="w-4 h-4" />
                </Button>
              </div>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            
            {isTyping && (
              <div className="flex gap-3 mb-4">
                <div className="flex items-center justify-center w-8 h-8 rounded-full bg-accent">
                  <span className="text-sm">{selectedCharacter.avatar}</span>
                </div>
                <div className="bg-accent text-accent-foreground rounded-2xl px-4 py-2">
                  <div className="flex items-center gap-1">
                    <Loader2 className="w-4 h-4 animate-spin" />
                    <span className="text-sm">Typing...</span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          {/* Message Input */}
          <div className="p-4 border-t border-border bg-card">
            <div className="flex items-center gap-2">
              <Button variant="ghost" size="sm">
                <Paperclip className="w-4 h-4" />
              </Button>
              <Button variant="ghost" size="sm">
                <Image className="w-4 h-4" />
              </Button>
              <div className="flex-1 relative">
                <Input
                  placeholder={`Message ${selectedCharacter.name}...`}
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyPress={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSendMessage();
                    }
                  }}
                  className="pr-12"
                />
                <Button 
                  size="sm" 
                  onClick={handleSendMessage}
                  disabled={!message.trim() || isTyping}
                  className="absolute right-1 top-1/2 transform -translate-y-1/2 h-8 w-8 p-0"
                >
                  <Send className="w-4 h-4" />
                </Button>
              </div>
            </div>
            <p className="text-xs text-muted-foreground mt-2">
              Press Enter to send, Shift+Enter for new line
            </p>
          </div>
        </div>
      ) : (
        <div className="flex-1 flex items-center justify-center">
          <div className="text-center">
            <div className="text-6xl mb-4">💬</div>
            <h3 className="text-lg font-semibold text-foreground mb-2">Select a conversation</h3>
            <p className="text-muted-foreground">Choose a character to start chatting</p>
          </div>
        </div>
      )}
    </div>
  );
};

export default Chat;
