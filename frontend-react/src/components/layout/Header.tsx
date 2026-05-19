import React from 'react';
import { NavLink } from 'react-router-dom';
import { Database, LayoutDashboard, FileBarChart } from 'lucide-react';

const Header: React.FC = () => {
  return (
    <header className="nav-header">
      <div className="logo">
        <Database size={24} />
        TMG AI INSIGHTS
      </div>
      <nav className="nav-options">
        <NavLink 
          to="/mvr" 
          className={({ isActive }) => `nav-btn ${isActive ? 'active' : ''}`}
        >
          <LayoutDashboard size={18} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
          MVR Summarization
        </NavLink>
        <NavLink 
          to="/lossrun" 
          className={({ isActive }) => `nav-btn ${isActive ? 'active' : ''}`}
        >
          <FileBarChart size={18} style={{ marginRight: '6px', verticalAlign: 'middle' }} />
          Lossrun Summarization
        </NavLink>
      </nav>
    </header>
  );
};

export default Header;
