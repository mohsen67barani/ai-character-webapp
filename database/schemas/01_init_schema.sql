-- AI Character Webapp Database Schema
-- PostgreSQL Database Schema for AI Character Management System

-- Enable UUID extension for generating unique identifiers
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table for authentication and user management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    avatar_url TEXT,
    bio TEXT,
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP WITH TIME ZONE
);

-- Categories for organizing characters
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    icon VARCHAR(10),
    color VARCHAR(7), -- Hex color code
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- AI Characters table - core entity
CREATE TABLE characters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    system_prompt TEXT NOT NULL,
    personality TEXT,
    expertise TEXT,
    avatar VARCHAR(10), -- Emoji or reference to uploaded image
    custom_avatar_url TEXT,
    category_id UUID REFERENCES categories(id),
    creator_id UUID REFERENCES users(id) ON DELETE CASCADE,
    
    -- Visibility and permissions
    is_public BOOLEAN DEFAULT true,
    allow_rating BOOLEAN DEFAULT true,
    allow_forking BOOLEAN DEFAULT true,
    
    -- Statistics
    chat_count INTEGER DEFAULT 0,
    favorite_count INTEGER DEFAULT 0,
    rating_sum INTEGER DEFAULT 0,
    rating_count INTEGER DEFAULT 0,
    
    -- Metadata
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Character tags for flexible categorization
CREATE TABLE character_tags (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    tag_name VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(character_id, tag_name)
);

-- User favorites for characters
CREATE TABLE user_favorites (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, character_id)
);

-- Character ratings by users
CREATE TABLE character_ratings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    review TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, character_id)
);

-- Chat sessions between users and characters
CREATE TABLE chat_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    title VARCHAR(200),
    is_active BOOLEAN DEFAULT true,
    message_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Individual messages within chat sessions
CREATE TABLE chat_messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    sender_type VARCHAR(20) CHECK (sender_type IN ('user', 'character')),
    content TEXT NOT NULL,
    message_type VARCHAR(20) DEFAULT 'text' CHECK (message_type IN ('text', 'image', 'file')),
    
    -- For image/file messages
    file_url TEXT,
    file_name VARCHAR(255),
    file_size INTEGER,
    file_type VARCHAR(50),
    
    -- Metadata
    is_edited BOOLEAN DEFAULT false,
    edited_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Knowledge base documents for RAG functionality
