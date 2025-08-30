// src/services/apiService.js

const API_URL = process.env.REACT_APP_API_URL;
console.log(API_URL);

// Login API call
export const loginUser = async (username, password) => {
  try {
    const response = await fetch(`${API_URL}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });

    const data = await response.json();
    return { success: response.ok, data };
  } catch (error) {
    console.error('Error in login API:', error);
    return { success: false, data: { message: 'Network error' } };
  }
};
