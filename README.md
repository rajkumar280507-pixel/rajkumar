# Smart Traffic Management System

## System Overview

This is an AI-powered smart traffic management system that uses a USB webcam for real-time traffic monitoring and control. The system employs OpenAI's GPT-5 Vision API to analyze video frames and make intelligent decisions about traffic signal timing, accident detection, and emergency vehicle prioritization.

### How It Works

1. **Video Capture**: USB webcam continuously captures traffic footage at 1280x720 resolution
2. **AI Analysis**: Every 5 seconds, frames are analyzed by OpenAI's vision model to detect accidents, count vehicles, and identify emergency vehicles
3. **Signal Optimization**: Traffic signals are dynamically adjusted based on vehicle counts in each lane
4. **Alert System**: Critical events trigger real-time alerts for traffic controllers
5. **Web Dashboard**: Flask-based interface displays live feed, statistics, and controls

---

## Features

### 1. Accident Detection and Alert System

**How It Works:**
- AI analyzes frames for signs of accidents (crashed vehicles, debris, smoke, unusual positions)
- Confidence threshold: 60% to minimize false positives
- Generates critical alerts when accidents are detected
- Provides description of detected accident

**Technical Implementation:**
```python
def check_for_accidents(self, frame):
    result = self.analyze_frame_with_ai(frame, 'accident')
    if result and result.get('accident_detected'):
        confidence = result.get('confidence', 0)
        if confidence > 0.6:
            self.add_alert('critical', 'ACCIDENT DETECTED', 
                         f"Accident detected with {confidence*100:.0f}% confidence: {result.get('description', 'No details')}")
```

### 2. Vehicle Prioritization Logic

**How It Works:**
- Counts vehicles in all 4 lanes simultaneously
- Prioritizes lane with maximum vehicles (green signal)
- Lanes with 50%+ of max traffic get yellow signal
- Low-traffic lanes get red signal

**Technical Implementation:**
```python
def optimize_traffic_signals(self):
    vehicle_counts = [self.lane_stats[f'lane{i}']['vehicles'] for i in range(1, 5)]
    max_vehicles = max(vehicle_counts)
    max_lane_idx = vehicle_counts.index(max_vehicles) + 1
    
    for i in range(1, 5):
        lane_id = f'lane{i}'
        if i == max_lane_idx:
            self.lane_stats[lane_id]['signal'] = 'green'
        elif vehicle_counts[i-1] > max_vehicles * 0.5:
            self.lane_stats[lane_id]['signal'] = 'yellow'
        else:
            self.lane_stats[lane_id]['signal'] = 'red'
```

### 3. Real-Time Signal Adjustment

**How It Works:**
- Analyzes traffic every 5 seconds
- Updates vehicle counts per lane
- Automatically adjusts signal timing
- Displays current signal state on video feed

**Algorithm:**
1. Capture current frame
2. Send to AI for analysis
3. Parse vehicle counts from JSON response
4. Calculate optimal signal configuration
5. Update lane statistics
6. Display changes on dashboard

### 4. Emergency Vehicle (Ambulance) Prioritization

**How It Works:**
- Detects ambulances, fire trucks, and police vehicles
- Analyzes visual markers (lights, markings, colors)
- Confidence threshold: 70% for emergency actions
- **Priority Action**: ALL lanes turn GREEN to clear path

**Technical Implementation:**
```python
def check_emergency_vehicles(self, frame):
    result = self.analyze_frame_with_ai(frame, 'emergency')
    if result and result.get('emergency_detected'):
        confidence = result.get('confidence', 0)
        if confidence > 0.7:
            vehicle_type = result.get('vehicle_type', 'emergency vehicle')
            self.add_alert('warning', 'EMERGENCY VEHICLE', 
                         f"{vehicle_type.upper()} detected - PRIORITY CLEARANCE REQUIRED")
            # Clear all lanes
            for lane_id in self.lane_stats:
                self.lane_stats[lane_id]['signal'] = 'green'
```

---

## Implementation Details

### Hardware Requirements

