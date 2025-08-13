import torch
import cv2

class YOLODetector:
    def __init__(self, model_path='yolov5s.pt', device='cpu'):
        self.device = device
        self.model = torch.hub.load('ultralytics/yolov5', 'custom', path=model_path)
        self.model.to(self.device)
        self.model.eval()
        self.vehicle_classes = ['car', 'truck', 'bus', 'motorbike']

    def detect_and_draw(self, frame):
        self.slot_counter = 1  # ✅ Reset slot counter untuk setiap frame

        results = self.model(frame)
        detections = results.pandas().xyxy[0]

        kendaraan_terdeteksi = []
        for _, det in detections.iterrows():
            nama_kelas = det['name']
            if nama_kelas in self.vehicle_classes:
                x1, y1, x2, y2 = int(det['xmin']), int(det['ymin']), int(det['xmax']), int(det['ymax'])
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                label = f"{nama_kelas} {int(det['confidence'] * 100)}%"
                cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                kendaraan_terdeteksi.append((f"Slot-{self.slot_counter}", nama_kelas))
                self.slot_counter += 1

        return frame, kendaraan_terdeteksi
