import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import GuestPage from './pages/GuestPage';
import LoginPage from './pages/LoginPage';
import Home from './pages/Admin/Home';
import Email from './pages/Admin/Email';
import ChatHistory from './pages/Admin/ChatHistory';
import BlockedUsers from './pages/Admin/BlockedUsers';
import UserActivity from './pages/Admin/UserActivity';
import Analytics from './pages/Admin/Analytics'; 
import Reports from './pages/Admin/Reports';     
import DeletedEmails from './pages/Admin/DeletedEmails';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <Routes>
          <Route path="/" element={<GuestPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/home" element={<Home />} />
          <Route path="/email" element={<Email />} />
          <Route path="/chat-history" element={<ChatHistory />} />
          <Route path="/blocked-users" element={<BlockedUsers />} />
          <Route path="/user-activity/:browserId" element={<UserActivity />} />
          <Route path="/analytics" element={<Analytics />} /> 
          <Route path="/reports" element={<Reports />} />   
          <Route path="/deleted-emails" element={<DeletedEmails />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;