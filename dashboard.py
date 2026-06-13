import streamlit as st
import pandas as pd
import cv2
import time
import os
import tempfile
import config
from db import get_events
from detector import detect_objects
from tracker import ObjectTracker
from incident_analyzer import IncidentAnalyzer
from severity_engine import SeverityEngine

st.set_page_config(page_title="Road Accident Monitoring", layout="wide", page_icon=":vertical_traffic_light:")

st.title("Road Accident Monitoring System")

tab1, tab2 = st.tabs(["Live Monitoring", "Analyze Video"])

with tab1:
    st.caption("Auto-refreshes every 3 seconds. Run python main.py in a separate terminal for live detection.")

    st.sidebar.markdown("### Controls")
    auto_refresh = st.sidebar.checkbox("Auto Refresh", value=True)
    limit = st.sidebar.slider("Events to show", min_value=5, max_value=100, value=20)
    filter_level = st.sidebar.selectbox("Filter by severity", ["ALL", "NORMAL", "MINOR", "SERIOUS", "CRITICAL"])

    def load_events():
        events = get_events(limit=limit)
        if not events:
            return pd.DataFrame()
        df = pd.DataFrame(events)
        if filter_level != "ALL":
            df = df[df["level"] == filter_level]
        return df

    df = load_events()

    col1, col2, col3, col4 = st.columns(4)

    if not df.empty:
        total = len(df)
        critical = len(df[df["level"] == "CRITICAL"])
        serious = len(df[df["level"] == "SERIOUS"])
        latest_score = df.iloc[0]["score"]
        col1.metric("Total Events", total)
        col2.metric("Critical", critical)
        col3.metric("Serious", serious)
        col4.metric("Latest Score", f"{latest_score}/100")
    else:
        col1.metric("Total Events", 0)
        col2.metric("Critical", 0)
        col3.metric("Serious", 0)
        col4.metric("Latest Score", "0/100")

    st.markdown("---")
    st.subheader("Current Status")

    if not df.empty:
        latest = df.iloc[0]
        level = latest["level"]
        score = latest["score"]

        if level == "NORMAL":
            st.success(f"NORMAL - Score: {score}/100")
        elif level == "MINOR":
            st.warning(f"MINOR INCIDENT - Score: {score}/100")
        elif level == "SERIOUS":
            st.warning(f"SERIOUS INCIDENT - Score: {score}/100 | {latest['summary']}")
        elif level == "CRITICAL":
            st.error(f"CRITICAL INCIDENT - Score: {score}/100 | {latest['summary']}")
    else:
        st.info("No events yet. Start detection with: python main.py")

    st.markdown("---")
    st.subheader("Recent Events")

    if not df.empty:
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.write("No events to display.")

    if not df.empty and len(df) > 1:
        st.subheader("Severity Score Over Time")
        chart_df = df[["time", "score"]].copy()
        chart_df = chart_df.sort_values("time")
        st.line_chart(chart_df.set_index("time")["score"])

    if auto_refresh:
        time.sleep(3)
        st.rerun()

with tab2:
    st.subheader("Upload a video to analyze")
    st.caption("Supported formats: MP4, AVI, MOV")

    uploaded_file = st.file_uploader("Choose a video file", type=["mp4", "avi", "mov"])

    if uploaded_file is not None:
        tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
        tfile.write(uploaded_file.read())
        video_path = tfile.name

        if st.button("Analyze Video"):

            tracker = ObjectTracker()
            analyzer = IncidentAnalyzer(
                collision_iou_threshold=config.COLLISION_IOU_THRESHOLD,
                stop_speed_threshold=config.SUDDEN_STOP_SPEED_THRESHOLD,
                stationary_frames_threshold=config.STATIONARY_FRAMES_THRESHOLD
            )
            severity_engine = SeverityEngine()

            cap = cv2.VideoCapture(video_path)

            frame_placeholder = st.empty()
            status_placeholder = st.empty()
            progress_bar = st.progress(0)

            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            frame_count = 0
            results_log = []
            max_score_seen = 0
            worst_summary = "No incident"

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                frame_count += 1

                if frame_count % config.FRAME_SKIP != 0:
                    continue

                frame = cv2.resize(frame, (640, 480))

                detections = detect_objects(frame, conf_threshold=config.CONFIDENCE_THRESHOLD)
                detections = tracker.update(detections)
                incidents = analyzer.analyze(detections, tracker)
                result = severity_engine.calculate(incidents)

                level = result["level"]
                score = result["score"]
                summary = result.get("summary", "No incident")

                if score > max_score_seen:
                    max_score_seen = score
                    worst_summary = summary

                for det in detections:
                    x1, y1, x2, y2 = det["bbox"]
                    label = f"{det['class']} {det['confidence']:.2f}"
                    color = (0, 255, 0) if det["class"] != "person" else (255, 165, 0)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(frame, label, (x1, y1 - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

                cv2.putText(frame, f"{level} | Score: {score}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame_placeholder.image(rgb, channels="RGB", use_container_width=True)

                if level != "NORMAL":
                    status_placeholder.warning(f"{level} | Score: {score} | {summary}")
                    results_log.append({"frame": frame_count, "level": level, "score": score, "summary": summary})

                if total_frames > 0:
                    progress_bar.progress(min(frame_count / total_frames, 1.0))

            
            cap.release()
            try:
                os.unlink(video_path)
            except PermissionError:
                pass

            st.markdown("---")
            st.subheader("Analysis Summary")

            col1, col2 = st.columns(2)
            col1.metric("Highest Severity Score", f"{max_score_seen}/100")
            col2.metric("Incidents Found", len(results_log))

            if max_score_seen >= config.SEVERITY_SERIOUS:
                st.error(f"Serious incident detected: {worst_summary}")
            elif max_score_seen > 0:
                st.warning(f"Minor incident detected: {worst_summary}")
            else:
                st.success("No incidents detected in this video")

            if results_log:
                st.subheader("Incident Timeline")
                st.dataframe(pd.DataFrame(results_log), use_container_width=True, hide_index=True)
    else:
        st.info("Upload a video file to begin analysis.")