import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import type { Organization } from '../types';

interface AuthContextType {
  token: string | null;
  organization: Organization | null;
  login: (token: string, org: Organization) => void;
  logout: () => void;
  isAuthenticated: boolean;
  isLoading: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [token, setToken] = useState<string | null>(null);
  const [organization, setOrganization] = useState<Organization | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check for existing token on mount
    const storedToken = localStorage.getItem('token');
    const storedOrg = localStorage.getItem('organization');

    if (storedToken && storedOrg) {
      setToken(storedToken);
      setOrganization(JSON.parse(storedOrg));
    }
    setIsLoading(false);
  }, []);

  const login = (newToken: string, org: Organization) => {
    localStorage.setItem('token', newToken);
    localStorage.setItem('organization', JSON.stringify(org));
    setToken(newToken);
    setOrganization(org);
  };

  const logout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('organization');
    setToken(null);
    setOrganization(null);
  };

  return (
    <AuthContext.Provider
      value={{
        token,
        organization,
        login,
        logout,
        isAuthenticated: !!token,
        isLoading,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

