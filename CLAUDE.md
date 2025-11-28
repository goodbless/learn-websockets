# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a WebSocket learning project focused on teaching WebSocket protocol fundamentals and Python asynchronous programming. The project includes a comprehensive educational echo server with detailed comments explaining theoretical concepts.

## Common Development Commands

### Server Management
- **Start server (Windows)**: Run `start.bat` or `start_simple.bat`
- **Start server (Cross-platform)**: `python start_server.py` (includes intelligent port conflict resolution)
- **Manual start**: Activate venv and run `python server.py`
- **Server address**: `ws://localhost:8765`
- **Server info endpoint**: `ws://localhost:8765/info`

### Environment Setup
- **Virtual environment**: Already configured in `.venv/` directory
- **Dependencies**: Listed in `requirements.txt` (websockets==15.0.1)
- **Python version**: 3.10.2
- **Virtual env activation**:
  - Windows: `.venv\Scripts\activate`
  - Linux/macOS: `source .venv/bin/activate`

### Testing
- **Client testing**: Open `simple_client.html` in a web browser
- **Manual testing**: Use browser developer tools to inspect WebSocket connections

## Architecture and Structure

### Core Components

**server.py** - Main WebSocket server implementation with:
- `echo_handler()`: Handles basic echo functionality for root path
- `server_info_handler()`: Provides server information for `/info` path
- `router()`: Routes connections based on request path
- Comprehensive logging and error handling
- Educational comments explaining WebSocket concepts

**simple_client.html** - Interactive web client featuring:
- Real-time connection management
- Message logging with timestamps
- Connection statistics (latency, message counts, duration)
- Server info query functionality
- Responsive UI with connection status indicators

**start_server.py** - Intelligent server launcher with:
- Cross-platform port conflict detection and resolution
- Virtual environment validation
- Process management and cleanup
- Real-time server output display

### Key Design Patterns

**Message Handling**: Uses async iteration pattern (`async for message in websocket`) for message reception

**Routing**: Path-based routing separates echo functionality from server information queries

**Error Management**: Comprehensive exception handling for different WebSocket close scenarios

**Logging**: Detailed logging for educational purposes and debugging

### WebSocket Concepts Covered

The codebase implements and documents:
- HTTP to WebSocket upgrade handshake
- Async/await programming patterns
- Connection lifecycle management
- Message framing and types
- Heartbeat/ping-pong mechanisms
- Graceful connection termination

### Development Notes

- The server runs on localhost:8765 by default
- Port conflict resolution is built into the startup scripts
- All code includes extensive Chinese comments for educational purposes
- The project focuses on teaching rather than production deployment
- Uses websockets library v15.x (modern async API)