- **Computer/Device**: Raspberry Pi 4 (2GB RAM minimum), PC, or any device with Python support
- **Camera**: USB webcam (720p or higher recommended)
- **Network**: Internet connection for AI API calls
- **Storage**: Minimum 1GB free space

### Software Dependencies

```
opencv-python==4.11.0.86    # Video capture and processing
flask==3.1.2                # Web server framework
numpy==2.3.3                # Numerical operations
pillow==11.3.0              # Image handling
openai==1.109.1             # AI vision analysis
python-dotenv==1.1.1        # Environment configuration
```

### Step-by-Step Setup Guide

#### Step 1: Environment Setup

1. **Install Python 3.11** (already configured on Replit)
2. **Set up API Key**:
   - Get OpenAI API key from https://platform.openai.com/
   - Add to Replit Secrets as `OPENAI_API_KEY`

#### Step 2: Install Dependencies

All dependencies are pre-installed via the packager tool:
```bash
# Already installed:
# opencv-python, flask, numpy, pillow, openai, python-dotenv
```

#### Step 3: Connect USB Webcam

- Plug USB webcam into device (camera index 0)
- System will automatically detect and start capturing
- If camera fails, system displays error alert but remains functional

#### Step 4: Run the Application

```bash
python main.py
```

The system will:
1. Initialize the traffic monitor
2. Start the camera
3. Launch Flask web server on port 5000
4. Begin processing frames and analyzing traffic

#### Step 5: Access Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

You'll see:
- **Left Panel**: Live video feed with overlay information
- **Right Panel**: Lane statistics, alerts, and controls

---

## Code Architecture

### Main Components

#### 1. TrafficMonitor Class (`main.py`)
Central service managing all traffic operations:

```python
class TrafficMonitor:
    def __init__(self):
        self.camera = None
        self.running = False
        self.current_frame = None
        self.lane_stats = {...}  # 4 lanes tracking
        self.alerts = []         # Alert queue
        self.config = {...}      # Feature toggles
```

**Key Methods:**
- `start_camera()`: Initialize USB webcam
- `analyze_frame_with_ai()`: Send frame to OpenAI API
- `check_for_accidents()`: Detect accidents
- `analyze_traffic_flow()`: Count vehicles per lane
- `optimize_traffic_signals()`: Adjust signals based on traffic
- `check_emergency_vehicles()`: Detect emergency vehicles

#### 2. Flask Web Server (`main.py`)

**Routes:**
- `GET /`: Serve dashboard HTML
- `GET /video_feed`: Stream MJPEG video
- `GET /api/stats`: Return current statistics (JSON)
- `GET /api/alerts`: Return all alerts (JSON)
- `GET/POST /api/config`: Get/update configuration (JSON)

#### 3. Web Dashboard (`templates/index.html`)

**Features:**
- Real-time video streaming
- Auto-refresh every 2 seconds
- Color-coded lane cards
- Animated alerts
- Toggle switches for configuration

---

## Running on Replit

### Current Setup

The system is **already configured and running** on Replit with:

✅ Workflow: "Traffic Management System" running `python main.py`  
✅ Port: 5000 (webview enabled)  
✅ API Key: Configured in Replit Secrets  
✅ Dependencies: All installed via UV package manager

### To Run/Restart

1. Click the "Run" button in Replit
2. System starts automatically
3. Dashboard opens in webview panel
4. Camera will show "offline" until physical webcam is connected

### Testing Without Camera

The system handles missing cameras gracefully:
- Shows "Camera Offline" status
- Displays error alert
- Dashboard remains functional
- API endpoints continue working

---

## Real-World Usage Example

### Scenario: Accident Detection and Response

**Time**: 14:35:00  
**Location**: 4-lane intersection

**Sequence of Events:**

1. **Normal Operation**
   - Lane 1: 12 vehicles (GREEN signal)
   - Lane 2: 8 vehicles (YELLOW signal)
   - Lane 3: 5 vehicles (RED signal)
   - Lane 4: 3 vehicles (RED signal)

2. **Accident Occurs** (14:35:15)
   - Camera captures collision in Lane 3
   - AI analyzes frame within 5 seconds
   - Detection result: 87% confidence
   - Alert generated: "ACCIDENT DETECTED - Collision between two vehicles, debris visible"

