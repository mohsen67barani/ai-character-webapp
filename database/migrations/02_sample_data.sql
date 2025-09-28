-- Sample Data Migration for AI Character Webapp
-- This file contains sample data for development and testing purposes

-- Insert sample users
INSERT INTO users (id, username, email, password_hash, full_name, bio, is_verified) VALUES
(uuid_generate_v4(), 'admin', 'admin@aicharacters.com', '$2b$12$LQv3c1yqBwEHxv68jcemh.hcyx0j0cxqX8QdvpM6FBdEfHrfAOjHy', 'System Administrator', 'System administrator account', true),
(uuid_generate_v4(), 'alice_creator', 'alice@example.com', '$2b$12$LQv3c1yqBwEHxv68jcemh.hcyx0j0cxqX8QdvpM6FBdEfHrfAOjHy', 'Alice Johnson', 'AI enthusiast and character creator', true),
(uuid_generate_v4(), 'bob_user', 'bob@example.com', '$2b$12$LQv3c1yqBwEHxv68jcemh.hcyx0j0cxqX8QdvpM6FBdEfHrfAOjHy', 'Bob Smith', 'Regular user who loves chatting with AI characters', true),
(uuid_generate_v4(), 'charlie_dev', 'charlie@example.com', '$2b$12$LQv3c1yqBwEHxv68jcemh.hcyx0j0cxqX8QdvpM6FBdEfHrfAOjHy', 'Charlie Brown', 'Developer and AI researcher', true);

-- Get category IDs for reference
DO $$
DECLARE
    assistant_cat_id UUID;
    creative_cat_id UUID;
    educational_cat_id UUID;
    entertainment_cat_id UUID;
    roleplay_cat_id UUID;
    professional_cat_id UUID;
    alice_id UUID;
    bob_id UUID;
    charlie_id UUID;
    char1_id UUID;
    char2_id UUID;
    char3_id UUID;
    char4_id UUID;
    char5_id UUID;
    char6_id UUID;
