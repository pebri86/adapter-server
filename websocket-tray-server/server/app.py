import wx
import wx.adv
import asyncio
import websockets
import threading
import json
import time
from datetime import datetime

import ctypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Enable DPI awareness
except Exception:
    pass

class WebSocketServer:
    def __init__(self, host='localhost', port=8765):
        self.host = host
        self.port = port
        self.server = None
        self.clients = set()
        self.log_callback = None
        
    def set_log_callback(self, callback):
        self.log_callback = callback
        
    def log(self, message):
        if self.log_callback:
            self.log_callback(message)
        print(message)
        
    async def handler(self, websocket, path):
        self.clients.add(websocket)
        client_id = id(websocket)
        self.log(f"Client connected: {client_id}")
        
        try:
            async for message in websocket:
                try:
                    # Parse JSON message
                    data = json.loads(message)
                    message_type = data.get('type')
                    
                    if message_type == 'message':
                        # Regular text message
                        content = data.get('content', '')
                        self.log(f"Received message from client {client_id}: {content}")
                        
                        # Broadcast to all clients
                        response = json.dumps({
                            'type': 'message',
                            'content': content,
                            'sender': 'client'
                        })
                        for client in self.clients:
                            if client.open:
                                await client.send(response)
                                
                    elif message_type == 'file':
                        # File upload
                        filename = data.get('filename', 'unknown')
                        file_content = data.get('content', '')
                        
                        # Calculate file size (in bytes)
                        file_size = len(file_content.encode('utf-8'))
                        self.log(f"Received file from client {client_id}: {filename} ({file_size} bytes)")
                        
                        # Send file size response back to the client
                        response = json.dumps({
                            'type': 'file_size',
                            'filename': filename,
                            'size': file_size,
                            'size_kb': round(file_size / 1024, 2),
                            'size_mb': round(file_size / (1024 * 1024), 2)
                        })
                        await websocket.send(response)
                        
                        # Also broadcast file info to all clients
                        broadcast_msg = json.dumps({
                            'type': 'file_info',
                            'filename': filename,
                            'size': file_size,
                            'client_id': client_id
                        })
                        for client in self.clients:
                            if client.open and client != websocket:
                                await client.send(broadcast_msg)
                    
                    else:
                        self.log(f"Unknown message type from client {client_id}: {message_type}")
                        
                except json.JSONDecodeError:
                    # Handle non-JSON messages (backward compatibility)
                    self.log(f"Received plain text from client {client_id}: {message}")
                    for client in self.clients:
                        if client.open:
                            await client.send(message)
                            
        except websockets.exceptions.ConnectionClosed:
            self.log(f"Client disconnected: {client_id}")
        finally:
            self.clients.remove(websocket)
            
    async def start_server(self):
        self.server = await websockets.serve(self.handler, self.host, self.port, max_size=100*1024*1024)
        self.log(f"WebSocket server started on ws://{self.host}:{self.port}")
        await self.server.wait_closed()
        
    def run_server(self):
        asyncio.run(self.start_server())
        
    def stop_server(self):
        if self.server:
            self.server.close()
            self.log("WebSocket server stopped")

class LogFrame(wx.Frame):
    def __init__(self, parent, title):
        super(LogFrame, self).__init__(parent, title=title, size=(600, 400),
                                      style=wx.DEFAULT_FRAME_STYLE & ~(wx.RESIZE_BORDER | wx.MAXIMIZE_BOX))
        self.panel = wx.Panel(self)
        self.log_text = wx.TextCtrl(self.panel, style=wx.TE_MULTILINE|wx.TE_READONLY|wx.TE_RICH2)
        self.log_text.SetFont(wx.Font(10, wx.FONTFAMILY_TELETYPE, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        
        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(self.log_text, 1, wx.EXPAND|wx.ALL, 5)
        self.panel.SetSizer(sizer)
        
        # Position the frame at the lower right corner of the screen
        screen_width, screen_height = wx.GetDisplaySize()
        frame_width, frame_height = self.GetSize()
        x = screen_width - frame_width - 20  # 20px margin from right edge
        y = screen_height - frame_height - 60  # 60px margin from bottom edge (accounting for taskbar)
        self.SetPosition((x, y))
        
        self.Show()
        self.Bind(wx.EVT_ICONIZE, self.on_minimize)
        
    def on_minimize(self, event):
        if self.IsIconized():
            self.Hide()
        event.Skip()
        
    def append_log(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        wx.CallAfter(self.log_text.AppendText, log_message)

class TrayIcon(wx.adv.TaskBarIcon):
    def __init__(self, frame):
        super(TrayIcon, self).__init__()
        self.frame = frame
        self.SetIcon(wx.Icon(wx.ArtProvider.GetBitmap(wx.ART_INFORMATION)), "WebSocket Server")
        
        self.Bind(wx.adv.EVT_TASKBAR_LEFT_DCLICK, self.on_left_double_click)
        
    def CreatePopupMenu(self):
        menu = wx.Menu()
        show_item = menu.Append(wx.ID_ANY, "Show Log")
        exit_item = menu.Append(wx.ID_EXIT, "Exit")
        
        self.Bind(wx.EVT_MENU, self.on_show_log, show_item)
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        
        return menu
        
    def on_left_double_click(self, event):
        if self.frame.IsIconized() or not self.frame.IsShown():
            self.frame.Show()
            self.frame.Restore()
            
    def on_show_log(self, event):
        if self.frame.IsIconized() or not self.frame.IsShown():
            self.frame.Show()
            self.frame.Restore()
        
    def on_exit(self, event):
        wx.CallAfter(self.frame.Close)

class WebSocketTrayApp(wx.App):
    def OnInit(self):
        self.frame = LogFrame(None, "WebSocket Server Log")
        self.tray_icon = TrayIcon(self.frame)
        
        self.ws_server = WebSocketServer()
        self.ws_server.set_log_callback(self.frame.append_log)
        
        # Start WebSocket server in a separate thread
        self.server_thread = threading.Thread(target=self.ws_server.run_server, daemon=True)
        self.server_thread.start()
        
        self.frame.Bind(wx.EVT_CLOSE, self.on_close)
        self.frame.Bind(wx.EVT_ICONIZE, self.on_minimize)
        
        return True
    
    def on_minimize(self, event):
        self.frame.Hide()
        
    def on_close(self, event):
        self.ws_server.stop_server()
        self.tray_icon.RemoveIcon()
        self.tray_icon.Destroy()
        event.Skip()

if __name__ == "__main__":
    app = WebSocketTrayApp()
    app.MainLoop()