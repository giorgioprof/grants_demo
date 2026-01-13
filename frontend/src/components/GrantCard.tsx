import React, { useState } from 'react';
import type { Grant } from '../types';
import { submitGrantFeedback } from '../api/graphql';
import { useAuth } from '../context/AuthContext';

interface GrantCardProps {
  grant: Grant;
  onFeedbackSubmitted: () => void;
}

export const GrantCard: React.FC<GrantCardProps> = ({ grant, onFeedbackSubmitted }) => {
  const { token } = useAuth();
  const [showCommentForm, setShowCommentForm] = useState(false);
  const [selectedDecision, setSelectedDecision] = useState<string | null>(null);
  const [comment, setComment] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleDecisionClick = (decision: string) => {
    setSelectedDecision(decision);
    setShowCommentForm(true);
    setError('');
  };

  const handleSubmit = async (e?: React.FormEvent) => {
    e?.preventDefault();
    if (!selectedDecision || !token) return;

    setIsSubmitting(true);
    setError('');

    try {
      // For THUMB_DOWN, use empty comment if none provided
      const feedbackComment = selectedDecision === 'THUMB_DOWN' && !comment ? '' : comment;
      await submitGrantFeedback(token, grant.id, selectedDecision, feedbackComment);
      onFeedbackSubmitted();
    } catch (err: any) {
      console.error('Feedback submission error:', err);
      setError(err.response?.errors?.[0]?.message || 'Failed to submit feedback');
      setIsSubmitting(false);
    }
  };

  const handleReject = async () => {
    setSelectedDecision('THUMB_DOWN');
    // Immediately submit rejection without comment
    if (!token) return;
    
    setIsSubmitting(true);
    setError('');

    try {
      await submitGrantFeedback(token, grant.id, 'THUMB_DOWN', '');
      onFeedbackSubmitted();
    } catch (err: any) {
      console.error('Feedback submission error:', err);
      setError(err.response?.errors?.[0]?.message || 'Failed to submit feedback');
      setIsSubmitting(false);
      setSelectedDecision(null);
    }
  };

  const handleCancel = () => {
    setShowCommentForm(false);
    setSelectedDecision(null);
    setComment('');
    setError('');
  };

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6">
      <h3 className="text-xl font-semibold text-gray-900 mb-2">{grant.name}</h3>
      <p className="text-gray-600 text-sm mb-4 line-clamp-3">{grant.description}</p>
      
      <div className="flex flex-wrap gap-2 mb-4">
        {grant.tags.map((tag) => (
          <span
            key={tag.id}
            className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium text-white"
            style={{ backgroundColor: tag.color }}
          >
            {tag.name}
          </span>
        ))}
      </div>

      {!showCommentForm ? (
        <div className="flex gap-2">
          <button
            onClick={() => handleDecisionClick('THUMB_UP')}
            className="flex-1 inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
          >
            👍 Approve
          </button>
          <button
            onClick={handleReject}
            disabled={isSubmitting}
            className="flex-1 inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-red-600 hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 disabled:bg-gray-400"
          >
            {isSubmitting ? 'Rejecting...' : '👎 Reject'}
          </button>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="space-y-3">
          <div>
            <label htmlFor="comment" className="block text-sm font-medium text-gray-700 mb-1">
              {selectedDecision === 'THUMB_UP' ? 'Why is this a good match?' : 'Why is this not relevant?'}
            </label>
            <textarea
              id="comment"
              rows={3}
              className="shadow-sm focus:ring-indigo-500 focus:border-indigo-500 block w-full sm:text-sm border-gray-300 rounded-md"
              placeholder="Enter your feedback... (required for approval)"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              required={selectedDecision === 'THUMB_UP'}
            />
          </div>

          {error && (
            <div className="text-sm text-red-600">{error}</div>
          )}

          <div className="flex gap-2">
            <button
              type="submit"
              disabled={isSubmitting}
              className="flex-1 inline-flex justify-center py-2 px-4 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-gray-400"
            >
              {isSubmitting ? 'Submitting...' : 'Submit Feedback'}
            </button>
            <button
              type="button"
              onClick={handleCancel}
              disabled={isSubmitting}
              className="flex-1 inline-flex justify-center py-2 px-4 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-gray-100"
            >
              Cancel
            </button>
          </div>
        </form>
      )}
    </div>
  );
};

