import React, { useEffect, useState } from 'react';
import Sidebar from '../../components/Sidebar';
import Header from '../../components/Header';
import './../../style/Admin.css';

const API_URL = process.env.REACT_APP_API_URL;

function Email() {
  const [emails, setEmails] = useState([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [filteredEmails, setFilteredEmails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedEmail, setSelectedEmail] = useState(null);

  useEffect(() => {
    fetchEmails();
  }, []);

  const fetchEmails = async () => {
    try {
      const response = await fetch(`${API_URL}/get_all_email`);
      const data = await response.json();
      if (data.success) {
        setEmails(data.message);
        setFilteredEmails(data.message);
      } else {
        console.error(data.message);
      }
    } catch (error) {
      console.error('Error fetching emails:', error);
    }
    setLoading(false);
  };

  const handleSearch = (event) => {
    const term = event.target.value;
    setSearchTerm(term);
    const filtered = emails.filter(email =>
      email.sender.toLowerCase().includes(term.toLowerCase()) ||
      email.subject.toLowerCase().includes(term.toLowerCase()) ||
      email.date.toLowerCase().includes(term.toLowerCase())
    );
    setFilteredEmails(filtered);
  };

  const handleRowClick = (email) => {
    setSelectedEmail(email);
  };

  return (
    <div className="dashboard">
      <Sidebar />
      <div className="dashboard-main">
        <Header />
        <main className="content">
          <section className="email-section">
            <h2 className="section-title">Email Management</h2>
            
            {/* Search Bar */}
            <div className="search-container">
              <input
                type="text"
                className="search-input"
                placeholder="Search emails by sender, subject, or date..."
                value={searchTerm}
                onChange={handleSearch}
              />
            </div>

            {/* Email List */}
            <div className="email-table">
              {loading ? (
                <div className="loading">Loading emails...</div>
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
                <div className="no-data">No emails found.</div>
              )}
            </div>
          </section>

          {/* Enhanced Full-Screen Modal */}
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

export default Email;