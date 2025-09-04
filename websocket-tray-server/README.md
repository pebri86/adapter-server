# WebSocket Tray Server

A wxPython-based WebSocket server that runs in the system tray with a mini UI for log display, accompanied by a React client application.

## Project Structure

```
websocket-tray-server/
├── server/                 # wxPython WebSocket server
│   ├── app.py             # Main server application
│   └── requirements.txt   # Python dependencies
└── client/                # React WebSocket client
    ├── public/
    │   └── index.html
    ├── src/
    │   ├── App.js         # Main React component
    │   ├── App.css        # Styles for the client
    │   ├── index.js       # React entry point
    │   └── index.css      # Global styles
    └── package.json       # Node.js dependencies
```

## Prerequisites

### For the Server (wxPython)
- Python 3.7+
- pip (Python package manager)

### For the Client (React)
- Node.js 14+
- npm or yarn

## Installation and Setup

### 1. Install Server Dependencies

Navigate to the server directory and install the required Python packages:

```bash
cd websocket-tray-server/server
pip install -r requirements.txt
```

### 2. Install Client Dependencies

Navigate to the client directory and install the Node.js dependencies:

```bash
cd websocket-tray-server/client
npm install
```

## Running the Applications

### Starting the WebSocket Server

Run the wxPython server application:

```bash
cd websocket-tray-server/server
python app.py
```

The server will:
- Start a WebSocket server on `ws://localhost:8765`
- Appear as a system tray icon
- Open a log window showing connection activities

**System Tray Controls:**
- Double-click the tray icon to show/hide the log window
- Right-click for menu options:
  - "Show Log" - Display the log window
  - "Exit" - Close the application

### Starting the React Client

In a new terminal, start the React client:

```bash
cd websocket-tray-server/client
npm start
```

The client will:
- Open in your browser at `http://localhost:3000`
- Attempt to connect to the WebSocket server
- Display connection status and message history

## Usage

1. Ensure both server and client are running
2. The client will automatically connect to the server
3. Use the input field to send messages
4. Messages will be broadcast to all connected clients
5. Check the server log window for connection details and activity

## Features

### Server Features:
- System tray integration with icon
- WebSocket server on port 8765
- Real-time log display with timestamps
- Multi-client support
- Graceful shutdown

### Client Features:
- WebSocket connection management
- Real-time message display
- Connection status indicators
- Message input with send button
- Responsive UI design

## Troubleshooting

### Common Issues:

1. **Port already in use**: 
   - Ensure no other application is using port 8765
   - Change the port in [`app.py`](server/app.py:15) if needed

2. **WebSocket connection failed**:
   - Verify the server is running before starting the client
   - Check firewall settings allowing localhost connections

3. **Python dependencies issues**:
   - Use virtual environment: `python -m venv venv` then `source venv/bin/activate` (Linux/Mac) or `venv\Scripts\activate` (Windows)

4. **React client won't start**:
   - Ensure Node.js is installed: `node --version`
   - Clear npm cache: `npm cache clean --force`

## Development

### Modifying the Server:
Edit [`app.py`](server/app.py:1) to change WebSocket behavior or UI elements.

### Modifying the Client:
Edit files in the `src/` directory to change client functionality or styling.

### Adding New Features:
- Server: Extend the `WebSocketServer` class in [`app.py`](server/app.py:9)
- Client: Modify the React components in `src/`

## License

This project is open source and available under the MIT License.