3. **Controller Response** (14:35:20)
   - Traffic controller receives alert on dashboard
   - Dispatches emergency services
   - Manually adjusts signals if needed via configuration panel

4. **Emergency Vehicle Arrives** (14:38:30)
   - Ambulance enters frame
   - AI detects emergency vehicle: 92% confidence
   - Alert: "AMBULANCE detected - PRIORITY CLEARANCE REQUIRED"
   - **System automatically turns ALL lanes GREEN**
   - Ambulance passes through unobstructed

5. **Recovery** (14:42:00)
   - Accident cleared
   - System resumes normal operation
   - Traffic flow optimization continues

---

## Code Repository

The complete code is available in this Replit project:

### File Structure

```
.
├── main.py                 # Main application (TrafficMonitor + Flask server)
├── templates/
│   └── index.html         # Web dashboard interface
├── .env                   # Environment variables (not committed)
├── pyproject.toml         # Python dependencies
└── README.md             # This documentation
```

### Key Files

**main.py** (260 lines)
- TrafficMonitor class implementation
- AI integration with OpenAI GPT-5 Vision
- Flask routes and video streaming
- Threading for concurrent analysis

**templates/index.html** (295 lines)
- Responsive dashboard design
- Real-time data updates via AJAX
- Color-coded lane visualization
- Alert management interface

---

## Safety Considerations

### 1. Data Privacy
- Video frames are processed in memory only
- No persistent storage of traffic footage
- API calls use encrypted HTTPS connections

### 2. Reliability
- System continues running even if camera disconnects
- AI failures are caught and logged as error alerts
- Thread-safe operations prevent data corruption

### 3. Emergency Handling
- Emergency vehicle detection uses high confidence threshold (70%)
- All lanes cleared immediately when emergency detected
- Manual override available via configuration panel

### 4. False Positive Mitigation
- Accident detection requires 60% confidence minimum
- AI provides detailed descriptions for verification
- Alert history allows review of all detections

### 5. System Monitoring
- Real-time camera status indicator
- Error alerts for any system failures
- Configurable detection intervals to balance accuracy vs API costs

---

## Configuration Options

Available via dashboard toggle switches:

| Feature | Description | Default |
|---------|-------------|---------|
| Accident Detection | Enable/disable accident monitoring | ON |
| Traffic Optimization | Enable/disable dynamic signal adjustment | ON |
| Emergency Detection | Enable/disable emergency vehicle priority | ON |

Detection interval: **5 seconds** (adjustable in code via `detection_interval` variable)

---

## Technical Specifications

- **Camera Resolution**: 1280x720
- **Frame Rate**: 30 FPS capture
- **Analysis Interval**: 5 seconds
- **AI Model**: OpenAI GPT-5 Vision
- **Max Alerts Stored**: 50 (FIFO queue)
- **Dashboard Refresh**: 2 seconds
- **Confidence Thresholds**:
  - Accidents: 60%
  - Emergency Vehicles: 70%

---

## Future Enhancements

1. Multi-camera support for complete intersection coverage
2. Historical traffic pattern analysis and reporting
3. Integration with city traffic control systems
4. Mobile app for remote monitoring
5. Machine learning model fine-tuning on local traffic patterns
6. Automated incident report generation
7. Support for additional emergency vehicle types
8. Weather condition detection and signal adjustment

---

## Support and Troubleshooting

### Common Issues

**Camera not detected:**
- Verify USB connection
- Check camera permissions
- Try different camera index in code: `monitor.start_camera(1)`

**High API costs:**
- Increase detection interval: Change `self.detection_interval = 5` to higher value
- Disable unused features via dashboard toggles

**Slow performance:**
- Reduce camera resolution in code
- Increase detection interval
- Use faster hardware (Raspberry Pi 4 recommended)

---

## License and Credits

Built with:
- OpenCV for computer vision
- OpenAI GPT-5 Vision for AI analysis
- Flask for web framework
- Python 3.11

System designed for educational and traffic management research purposes.
