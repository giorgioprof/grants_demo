import React, { useEffect, useState, useCallback, useRef } from 'react';
import { Header } from '../components/Header';
import { GrantCard } from '../components/GrantCard';
import { GrantsTable } from '../components/GrantsTable';
import type { GrantOpportunity, GrantWithFeedback } from '../types';
import { getDashboardData, searchGrantOpportunities } from '../api/graphql';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

export const DashboardPage: React.FC = () => {
  const { token, isAuthenticated, isLoading: authLoading } = useAuth();
  const navigate = useNavigate();
  const [opportunities, setOpportunities] = useState<GrantOpportunity[]>([]);
  const [approvedGrants, setApprovedGrants] = useState<GrantWithFeedback[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchTerm, setSearchTerm] = useState('');
  const [isSearching, setIsSearching] = useState(false);
  const hasLoadedRef = useRef(false);
  const searchTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      navigate('/login');
    }
  }, [isAuthenticated, authLoading, navigate]);

  const loadDashboardData = useCallback(async () => {
    if (!token) return;
    setIsLoading(true);
    setError('');
    try {
      // Single GraphQL query fetches both opportunities and approved grants
      const data = await getDashboardData(token, 20, 50);
      setOpportunities(data.grantOpportunities);
      setApprovedGrants(data.allGrantOpportunities);
    } catch (err: any) {
      console.error('Error loading dashboard data:', err);
      setError(err.response?.errors?.[0]?.message || 'Failed to load dashboard data');
    } finally {
      setIsLoading(false);
    }
  }, [token]);

  // Handle search with debouncing
  const handleSearch = useCallback(async (term: string) => {
    if (!token) return;

    // Clear existing timeout
    if (searchTimeoutRef.current) {
      clearTimeout(searchTimeoutRef.current);
    }

    // If search term is empty, reload all opportunities
    if (!term.trim()) {
      setIsSearching(false);
      loadDashboardData();
      return;
    }

    // Debounce search
    searchTimeoutRef.current = setTimeout(async () => {
      setIsSearching(true);
      setError('');
      try {
        const searchResults = await searchGrantOpportunities(token, term, 20);
        setOpportunities(searchResults);
      } catch (err: any) {
        console.error('Error searching grants:', err);
        setError(err.response?.errors?.[0]?.message || 'Failed to search grants');
      } finally {
        setIsSearching(false);
      }
    }, 300); // 300ms debounce delay
  }, [token, loadDashboardData]);

  useEffect(() => {
    if (token && isAuthenticated && !hasLoadedRef.current) {
      hasLoadedRef.current = true;
      loadDashboardData();
    }
    
    // Reset ref when token changes (e.g., logout/login)
    if (!token) {
      hasLoadedRef.current = false;
    }
  }, [token, isAuthenticated, loadDashboardData]);

  // Handle search term changes
  useEffect(() => {
    handleSearch(searchTerm);
  }, [searchTerm, handleSearch]);

  const handleFeedbackSubmitted = () => {
    // Reload all dashboard data after feedback submission
    loadDashboardData();
  };

  const handleStatusUpdated = () => {
    // Reload all dashboard data after status update
    loadDashboardData();
  };

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-gray-500">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-100">
      <Header />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Grant Opportunities Section (Card View) */}
        <section className="mb-12">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Grant Opportunities</h2>
          
          {/* Search Bar */}
          <div className="mb-6">
            <div className="relative">
              <input
                type="text"
                placeholder="Search grants by name..."
                className="w-full px-4 py-3 pr-10 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
              {isSearching && (
                <div className="absolute right-3 top-1/2 transform -translate-y-1/2">
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-500"></div>
                </div>
              )}
              {searchTerm && !isSearching && (
                <button
                  onClick={() => setSearchTerm('')}
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-600"
                >
                  <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              )}
            </div>
            {searchTerm && (
              <p className="mt-2 text-sm text-gray-600">
                {isSearching ? 'Searching...' : `Showing results for "${searchTerm}"`}
              </p>
            )}
          </div>
          
          {error && (
            <div className="mb-6 rounded-md bg-red-50 p-4">
              <div className="text-sm text-red-800">{error}</div>
            </div>
          )}

          {isLoading ? (
            <div className="text-center py-12">
              <div className="text-gray-500">Loading dashboard data...</div>
            </div>
          ) : opportunities.length === 0 ? (
            <div className="text-center py-12 bg-white rounded-lg shadow">
              <p className="text-gray-500">No grant opportunities available at the moment.</p>
              <p className="text-sm text-gray-400 mt-2">
                You may have already reviewed all eligible grants, or there are no grants matching your organization's tags.
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {opportunities.map((opportunity) => (
                <GrantCard
                  key={opportunity.grant.id}
                  grant={opportunity.grant}
                  onFeedbackSubmitted={handleFeedbackSubmitted}
                />
              ))}
            </div>
          )}
        </section>

        {/* My Approved Grants Section (Table View) */}
        <section>
          <h2 className="text-2xl font-bold text-gray-900 mb-6">My Approved Grants</h2>
          
          {isLoading ? (
            <div className="text-center py-12 bg-white rounded-lg shadow">
              <div className="text-gray-500">Loading...</div>
            </div>
          ) : (
            <GrantsTable grants={approvedGrants} onStatusUpdated={handleStatusUpdated} />
          )}
        </section>
      </main>
    </div>
  );
};