CREATE TABLE character_documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    file_name VARCHAR(255) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    file_path TEXT NOT NULL,
    file_size INTEGER,
    file_type VARCHAR(50),
    content_hash VARCHAR(64), -- SHA-256 hash for deduplication
    
    -- Processing status
    processing_status VARCHAR(20) DEFAULT 'pending' CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed')),
    processed_at TIMESTAMP WITH TIME ZONE,
    error_message TEXT,
    
    -- Metadata
    uploaded_by UUID REFERENCES users(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Generated images by characters (for image generation capability)
CREATE TABLE generated_images (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    message_id UUID REFERENCES chat_messages(id) ON DELETE CASCADE,
    
    -- Image details
    prompt TEXT NOT NULL,
    image_url TEXT NOT NULL,
    image_path TEXT,
    width INTEGER,
    height INTEGER,
    file_size INTEGER,
    
    -- Generation metadata
    model_used VARCHAR(100),
    generation_time_ms INTEGER,
    seed INTEGER,
    
    -- Status
    status VARCHAR(20) DEFAULT 'generating' CHECK (status IN ('generating', 'completed', 'failed')),
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tool usage logs for tracking character capabilities
CREATE TABLE tool_usage_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id) ON DELETE CASCADE,
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    message_id UUID REFERENCES chat_messages(id) ON DELETE CASCADE,
    
    tool_name VARCHAR(100) NOT NULL,
    tool_parameters JSONB,
    execution_time_ms INTEGER,
    status VARCHAR(20) CHECK (status IN ('success', 'failed', 'timeout')),
    error_message TEXT,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- User sessions for authentication
CREATE TABLE user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_token VARCHAR(255) UNIQUE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    ip_address INET,
    user_agent TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- System configuration and settings
CREATE TABLE system_settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key VARCHAR(100) UNIQUE NOT NULL,
    value TEXT,
    description TEXT,
    is_public BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance optimization
CREATE INDEX idx_characters_creator_id ON characters(creator_id);
CREATE INDEX idx_characters_category_id ON characters(category_id);
CREATE INDEX idx_characters_is_public ON characters(is_public);
CREATE INDEX idx_characters_created_at ON characters(created_at DESC);
CREATE INDEX idx_characters_rating ON characters((rating_sum::float / NULLIF(rating_count, 0)) DESC NULLS LAST);

CREATE INDEX idx_character_tags_character_id ON character_tags(character_id);
CREATE INDEX idx_character_tags_tag_name ON character_tags(tag_name);

CREATE INDEX idx_chat_sessions_user_id ON chat_sessions(user_id);
CREATE INDEX idx_chat_sessions_character_id ON chat_sessions(character_id);
CREATE INDEX idx_chat_sessions_updated_at ON chat_sessions(updated_at DESC);

CREATE INDEX idx_chat_messages_session_id ON chat_messages(session_id);
CREATE INDEX idx_chat_messages_created_at ON chat_messages(created_at);

CREATE INDEX idx_character_documents_character_id ON character_documents(character_id);
CREATE INDEX idx_character_documents_processing_status ON character_documents(processing_status);

CREATE INDEX idx_generated_images_character_id ON generated_images(character_id);
CREATE INDEX idx_generated_images_session_id ON generated_images(session_id);
CREATE INDEX idx_generated_images_status ON generated_images(status);

CREATE INDEX idx_user_favorites_user_id ON user_favorites(user_id);
CREATE INDEX idx_user_favorites_character_id ON user_favorites(character_id);

CREATE INDEX idx_character_ratings_character_id ON character_ratings(character_id);
CREATE INDEX idx_character_ratings_rating ON character_ratings(rating);

-- Triggers for updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_characters_updated_at BEFORE UPDATE ON characters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_chat_sessions_updated_at BEFORE UPDATE ON chat_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_character_ratings_updated_at BEFORE UPDATE ON character_ratings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_system_settings_updated_at BEFORE UPDATE ON system_settings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Function to update character statistics
CREATE OR REPLACE FUNCTION update_character_stats()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        -- Update favorite count
        IF TG_TABLE_NAME = 'user_favorites' THEN
            UPDATE characters 
            SET favorite_count = favorite_count + 1 
            WHERE id = NEW.character_id;
        END IF;
        
        -- Update rating statistics
        IF TG_TABLE_NAME = 'character_ratings' THEN
            UPDATE characters 
            SET rating_sum = rating_sum + NEW.rating,
                rating_count = rating_count + 1
            WHERE id = NEW.character_id;
        END IF;
        
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        -- Update favorite count
        IF TG_TABLE_NAME = 'user_favorites' THEN
            UPDATE characters 
            SET favorite_count = favorite_count - 1 
            WHERE id = OLD.character_id;
        END IF;
        
        -- Update rating statistics
        IF TG_TABLE_NAME = 'character_ratings' THEN
            UPDATE characters 
            SET rating_sum = rating_sum - OLD.rating,
                rating_count = rating_count - 1
            WHERE id = OLD.character_id;
        END IF;
        
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' AND TG_TABLE_NAME = 'character_ratings' THEN
        -- Update rating statistics on rating change
        UPDATE characters 
        SET rating_sum = rating_sum - OLD.rating + NEW.rating
        WHERE id = NEW.character_id;
        
        RETURN NEW;
    END IF;
    
    RETURN NULL;
END;
$$ language 'plpgsql';

-- Triggers for automatic statistics updates
CREATE TRIGGER update_character_favorite_stats 
    AFTER INSERT OR DELETE ON user_favorites
    FOR EACH ROW EXECUTE FUNCTION update_character_stats();

CREATE TRIGGER update_character_rating_stats 
    AFTER INSERT OR UPDATE OR DELETE ON character_ratings
    FOR EACH ROW EXECUTE FUNCTION update_character_stats();

-- Insert default categories
INSERT INTO categories (name, description, icon, color) VALUES
('Assistant', 'Helpful AI assistants for various tasks', '🤖', '#3B82F6'),
('Creative', 'Artists, writers, and creative companions', '🎨', '#8B5CF6'),
('Educational', 'Teachers, tutors, and learning companions', '📚', '#10B981'),
('Entertainment', 'Fun characters for games and storytelling', '🎭', '#F59E0B'),
('Roleplay', 'Characters for immersive role-playing experiences', '🎪', '#EF4444'),
('Professional', 'Business and professional domain experts', '💼', '#6B7280');

-- Insert default system settings
INSERT INTO system_settings (key, value, description, is_public) VALUES
('app_name', 'AI Character Webapp', 'Application name', true),
('app_version', '1.0.0', 'Current application version', true),
('max_file_size_mb', '10', 'Maximum file upload size in MB', false),
('max_characters_per_user', '50', 'Maximum characters a user can create', false),
('enable_public_characters', 'true', 'Allow users to make characters public', false),
('enable_character_rating', 'true', 'Allow users to rate characters', false),
('default_character_limit', '20', 'Default number of characters to show per page', true);
