import { useState, useEffect } from 'react';
import api from './api';

const PingTest = () => {
  const [message, setMessage] = useState(null);

  useEffect(() => {
    api.get('/ping')
      .then((response) => {
        setMessage(response.data.message);
      })
      .catch((error) => {
        console.error('Error fetching from backend:', error);
        setMessage('Failed to connect to backend');
      });
  }, []);

  return (
    <div>
      <h1>Backend Status</h1>
      <p>{message}</p>
    </div>
  );
};

export default PingTest;