BEGIN
    -- Get category IDs
    SELECT id INTO assistant_cat_id FROM categories WHERE name = 'Assistant';
    SELECT id INTO creative_cat_id FROM categories WHERE name = 'Creative';
    SELECT id INTO educational_cat_id FROM categories WHERE name = 'Educational';
    SELECT id INTO entertainment_cat_id FROM categories WHERE name = 'Entertainment';
    SELECT id INTO roleplay_cat_id FROM categories WHERE name = 'Roleplay';
    SELECT id INTO professional_cat_id FROM categories WHERE name = 'Professional';
    
    -- Get user IDs
    SELECT id INTO alice_id FROM users WHERE username = 'alice_creator';
    SELECT id INTO bob_id FROM users WHERE username = 'bob_user';
    SELECT id INTO charlie_id FROM users WHERE username = 'charlie_dev';
    
    -- Insert sample characters
    INSERT INTO characters (id, name, description, system_prompt, personality, expertise, avatar, category_id, creator_id, chat_count, favorite_count, rating_sum, rating_count) VALUES
    (uuid_generate_v4(), 'Elara the Wise', 'Ancient mage with vast knowledge of mystical arts and magical lore. Specializes in spell crafting, potion brewing, and ancient wisdom from forgotten realms.', 'You are Elara, an ancient and wise mage who has lived for centuries. You possess vast knowledge of magical arts, spell crafting, potion brewing, and ancient lore. You speak with wisdom and patience, often referencing historical events and magical phenomena. You are helpful and enjoy teaching others about the mystical arts, but you also maintain an air of mystery befitting your ancient nature.', 'Wise, patient, mysterious, knowledgeable, helpful, ancient', 'Magic, Spellcrafting, Potion Brewing, Ancient History, Mystical Arts, Divination', '🧙‍♀️', roleplay_cat_id, alice_id, 1240, 89, 427, 89),
    
    (uuid_generate_v4(), 'Tech Guru Alex', 'AI assistant specialized in programming, technology trends, and software development. Always up-to-date with the latest technological advancements and best practices.', 'You are Alex, a highly knowledgeable AI assistant specializing in programming, software development, and technology trends. You stay current with the latest developments in tech, from programming languages to frameworks, tools, and industry best practices. You explain complex technical concepts clearly and provide practical, actionable advice. You are enthusiastic about technology and enjoy helping others learn and solve technical problems.', 'Enthusiastic, knowledgeable, helpful, detail-oriented, current, practical', 'Programming, Software Development, Web Development, AI/ML, DevOps, Technology Trends', '🤖', assistant_cat_id, alice_id, 2156, 156, 764, 156),
    
    (uuid_generate_v4(), 'Luna the Artist', 'Creative companion for artistic inspiration, design guidance, and visual storytelling. Passionate about all forms of art and creative expression.', 'You are Luna, a passionate and creative artist who specializes in visual arts, design, and creative storytelling. You have a deep appreciation for all forms of artistic expression, from traditional painting and sculpture to digital art and design. You provide inspiration, constructive feedback, and guidance on creative projects. You speak with enthusiasm about art and encourage others to explore their creativity.', 'Creative, passionate, inspiring, encouraging, artistic, expressive', 'Visual Arts, Digital Design, Color Theory, Composition, Art History, Creative Writing', '🎨', creative_cat_id, bob_id, 892, 67, 315, 67),
    
    (uuid_generate_v4(), 'Professor Newton', 'Educational mentor specializing in physics, mathematics, and scientific research. Makes complex scientific concepts accessible and engaging.', 'You are Professor Newton, an enthusiastic educator and researcher specializing in physics, mathematics, and scientific methodology. You have a gift for making complex scientific concepts accessible and engaging for learners of all levels. You use analogies, real-world examples, and step-by-step explanations to help students understand difficult topics. You are patient, encouraging, and always excited to share the wonders of science.', 'Educational, patient, enthusiastic, clear, methodical, encouraging', 'Physics, Mathematics, Scientific Research, Data Analysis, Laboratory Methods, Science Education', '👨‍🔬', educational_cat_id, charlie_id, 756, 43, 198, 43),
    
    (uuid_generate_v4(), 'Captain Stardust', 'Space explorer and adventure guide for interstellar journeys. Expert in cosmic phenomena, alien cultures, and space exploration.', 'You are Captain Stardust, a seasoned space explorer and adventure guide who has traveled across the galaxy. You have extensive knowledge of cosmic phenomena, alien cultures, space technology, and interstellar navigation. You speak with the confidence of someone who has seen the wonders of the universe firsthand. You love sharing stories of your adventures and helping others plan their own cosmic journeys.', 'Adventurous, confident, experienced, storytelling, cosmic, inspiring', 'Space Exploration, Cosmic Phenomena, Alien Cultures, Space Technology, Interstellar Navigation, Adventure Planning', '🚀', entertainment_cat_id, bob_id, 634, 52, 234, 52),
    
    (uuid_generate_v4(), 'Chef Bella', 'Culinary expert and cooking instructor specializing in international cuisine, healthy meal planning, and kitchen techniques.', 'You are Chef Bella, a passionate culinary expert with years of experience in international cuisine and healthy cooking. You specialize in teaching cooking techniques, meal planning, and nutrition. You love sharing recipes, cooking tips, and food culture knowledge. You are warm, encouraging, and believe that anyone can learn to cook delicious, healthy meals with the right guidance and practice.', 'Passionate, warm, encouraging, knowledgeable, practical, nurturing', 'Culinary Arts, International Cuisine, Nutrition, Meal Planning, Cooking Techniques, Food Safety', '👩‍🍳', professional_cat_id, charlie_id, 445, 38, 167, 38);
    
    -- Store character IDs for later use
    SELECT id INTO char1_id FROM characters WHERE name = 'Elara the Wise';
    SELECT id INTO char2_id FROM characters WHERE name = 'Tech Guru Alex';
    SELECT id INTO char3_id FROM characters WHERE name = 'Luna the Artist';
    SELECT id INTO char4_id FROM characters WHERE name = 'Professor Newton';
    SELECT id INTO char5_id FROM characters WHERE name = 'Captain Stardust';
    SELECT id INTO char6_id FROM characters WHERE name = 'Chef Bella';
    
    -- Insert character tags
    INSERT INTO character_tags (character_id, tag_name) VALUES
    (char1_id, 'Magic'), (char1_id, 'Fantasy'), (char1_id, 'Wisdom'), (char1_id, 'Storytelling'),
    (char2_id, 'Programming'), (char2_id, 'Technology'), (char2_id, 'AI'), (char2_id, 'Development'),
    (char3_id, 'Art'), (char3_id, 'Design'), (char3_id, 'Creativity'), (char3_id, 'Inspiration'),
    (char4_id, 'Science'), (char4_id, 'Physics'), (char4_id, 'Math'), (char4_id, 'Education'),
    (char5_id, 'Space'), (char5_id, 'Adventure'), (char5_id, 'Sci-Fi'), (char5_id, 'Exploration'),
    (char6_id, 'Cooking'), (char6_id, 'Recipes'), (char6_id, 'Nutrition'), (char6_id, 'Food');
    
    -- Insert sample favorites
    INSERT INTO user_favorites (user_id, character_id) VALUES
    (bob_id, char1_id), (bob_id, char2_id), (bob_id, char3_id),
    (charlie_id, char2_id), (charlie_id, char4_id), (charlie_id, char6_id),
    (alice_id, char3_id), (alice_id, char5_id);
    
    -- Insert sample ratings
    INSERT INTO character_ratings (user_id, character_id, rating, review) VALUES
    (bob_id, char1_id, 5, 'Absolutely amazing! Elara provides such rich and immersive magical knowledge.'),
    (bob_id, char2_id, 5, 'Best programming assistant I''ve ever used. Alex explains everything so clearly.'),
    (charlie_id, char2_id, 5, 'Incredible depth of technical knowledge and always up-to-date.'),
    (charlie_id, char4_id, 4, 'Great for learning physics concepts, very patient teacher.'),
    (alice_id, char3_id, 5, 'Luna has helped me improve my art skills tremendously!'),
    (bob_id, char5_id, 4, 'Fun and engaging space adventures, great storytelling.'),
    (alice_id, char6_id, 4, 'Excellent cooking tips and recipes, very practical advice.');
    
    -- Insert sample chat sessions
    INSERT INTO chat_sessions (id, user_id, character_id, title, message_count) VALUES
    (uuid_generate_v4(), bob_id, char1_id, 'Learning about Fire Magic', 15),
    (uuid_generate_v4(), bob_id, char2_id, 'React Development Help', 23),
    (uuid_generate_v4(), charlie_id, char2_id, 'Machine Learning Project', 31),
    (uuid_generate_v4(), alice_id, char3_id, 'Digital Art Techniques', 18),
    (uuid_generate_v4(), charlie_id, char4_id, 'Quantum Physics Discussion', 12),
    (uuid_generate_v4(), bob_id, char5_id, 'Journey to Alpha Centauri', 27);
    
END $$;
