# Fight Detection System – Logic & Flow Documentation

## 1. System Overview

Ye Fight Detection System ek **real‑time AI based surveillance module** hai jo construction site ya sensitive areas me **physical fights / aggressive behavior** detect karta hai.

System **YOLOv8 Pose Estimation** ka use karta hai jisse sirf person detect nahi hota balki **human body keypoints (pose)** ke through aggressive posture samjha jaata hai.

Iska main goal:

* Live video me fight detect karna
* False alert kam rakhna
* Incident ko database me log karna
* Multiple cameras ko parallel handle karna

---

## 2. High Level Architecture

**RTSP Camera** → **Flask API** → **YOLOv8 Pose Model (GPU)** → **Fight Logic** → **Live Stream + DB Logging + UI Alert**

Components:

* Flask Backend (API + Streaming)
* YOLOv8 Pose Model (GPU accelerated)
* MySQL Database (camera & incidents)
* Web Dashboard (PHP + JS)

---

## 3. Camera Lifecycle Flow

### 3.1 Add Camera Flow

1. User UI se camera add karta hai (Name, Location, RTSP URL)
2. Backend RTSP connection test karta hai
3. Unique `camera_uuid` generate hota hai
4. Camera DB me save hota hai
5. In‑memory structures me add hota hai:

   * `fight_cameras`
   * `fight_captures`
   * `fight_live_data`

Result: Camera live monitoring ke liye ready

---

## 4. Live Video Processing Flow

Har camera ke liye `/video_feed/<uuid>` endpoint open hota hai.

### Per Frame Processing Steps:

1. RTSP se frame read
2. Frame resize (640x480)
3. YOLOv8 Pose model inference
4. Person + Pose keypoints extract
5. Fight detection logic apply
6. Bounding boxes & alerts draw
7. MJPEG stream ke through UI ko send

Ye process **continuous loop** me chalta rehta hai jab tak camera active hai.

---

## 5. Fight Detection Core Logic (MOST IMPORTANT)

Fight detection **single condition pe depend nahi karta**, balki multiple checks combine karta hai.

### 5.1 Step‑1: Person Detection

* YOLOv8 Pose model se person detect hote hain
* Har person ke **17 body keypoints** milte hain

Condition:

```
If number_of_people < 2 → Fight impossible
```

---

### 5.2 Step‑2: Proximity Check (Close Distance)

Fight tab possible hota hai jab log **physically close** ho.

Logic:

* Har person ke bounding box ka center calculate hota hai
* Har pair ke beech distance measure hota hai

Condition:

```
Distance < 120 pixels → Close proximity
```

Agar koi bhi close pair nahi mila → fight frame decrease

---

### 5.3 Step‑3: Aggressive Posture Detection (Pose Logic)

Yaha pose estimation ka real power use hota hai.

Important keypoints:

* Shoulder (Left & Right)
* Wrist (Left & Right)

Logic:

* Shoulder ka Y coordinate
* Wrist ka Y coordinate

Condition:

```
If wrist_y < shoulder_y - 50 → Arms raised (Aggressive posture)
```

Iska matlab:

* Haath kandhe se upar → maar‑peet / aggressive action

---

### 5.4 Step‑4: Temporal Consistency (False Alert Control)

Single frame pe fight declare nahi hota.

System ek counter maintain karta hai: `fight_frames`

Logic:

* Aggression + proximity milne par → `fight_frames += 1`
* Condition fail hone par → `fight_frames -= 1`

Final Condition:

```
If fight_frames >= 8 → CONFIRMED FIGHT
```

Isse:

* Accidentally raised hands
* Normal movement
* False positives
  kam ho jaate hain.

---

## 6. Fight Confirmation & Incident Logging

Jab fight confirm hoti hai:

Actions:

1. `fight_detected = True`
2. UI me **RED ALERT** show hota hai
3. Bounding boxes RED ho jaate hain
4. Database me incident save hota hai

DB Table: `fight_incidents`

Stored Data:

* Camera ID
* Camera Name
* Location
* Person Count
* Incident Time

⚠️ Same fight repeat log na ho isliye:

* `incident_logged` flag use hota hai

---

## 7. Manual Alert Resolve Logic

UI se **Resolve Alert** button available hai.

Resolve flow:

1. User `/resolve_fight/<uuid>` call karta hai
2. Backend:

   * `fight_detected = False`
   * `fight_frames = 0`
   * `incident_logged = False`
3. Monitoring wapas normal mode me chala jaata hai

---

## 8. Multi‑Camera Handling

System fully **multi‑camera capable** hai.

Key Points:

* Har camera ka unique UUID
* Har camera ka separate VideoCapture
* Har camera ka independent fight state

Isliye:

* Ek camera ki fight doosre ko affect nahi karti
* Parallel live streaming possible

---

## 9. UI Dashboard Flow

Dashboard features:

* Camera list (status + people count)
* Live feeds grid
* Fight alert banner
* Incident history table

JS har kuch seconds me:

* `/get_cameras`
* `/get_incidents`
  call karta hai

Isse real‑time update milta hai.

---

## 10. Summary (In Simple Words)

Fight detection ka matlab sirf "2 log dikhe" nahi hai.

System check karta hai:

1. Log zyada hain ya nahi
2. Log paas paas hain ya nahi
3. Haath aggressive pose me hai ya nahi
4. Ye behavior continuous hai ya nahi

Tab jaakar fight declare hoti hai.

Ye approach:

* Accurate hai
* Scalable hai
* Production ready hai

---

### ✅ This document can be used for:

* Project documentation
* Client explanation
* College / Industrial training
* Audit & safety presentation
