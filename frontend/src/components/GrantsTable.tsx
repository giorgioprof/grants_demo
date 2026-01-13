import React, { useState } from 'react';
import type { GrantWithFeedback } from '../types';
import { updateGrantStatus } from '../api/graphql';
import { useAuth } from '../context/AuthContext';

interface GrantsTableProps {
  grants: GrantWithFeedback[];
  onStatusUpdated: () => void;
}

const GRANT_STATUSES = ['APPLIED', 'REVIEWING', 'ACCEPTED', 'REJECTED'];

const STATUS_COLORS: Record<string, string> = {
  APPLIED: 'bg-blue-100 text-blue-800',
  REVIEWING: 'bg-yellow-100 text-yellow-800',
  ACCEPTED: 'bg-green-100 text-green-800',
  REJECTED: 'bg-red-100 text-red-800',
};

export const GrantsTable: React.FC<GrantsTableProps> = ({ grants, onStatusUpdated }) => {
  const { token } = useAuth();
  const [updatingCommentId, setUpdatingCommentId] = useState<number | null>(null);

  const handleStatusChange = async (commentId: number, newStatus: string) => {
    if (!token) return;

    setUpdatingCommentId(commentId);
    try {
      await updateGrantStatus(token, commentId, newStatus);
      onStatusUpdated();
    } catch (err: any) {
      console.error('Status update error:', err);
      alert(err.response?.errors?.[0]?.message || 'Failed to update status');
    } finally {
      setUpdatingCommentId(null);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  };

  if (grants.length === 0) {
    return (
      <div className="text-center py-12 bg-white rounded-lg shadow">
        <p className="text-gray-500">No approved grants yet. Start by reviewing grant opportunities above!</p>
      </div>
    );
  }

  return (
    <div className="bg-white shadow overflow-hidden sm:rounded-lg">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Grant Name
              </th>
              <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Tags
              </th>
              <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Comment
              </th>
              <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Status
              </th>
              <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                Date
              </th>
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {grants.map((item) => (
              <tr key={item.comment.id} className="hover:bg-gray-50">
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm font-medium text-gray-900">{item.grant.name}</div>
                  <div className="text-sm text-gray-500 line-clamp-2">{item.grant.description}</div>
                </td>
                <td className="px-6 py-4">
                  <div className="flex flex-wrap gap-1">
                    {item.grant.tags.map((tag) => (
                      <span
                        key={tag.id}
                        className="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium text-white"
                        style={{ backgroundColor: tag.color }}
                      >
                        {tag.name}
                      </span>
                    ))}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm text-gray-900 max-w-xs line-clamp-2">
                    {item.comment.comment || <span className="text-gray-400 italic">No comment</span>}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <select
                    value={item.comment.status}
                    onChange={(e) => handleStatusChange(item.comment.id, e.target.value)}
                    disabled={updatingCommentId === item.comment.id}
                    className={`text-sm rounded-full px-3 py-1 font-semibold ${
                      STATUS_COLORS[item.comment.status] || 'bg-gray-100 text-gray-800'
                    } border-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50`}
                  >
                    {GRANT_STATUSES.map((status) => (
                      <option key={status} value={status}>
                        {status}
                      </option>
                    ))}
                  </select>
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                  {formatDate(item.comment.createdAt)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

