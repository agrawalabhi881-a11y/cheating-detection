# Exam Cheating Detection System using Custom YOLO Model

## Overview

The Exam Cheating Detection System is a computer vision-based proctoring solution designed to monitor examination environments and identify suspicious activities in real time. The system uses a custom-trained YOLO (You Only Look Once) object detection model to detect behaviors that may indicate cheating during examinations.

This project demonstrates the application of deep learning and computer vision techniques for automated exam monitoring and behavioral analysis.

## Features

* Real-time video monitoring
* Custom-trained YOLO model for behavior detection
* Detection of suspicious head movements
* Live bounding box visualization
* Automated identification of potential cheating events
* Video stream processing using OpenCV

## Technologies Used

* Python
* YOLO (Custom Trained)
* OpenCV
* NumPy
* Deep Learning

## Dataset Preparation

A custom dataset was collected and annotated to train the YOLO model.

The dataset includes examples of:

* Normal examination behavior
* Looking left repeatedly
* Looking right repeatedly
* Looking behind
* Suspicious movements

Images were manually labeled using annotation tools compatible with the YOLO training format.

## Model Training

The YOLO model was trained on the custom dataset to recognize suspicious examination behavior.

Training Pipeline:

1. Data Collection
2. Image Annotation
3. Dataset Preprocessing
4. YOLO Model Training
5. Model Evaluation
6. Real-Time Inference

## Project Structure

```text
Exam-Cheating-Detection/
│
├── dataset/
├── models/
├── training/
├── inference/
├── results/
├── README.md
└── requirements.txt
```

## How It Works

1. The webcam captures live video frames.
2. Frames are processed using OpenCV.
3. The trained YOLO model performs object detection.
4. Suspicious activities are identified.
5. Detected events are highlighted with bounding boxes and labels.
6. Alerts can be generated for monitoring purposes.

## Installation

```bash
git clone https://github.com/yourusername/cheating-detection.git

cd cheating-detection

pip install -r requirements.txt
```

## Usage

```bash
python detect.py
```

## Future Improvements

* Eye gaze tracking
* Multi-student monitoring
* Alert notification system
* Examination analytics dashboard
* Face recognition integration
* Web-based monitoring interface

## Learning Outcomes

Through this project, I gained practical experience in:

* Deep Learning
* Computer Vision
* YOLO Model Training
* Dataset Annotation
* OpenCV-based Real-Time Processing
* Object Detection Systems

## Author

Abhishek Agrawal

B.Tech (Artificial Intelligence and Data Science)
IIIT Raichur
