import React from 'react';

const Footer: React.FC = () => {
  return (
    <footer style={{
      textAlign: 'center',
      color: 'var(--text-muted)',
      fontSize: '0.85rem',
      padding: '2rem',
      borderTop: '1px solid var(--border)',
      marginTop: 'auto',
      background: 'white'
    }}>
      © 2026 Test
    </footer>
  );
};

export default Footer;
