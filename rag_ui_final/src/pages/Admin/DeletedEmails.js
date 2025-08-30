import React, { useEffect, useState } from 'react';
import Sidebar from '../../components/Sidebar';
import Header from '../../components/Header';
import './../../style/Admin.css';

const API_URL = process.env.REACT_APP_API_URL;

function DeletedEmails() {
  const [deletedEmails, setDeletedEmails] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredEmails, setFilteredEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [syncing, setSyncing] = useState(false);
  const [syncProgress, setSyncProgress] = useState(0);
  const [selectedEmail, setSelectedEmail] = useState(null);

  useEffect(() => {
    checkDeletedEmails();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const checkDeletedEmails = async () => {
    setSyncing(true);
    setSyncProgress(0);
    
    try {
      // Simulate progress
      const progressInterval = setInterval(() => {
        setSyncProgress(prev => Math.min(prev + 10, 90));
      }, 500);

      const response = await fetch(`${API_URL}/check_deleted_emails`);
      const data = await response.json();
      
      clearInterval(progressInterval);
      setSyncProgress(100);
      
      if (data.success) {
        await fetchDeletedEmails();
      } else {
        console.error('Error checking deleted emails:', data.message);
      }
    } catch (error) {
      console.error('Error during sync:', error);
    } finally {
      setTimeout(() => {
        setSyncing(false);
        setSyncProgress(0);
      }, 1000); // Brief delay to show 100% completion
    }
  };

  const fetchDeletedEmails = async () => {
    try {
      const response = await fetch(`${API_URL}/get_deleted_emails`);
      const data = await response.json();
      if (data.success) {
        setDeletedEmails(data.data);
        setFilteredEmails(data.data);
      } else {
        console.error(data.message);
      }
    } catch (error) {
      console.error('Error fetching deleted emails:', error);
    }
    setLoading(false);
  };

  const handleSearch = (event) => {
    const term = event.target.value;
    setSearchTerm(term);
    const filtered = deletedEmails.filter(email =>
      email.sender.toLowerCase().includes(term.toLowerCase()) ||
      email.subject.toLowerCase().includes(term.toLowerCase()) ||
      email.date.toLowerCase().includes(term.toLowerCase())
    );
    setFilteredEmails(filtered);
  };

  const handleRowClick = (email) => {
    setSelectedEmail(email);
  };

  const handleManualSync = () => {
    checkDeletedEmails();
  };

  return (
    <div className="dashboard">
      <Sidebar />
      <div className="dashboard-main">
        <Header />
        <main className="content">
          <section className="email-section">
            <h2 className="section-title">Deleted Emails</h2>

            {/* Syncing Bar */}
            {syncing && (
              <div className="syncing-bar-container">
                <div className="syncing-bar">
                  <div 
                    className="syncing-progress" 
                    style={{ width: `${syncProgress}%` }}
                  ></div>
                </div>
                <p className="syncing-text">
                  Checking for deleted emails... ({syncProgress}%)
                </p>
              </div>
            )}

            {/* Controls */}
            <div className="controls-container">
              <input
                type="text"
                className="search-input"
                placeholder="Search deleted emails by sender, subject, or date..."
                value={searchTerm}
                onChange={handleSearch}
                disabled={syncing}
              />
              <button 
                className="sync-button"
                onClick={handleManualSync}
                disabled={syncing}
              >
                Sync Deleted Emails
              </button>
            </div>

            {/* Deleted Emails List */}
            <div className="email-table">
              {loading ? (
                <div className="loading">Loading deleted emails...</div>
              ) : filteredEmails.length > 0 ? (
                <table className="email-table-content">
                  <thead>
                    <tr>
                      <th>Sender</th>
                      <th>Subject</th>
                      <th>Date</th>
                      <th>Body</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredEmails.map((email) => (
                      <tr
                        key={email.id}
                        className="clickable-row"
                        onClick={() => handleRowClick(email)}
                      >
                        <td>{email.sender}</td>
                        <td>{email.subject}</td>
                        <td>{email.date}</td>
                        <td>
                          {email.body && email.body.length > 50
                            ? `${email.body.substring(0, 50)}...`
                            : email.body}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <div className="no-data">No deleted emails found.</div>
              )}
            </div>
          </section>

          {/* Full-Screen Modal */}
          {selectedEmail && (
            <div className="modal-overlay fullscreen">
              <div className="email-modal fullscreen">
                <div className="modal-header">
                  <h2 className="modal-title">{selectedEmail.subject}</h2>
                  <button
                    className="modal-close-icon"
                    onClick={() => setSelectedEmail(null)}
                    aria-label="Close modal"
                  >
                    ×
                  </button>
                </div>
                <div className="modal-body">
                  <div className="email-metadata">
                    <p className="metadata-item">
                      <span className="detail-label">From:</span>
                      <span className="detail-value">{selectedEmail.sender}</span>
                    </p>
                    <p className="metadata-item">
                      <span className="detail-label">Date:</span>
                      <span className="detail-value">{selectedEmail.date}</span>
                    </p>
                  </div>
                  <div className="email-content">
                    <p>{selectedEmail.body}</p>
                  </div>
                </div>
                <div className="modal-footer">
                  <button
                    className="modal-close-btn"
                    onClick={() => setSelectedEmail(null)}
                  >
                    Close
                  </button>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

export default DeletedEmails;