import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './pages/Home';
import Discover from './pages/Discover';
import Collection from './pages/Collection';
import CreateCharacter from './pages/CreateCharacter';
import Chat from './pages/Chat';
import './App.css';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-background text-foreground">
        <Routes>
          <Route path="/" element={<Layout />}>
            <Route index element={<Home />} />
            <Route path="discover" element={<Discover />} />
            <Route path="collection" element={<Collection />} />
            <Route path="create" element={<CreateCharacter />} />
            <Route path="chat" element={<Chat />} />
          </Route>
        </Routes>
      </div>
    </Router>
  );
}

export default App;
