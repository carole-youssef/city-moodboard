import { useEffect, useState } from 'react';
import { pingBackend } from '../api';

export default function PingTest() {
  const [response, setResponse] = useState('');

  useEffect(() => {
    pingBackend().then((data) => {
      setResponse(data.message);
    });
  }, []);

  return (
    <div className="p-4 text-center">
      <h1 className="text-xl font-bold">Backend Status</h1>
      <p className="mt-2 text-green-600">{response}</p>
    </div>
  );
}
