import React, { useState } from 'react';
import { 
  ArrowLeft, 
  ArrowRight, 
  Upload, 
  FileText, 
  Image, 
  Sparkles,
  Check,
  AlertCircle,
  Plus,
  X
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { cn } from '@/lib/utils';

const CreateCharacter = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const [formData, setFormData] = useState({
    // Basic Info
    name: '',
    description: '',
    category: '',
    tags: [],
    
    // Personality
    systemPrompt: '',
    personality: '',
    expertise: '',
    
    // Appearance
    avatar: '',
    customAvatar: null,
    
    // Knowledge Base
    documents: [],
    
    // Settings
    isPublic: true,
    allowRating: true
  });

  const steps = [
    {
      id: 1,
      title: 'Basic Information',
      description: 'Name, description, and category',
      icon: FileText
    },
    {
      id: 2,
      title: 'Personality & Behavior',
      description: 'Define how your character thinks and responds',
      icon: Sparkles
    },
    {
      id: 3,
      title: 'Appearance',
      description: 'Choose or upload an avatar',
      icon: Image
    },
    {
      id: 4,
      title: 'Knowledge Base',
      description: 'Upload documents for RAG capabilities',
      icon: Upload
    },
    {
      id: 5,
      title: 'Review & Create',
      description: 'Final review and publish settings',
      icon: Check
    }
  ];

  const categories = [
    'Assistant', 'Creative', 'Educational', 'Entertainment', 'Roleplay', 'Professional'
  ];

  const avatarOptions = [
    '🤖', '👨‍💼', '👩‍💼', '👨‍🔬', '👩‍🔬', '👨‍🎨', '👩‍🎨', 
    '🧙‍♂️', '🧙‍♀️', '👨‍🍳', '👩‍🍳', '👨‍⚕️', '👩‍⚕️', '🦸‍♂️', '🦸‍♀️'
  ];

  const handleInputChange = (field, value) => {
    setFormData(prev => ({
      ...prev,
      [field]: value
    }));
  };

  const handleTagAdd = (tag) => {
    if (tag && !formData.tags.includes(tag)) {
      handleInputChange('tags', [...formData.tags, tag]);
    }
  };

  const handleTagRemove = (tagToRemove) => {
    handleInputChange('tags', formData.tags.filter(tag => tag !== tagToRemove));
  };

  const nextStep = () => {
    if (currentStep < steps.length) {
      setCurrentStep(currentStep + 1);
    }
  };

  const prevStep = () => {
    if (currentStep > 1) {
      setCurrentStep(currentStep - 1);
    }
  };

  const progress = (currentStep / steps.length) * 100;

  const renderStepContent = () => {
    switch (currentStep) {
      case 1:
        return (
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Character Name *
              </label>
              <Input
                placeholder="Enter your character's name"
                value={formData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Description *
              </label>
              <Textarea
                placeholder="Describe your character's role, expertise, and what makes them unique..."
                value={formData.description}
                onChange={(e) => handleInputChange('description', e.target.value)}
                rows={4}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Category *
              </label>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
                {categories.map((category) => (
                  <Button
                    key={category}
                    variant={formData.category === category ? 'default' : 'outline'}
                    onClick={() => handleInputChange('category', category)}
                    className="justify-start"
                  >
                    {category}
                  </Button>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Tags
              </label>
              <div className="space-y-2">
                <Input
                  placeholder="Add tags (press Enter to add)"
                  onKeyPress={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      handleTagAdd(e.target.value.trim());
                      e.target.value = '';
                    }
                  }}
                />
                <div className="flex flex-wrap gap-2">
                  {formData.tags.map((tag) => (
                    <Badge key={tag} variant="secondary" className="flex items-center gap-1">
                      {tag}
                      <X 
                        className="w-3 h-3 cursor-pointer" 
                        onClick={() => handleTagRemove(tag)}
                      />
                    </Badge>
                  ))}
                </div>
              </div>
            </div>
          </div>
        );

      case 2:
        return (
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                System Prompt *
              </label>
              <Textarea
                placeholder="You are a helpful AI assistant who..."
                value={formData.systemPrompt}
                onChange={(e) => handleInputChange('systemPrompt', e.target.value)}
                rows={6}
              />
              <p className="text-sm text-muted-foreground mt-1">
                This defines your character's core behavior and role. Be specific about their personality, expertise, and how they should respond.
              </p>
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Personality Traits
              </label>
              <Textarea
                placeholder="Friendly, knowledgeable, patient, creative..."
                value={formData.personality}
                onChange={(e) => handleInputChange('personality', e.target.value)}
                rows={3}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-foreground mb-2">
                Areas of Expertise
              </label>
              <Textarea
                placeholder="Programming, web development, AI, machine learning..."
                value={formData.expertise}
                onChange={(e) => handleInputChange('expertise', e.target.value)}
                rows={3}
              />
            </div>
          </div>
        );

      case 3:
        return (
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-foreground mb-4">
                Choose an Avatar
              </label>
              <div className="grid grid-cols-5 md:grid-cols-8 gap-3">
                {avatarOptions.map((emoji) => (
                  <Button
                    key={emoji}
                    variant={formData.avatar === emoji ? 'default' : 'outline'}
                    onClick={() => handleInputChange('avatar', emoji)}
                    className="aspect-square text-2xl p-0"
                  >
                    {emoji}
                  </Button>
                ))}
              </div>
            </div>

            <div className="text-center">
              <div className="text-muted-foreground mb-2">or</div>
              <Button variant="outline" className="w-full">
                <Upload className="w-4 h-4 mr-2" />
                Upload Custom Avatar
              </Button>
              <p className="text-sm text-muted-foreground mt-2">
                Upload a custom image (PNG, JPG, max 2MB)
              </p>
            </div>

            {formData.avatar && (
              <div className="text-center">
                <div className="text-6xl mb-2">{formData.avatar}</div>
                <p className="text-sm text-muted-foreground">Selected Avatar</p>
              </div>
            )}
          </div>
        );

      case 4:
        return (
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-foreground mb-2">Knowledge Base Documents</h3>
              <p className="text-muted-foreground mb-4">
                Upload documents that your character can reference during conversations. These will be used for Retrieval-Augmented Generation (RAG).
              </p>
            </div>

            <div className="border-2 border-dashed border-border rounded-lg p-8 text-center">
              <Upload className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
              <h4 className="text-lg font-medium text-foreground mb-2">Upload Documents</h4>
              <p className="text-muted-foreground mb-4">
                Drag and drop files here, or click to browse
              </p>
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                Add Documents
              </Button>
              <p className="text-sm text-muted-foreground mt-2">
                Supported formats: PDF, TXT, DOCX (max 10MB each)
              </p>
            </div>

            {formData.documents.length > 0 && (
              <div>
                <h4 className="font-medium text-foreground mb-2">Uploaded Documents</h4>
                <div className="space-y-2">
                  {formData.documents.map((doc, index) => (
                    <div key={index} className="flex items-center justify-between p-3 bg-accent rounded-lg">
                      <div className="flex items-center gap-2">
                        <FileText className="w-4 h-4 text-muted-foreground" />
                        <span className="text-sm font-medium">{doc.name}</span>
                        <Badge variant="outline" className="text-xs">{doc.size}</Badge>
                      </div>
                      <Button variant="ghost" size="sm">
                        <X className="w-4 h-4" />
                      </Button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        );

      case 5:
        return (
          <div className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold text-foreground mb-4">Review Your Character</h3>
            </div>

            <Card>
              <CardContent className="p-6">
                <div className="flex items-start gap-4 mb-4">
                  <div className="text-4xl">{formData.avatar}</div>
                  <div className="flex-1">
                    <h4 className="text-xl font-semibold text-foreground">{formData.name}</h4>
                    <p className="text-muted-foreground mb-2">{formData.description}</p>
                    <div className="flex flex-wrap gap-1">
                      <Badge variant="outline">{formData.category}</Badge>
                      {formData.tags.map((tag) => (
                        <Badge key={tag} variant="secondary">{tag}</Badge>
                      ))}
                    </div>
                  </div>
                </div>
                
                <div className="space-y-3 text-sm">
                  <div>
                    <span className="font-medium text-foreground">System Prompt:</span>
                    <p className="text-muted-foreground mt-1 line-clamp-3">{formData.systemPrompt}</p>
                  </div>
                  <div>
                    <span className="font-medium text-foreground">Documents:</span>
                    <span className="text-muted-foreground ml-2">{formData.documents.length} files uploaded</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            <div className="space-y-4">
              <h4 className="font-medium text-foreground">Publishing Settings</h4>
              <div className="space-y-3">
                <label className="flex items-center gap-2">
                  <input 
                    type="checkbox" 
                    checked={formData.isPublic}
                    onChange={(e) => handleInputChange('isPublic', e.target.checked)}
                    className="rounded"
                  />
                  <span className="text-sm">Make this character public</span>
                </label>
                <label className="flex items-center gap-2">
                  <input 
                    type="checkbox" 
                    checked={formData.allowRating}
                    onChange={(e) => handleInputChange('allowRating', e.target.checked)}
                    className="rounded"
                  />
                  <span className="text-sm">Allow users to rate this character</span>
                </label>
              </div>
            </div>
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Progress Header */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h1 className="text-2xl font-bold text-foreground">Create New Character</h1>
          <div className="text-sm text-muted-foreground">
            Step {currentStep} of {steps.length}
          </div>
        </div>
        <Progress value={progress} className="w-full" />
      </div>

      {/* Steps Navigation */}
      <div className="flex items-center justify-between">
        {steps.map((step, index) => {
          const Icon = step.icon;
          const isActive = currentStep === step.id;
          const isCompleted = currentStep > step.id;
          
          return (
            <div key={step.id} className="flex items-center">
              <div className={cn(
                "flex items-center justify-center w-10 h-10 rounded-full border-2 transition-colors",
                isActive && "border-primary bg-primary text-primary-foreground",
                isCompleted && "border-green-500 bg-green-500 text-white",
                !isActive && !isCompleted && "border-border text-muted-foreground"
              )}>
                {isCompleted ? (
                  <Check className="w-5 h-5" />
                ) : (
                  <Icon className="w-5 h-5" />
                )}
              </div>
              {index < steps.length - 1 && (
                <div className={cn(
                  "w-16 h-0.5 mx-2",
                  isCompleted ? "bg-green-500" : "bg-border"
                )} />
              )}
            </div>
          );
        })}
      </div>

      {/* Step Content */}
      <Card>
        <CardHeader>
          <CardTitle>{steps[currentStep - 1].title}</CardTitle>
          <CardDescription>{steps[currentStep - 1].description}</CardDescription>
        </CardHeader>
        <CardContent>
          {renderStepContent()}
        </CardContent>
      </Card>

      {/* Navigation Buttons */}
      <div className="flex items-center justify-between">
        <Button 
          variant="outline" 
          onClick={prevStep}
          disabled={currentStep === 1}
        >
          <ArrowLeft className="w-4 h-4 mr-2" />
          Previous
        </Button>
        
        {currentStep === steps.length ? (
          <Button className="bg-green-600 hover:bg-green-700">
            <Sparkles className="w-4 h-4 mr-2" />
            Create Character
          </Button>
        ) : (
          <Button onClick={nextStep}>
            Next
            <ArrowRight className="w-4 h-4 ml-2" />
          </Button>
        )}
      </div>
    </div>
  );
};

export default CreateCharacter;
