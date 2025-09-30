# Smart Traffic Management System

## Overview

This is an AI-powered Smart Traffic Management System that uses computer vision and OpenAI's API to monitor traffic conditions in real-time. The system analyzes camera feeds to detect accidents, optimize traffic signals, and identify emergency vehicles. It features a web-based dashboard built with Flask that displays live camera feeds, traffic statistics, and alerts.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Technology**: HTML/CSS with vanilla JavaScript
- **Design Pattern**: Single-page application with real-time updates
- **Layout**: Grid-based responsive dashboard with two main sections:
  - Left panel: Live camera feed display
  - Right panel: Statistics, alerts, and controls
- **Communication**: Uses AJAX polling or fetch API to retrieve real-time data from backend endpoints

### Backend Architecture
- **Framework**: Flask (Python web framework)
- **Architecture Pattern**: Monolithic application with class-based traffic monitoring service
- **Core Components**:
  - `TrafficMonitor` class: Centralized service managing camera feeds, AI analysis, and state
  - Route handlers: Serve web interface and API endpoints
  - Threading: Background processing for continuous video analysis
- **Video Processing**: OpenCV (cv2) for camera capture and frame processing
- **Concurrency**: Threading with locks for thread-safe frame access

### AI/ML Integration
- **Service**: OpenAI API (GPT-4 Vision or similar)
- **Purpose**: Analyzes video frames to detect:
  - Traffic accidents
  - Vehicle counts per lane
  - Emergency vehicles (ambulances, fire trucks)
- **Image Processing**: Frames encoded as base64 for API transmission
- **Detection Intervals**: Configurable timing to balance accuracy with API costs

### State Management
- **Traffic Signals**: Four-lane signal control system with red/green states
- **Lane Statistics**: Real-time vehicle counts and signal status per lane
- **Alerts System**: FIFO queue (max 50 alerts) for accidents, emergencies, and system events
- **Configuration**: Runtime-adjustable settings for detection sensitivity and feature toggles

### Data Flow
1. Camera captures video frames continuously
2. Frames stored in memory with thread-safe access
3. Periodic AI analysis based on configured intervals
4. Results update in-memory state (lane stats, alerts, signal timing)
5. Frontend polls backend for updated data
6. Dashboard displays live feed and statistics

## External Dependencies

### Third-Party Services
- **OpenAI API**: Primary AI service for computer vision analysis
  - API Key: Retrieved from environment variable `OPENAI_API_KEY`
  - Used for image understanding and traffic pattern recognition

### Python Libraries
- **Flask**: Web framework for serving application and API endpoints
- **OpenCV (cv2)**: Video capture and image processing
- **OpenAI Python Client**: Official SDK for OpenAI API integration
- **Standard Library**: 
  - `threading`: Concurrent frame processing
  - `base64`: Image encoding for API transmission
  - `json`: Data serialization
  - `datetime`: Timestamp management

### Hardware Dependencies
- **Camera Device**: Physical camera or webcam (configurable index)
- System must have camera access permissions

### Environment Configuration
- Requires `OPENAI_API_KEY` environment variable to be set
- Camera index configurable (defaults to 0 for primary camera)