import React, { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [connectionStatus, setConnectionStatus] = useState('Disconnected');
  const [selectedFile, setSelectedFile] = useState(null);
  const ws = useRef(null);

  useEffect(() => {
    connectWebSocket();
    return () => {
      if (ws.current) {
        ws.current.close();
      }
    };
  }, []);

  const connectWebSocket = () => {
    setConnectionStatus('Connecting...');
    ws.current = new WebSocket('ws://localhost:8765');

    ws.current.onopen = () => {
      setConnectionStatus('Connected');
      addMessage('System: Connected to server');
    };

    ws.current.onclose = () => {
      setConnectionStatus('Disconnected');
      addMessage('System: Disconnected from server');
    };

    ws.current.onerror = (error) => {
      setConnectionStatus('Connection Error');
      addMessage(`System: Error: ${error.message}`);
    };

    ws.current.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'message') {
          addMessage(`Server: ${data.content}`);
        } else if (data.type === 'file_size') {
          addMessage(`Server: File "${data.filename}" size: ${data.size} bytes (${data.size_kb} KB, ${data.size_mb} MB)`);
        } else if (data.type === 'file_info') {
          addMessage(`Server: Client ${data.client_id} uploaded file "${data.filename}" (${data.size} bytes)`);
        } else {
          addMessage(`Server: ${event.data}`);
        }
      } catch (error) {
        // If not JSON, display as plain text
        addMessage(`Server: ${event.data}`);
      }
    };
  };

  const addMessage = (message) => {
    setMessages(prev => [...prev, { text: message, timestamp: new Date().toLocaleTimeString() }]);
  };

  const sendMessage = () => {
    if (inputMessage.trim() && ws.current && ws.current.readyState === WebSocket.OPEN) {
      const messageData = JSON.stringify({
        type: 'message',
        content: inputMessage
      });
      ws.current.send(messageData);
      addMessage(`You: ${inputMessage}`);
      setInputMessage('');
    }
  };

  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    if (file) {
      setSelectedFile(file);
    }
  };

  const sendFile = () => {
    if (selectedFile && ws.current && ws.current.readyState === WebSocket.OPEN) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const fileContent = e.target.result;
        const messageData = JSON.stringify({
          type: 'file',
          filename: selectedFile.name,
          content: fileContent
        });
        ws.current.send(messageData);
        addMessage(`You: Sent file "${selectedFile.name}"`);
        setSelectedFile(null);
        // Reset file input
        document.getElementById('file-input').value = '';
      };
      reader.readAsText(selectedFile);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      sendMessage();
    }
  };

  const disconnect = () => {
    if (ws.current) {
      ws.current.close();
    }
  };

  const reconnect = () => {
    disconnect();
    connectWebSocket();
  };

  return (
    <div className="App">
      <header className="App-header">
        <h1>WebSocket Client</h1>
        <div className={`status ${connectionStatus.toLowerCase()}`}>
          Status: {connectionStatus}
        </div>
        <div className="controls">
          <button onClick={reconnect} disabled={connectionStatus === 'Connected'}>
            Connect
          </button>
          <button onClick={disconnect} disabled={connectionStatus !== 'Connected'}>
            Disconnect
          </button>
        </div>
      </header>

      <div className="chat-container">
        <div className="messages">
          {messages.map((msg, index) => (
            <div key={index} className="message">
              <span className="timestamp">[{msg.timestamp}]</span>
              <span className="text">{msg.text}</span>
            </div>
          ))}
        </div>

        <div className="input-area">
          <input
            type="text"
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type a message..."
            disabled={connectionStatus !== 'Connected'}
          />
          <button onClick={sendMessage} disabled={connectionStatus !== 'Connected'}>
            Send
          </button>
        </div>

        <div className="file-upload">
          <input
            id="file-input"
            type="file"
            onChange={handleFileSelect}
            disabled={connectionStatus !== 'Connected'}
          />
          <button onClick={sendFile} disabled={!selectedFile || connectionStatus !== 'Connected'}>
            Send File
          </button>
          {selectedFile && (
            <span className="file-info">Selected: {selectedFile.name}</span>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;