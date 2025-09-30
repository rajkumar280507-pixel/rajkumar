import os
import cv2
import base64
import json
import threading
import time
from datetime import datetime
from flask import Flask, render_template, Response, jsonify
from openai import OpenAI

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
openai = OpenAI(api_key=OPENAI_API_KEY)

app = Flask(__name__)

class TrafficMonitor:
    def __init__(self):
        self.camera = None
        self.running = False
        self.current_frame = None
        self.lock = threading.Lock()
        
        self.alerts = []
        self.max_alerts = 50
        
        self.lane_stats = {
            'lane1': {'vehicles': 0, 'signal': 'red', 'last_update': None},
            'lane2': {'vehicles': 0, 'signal': 'red', 'last_update': None},
            'lane3': {'vehicles': 0, 'signal': 'red', 'last_update': None},
            'lane4': {'vehicles': 0, 'signal': 'red', 'last_update': None}
        }
        
        self.detection_interval = 5
        self.last_accident_check = 0
        self.last_traffic_check = 0
        self.last_emergency_check = 0
        
        self.config = {
            'accident_detection_enabled': True,
            'traffic_optimization_enabled': True,
            'emergency_detection_enabled': True,
            'detection_sensitivity': 'medium'
        }
        
    def start_camera(self, camera_index=0):
        try:
            self.camera = cv2.VideoCapture(camera_index)
            if not self.camera.isOpened():
                self.add_alert('error', 'Camera Connection', 'Failed to open camera')
                return False
            
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.running = True
            self.add_alert('info', 'System Status', 'Camera connected successfully')
            return True
        except Exception as e:
            self.add_alert('error', 'Camera Error', f'Failed to start camera: {str(e)}')
            return False
    
    def stop_camera(self):
        self.running = False
        if self.camera:
            self.camera.release()
    
    def add_alert(self, alert_type, title, message):
        with self.lock:
            alert = {
                'type': alert_type,
                'title': title,
                'message': message,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            self.alerts.insert(0, alert)
            if len(self.alerts) > self.max_alerts:
                self.alerts = self.alerts[:self.max_alerts]
    
    def frame_to_base64(self, frame):
        _, buffer = cv2.imencode('.jpg', frame)
        return base64.b64encode(buffer).decode('utf-8')
    
    def analyze_frame_with_ai(self, frame, analysis_type):
        try:
            base64_image = self.frame_to_base64(frame)
            
            prompts = {
                'accident': "Analyze this traffic camera image. Is there an accident or collision visible? Look for: crashed vehicles, vehicles in unusual positions, debris on road, smoke, or damaged vehicles. Respond with JSON: {'accident_detected': boolean, 'confidence': number 0-1, 'description': string}",
                'traffic': "Analyze this traffic image showing 4 lanes. Count vehicles in each lane (left to right as lane1, lane2, lane3, lane4). Estimate traffic density. Respond with JSON: {'lane1': number, 'lane2': number, 'lane3': number, 'lane4': number, 'total_vehicles': number, 'congestion_level': string}",
                'emergency': "Analyze this traffic image. Are there any emergency vehicles visible (ambulances, fire trucks, police cars)? Look for: red/blue lights, emergency markings, sirens visible. Respond with JSON: {'emergency_detected': boolean, 'vehicle_type': string or null, 'confidence': number 0-1, 'location': string}"
            }
            
            response = openai.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompts[analysis_type]},
                            {
                                "type": "image_url",
                                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
                            }
                        ]
                    }
                ],
                response_format={"type": "json_object"},
                max_completion_tokens=500
            )
            
            content = response.choices[0].message.content
            if content:
                return json.loads(content)
            return None
        except Exception as e:
            self.add_alert('error', 'AI Analysis Error', f'Failed to analyze frame: {str(e)}')
            return None
    
    def check_for_accidents(self, frame):
        result = self.analyze_frame_with_ai(frame, 'accident')
        if result and result.get('accident_detected'):
            confidence = result.get('confidence', 0)
            if confidence > 0.6:
                self.add_alert('critical', 'ACCIDENT DETECTED', 
                             f"Accident detected with {confidence*100:.0f}% confidence: {result.get('description', 'No details')}")
    
    def analyze_traffic_flow(self, frame):
        result = self.analyze_frame_with_ai(frame, 'traffic')
        if result:
            for lane_id in ['lane1', 'lane2', 'lane3', 'lane4']:
                self.lane_stats[lane_id]['vehicles'] = result.get(lane_id, 0)
                self.lane_stats[lane_id]['last_update'] = datetime.now().strftime('%H:%M:%S')
            
            self.optimize_traffic_signals()
            
            congestion = result.get('congestion_level', 'unknown')
            total = result.get('total_vehicles', 0)
            self.add_alert('info', 'Traffic Update', 
                         f"Total vehicles: {total}, Congestion: {congestion}")
    
    def optimize_traffic_signals(self):
        vehicle_counts = [self.lane_stats[f'lane{i}']['vehicles'] for i in range(1, 5)]
        
        if sum(vehicle_counts) == 0:
            return
        
        max_vehicles = max(vehicle_counts)
        max_lane_idx = vehicle_counts.index(max_vehicles) + 1
        
        for i in range(1, 5):
            lane_id = f'lane{i}'
            if i == max_lane_idx:
                self.lane_stats[lane_id]['signal'] = 'green'
            elif self.lane_stats[lane_id]['vehicles'] > 0 and vehicle_counts[i-1] > max_vehicles * 0.5:
                self.lane_stats[lane_id]['signal'] = 'yellow'
            else:
                self.lane_stats[lane_id]['signal'] = 'red'
    
    def check_emergency_vehicles(self, frame):
        result = self.analyze_frame_with_ai(frame, 'emergency')
        if result and result.get('emergency_detected'):
            confidence = result.get('confidence', 0)
            if confidence > 0.7:
                vehicle_type = result.get('vehicle_type', 'emergency vehicle')
                location = result.get('location', 'unknown location')
                self.add_alert('warning', 'EMERGENCY VEHICLE', 
                             f"{vehicle_type.upper()} detected at {location} - PRIORITY CLEARANCE REQUIRED")
                
                for lane_id in self.lane_stats:
                    self.lane_stats[lane_id]['signal'] = 'green'
    
    def get_frame(self):
        if not self.camera or not self.running:
            return None
        
        ret, frame = self.camera.read()
        if not ret:
            return None
        
        with self.lock:
            self.current_frame = frame.copy()
        
        current_time = time.time()
        
        if self.config['accident_detection_enabled'] and \
           (current_time - self.last_accident_check) >= self.detection_interval:
            self.last_accident_check = current_time
            threading.Thread(target=self.check_for_accidents, args=(frame.copy(),), daemon=True).start()
        
        if self.config['traffic_optimization_enabled'] and \
           (current_time - self.last_traffic_check) >= self.detection_interval:
            self.last_traffic_check = current_time
            threading.Thread(target=self.analyze_traffic_flow, args=(frame.copy(),), daemon=True).start()
        
        if self.config['emergency_detection_enabled'] and \
           (current_time - self.last_emergency_check) >= self.detection_interval:
            self.last_emergency_check = current_time
            threading.Thread(target=self.check_emergency_vehicles, args=(frame.copy(),), daemon=True).start()
        
        cv2.putText(frame, f"Traffic Monitoring - {datetime.now().strftime('%H:%M:%S')}", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        for i, (lane_id, stats) in enumerate(self.lane_stats.items()):
            y_pos = 70 + i * 30
            color = (0, 0, 255) if stats['signal'] == 'red' else \
                   (0, 255, 255) if stats['signal'] == 'yellow' else (0, 255, 0)
            cv2.putText(frame, f"{lane_id.upper()}: {stats['vehicles']} vehicles - {stats['signal'].upper()}", 
                       (10, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        return frame

monitor = TrafficMonitor()

def generate_frames():
    while True:
        frame = monitor.get_frame()
        if frame is None:
            time.sleep(0.1)
            continue
        
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/stats')
def get_stats():
    return jsonify({
        'lane_stats': monitor.lane_stats,
        'alerts': monitor.alerts[:10],
        'config': monitor.config,
        'camera_running': monitor.running
    })

@app.route('/api/alerts')
def get_alerts():
    return jsonify({'alerts': monitor.alerts})

@app.route('/api/config', methods=['GET', 'POST'])
def config():
    from flask import request
    if request.method == 'POST':
        data = request.get_json()
        monitor.config.update(data)
        monitor.add_alert('info', 'Configuration Updated', 'System settings have been updated')
        return jsonify({'success': True, 'config': monitor.config})
    return jsonify({'config': monitor.config})

if __name__ == '__main__':
    monitor.start_camera()
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
