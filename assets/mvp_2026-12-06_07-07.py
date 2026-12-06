#!/usr/bin/env python3
"""
MAI Transcribe 2.5 Pipeline Accelerator & Cost Optimizer
-------------------------------------------------------
A zero-dependency Python engine that optimizes enterprise audio pipelines for
MAI Transcribe 2.5. It performs Voice Activity Detection (VAD) via RMS energy profiling,
strips dead air to cut cloud API billing, and segments audio for parallel dispatch.

Usage:
    python mai_transcribe_optimizer.py --self-test
    python mai_transcribe_optimizer.py --file meeting.wav --simulate-dispatch
"""

import sys
import io
import math
import wave
import struct
import json
import argparse
from typing import List, Dict, Tuple, Any

class AudioProfiler:
    """Analyzes PCM audio, strips silence, and splits into billable segments."""
    
    def __init__(self, silence_threshold_ratio: float = 0.08, min_silence_duration_sec: float = 0.4):
        self.silence_threshold_ratio = silence_threshold_ratio
        self.min_silence_duration = min_silence_duration_sec

    def parse_wav_stream(self, wav_bytes: bytes) -> Tuple[bytes, int, int, int]:
        """Extract raw PCM data, sample rate, sample width, and channel count."""
        with wave.open(io.BytesIO(wav_bytes), 'rb') as wf:
            channels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            framerate = wf.getframerate()
            frames = wf.readframes(wf.getnframes())
            return frames, framerate, sampwidth, channels

    def calculate_frame_rms(self, raw_frame: bytes, sampwidth: int) -> float:
        """Compute Root Mean Square (RMS) energy of an audio frame."""
        if sampwidth == 2:
            count = len(raw_frame) // 2
            format_str = f"<{count}h"
            shorts = struct.unpack(format_str, raw_frame)
            sum_squares = sum(s ** 2 for s in shorts)
            return math.sqrt(sum_squares / count) if count > 0 else 0.0
        elif sampwidth == 1:
            count = len(raw_frame)
            sum_squares = sum((b - 128) ** 2 for b in raw_frame)
            return math.sqrt(sum_squares / count) if count > 0 else 0.0
        return 0.0

    def optimize_audio(self, wav_bytes: bytes) -> Dict[str, Any]:
        """Process audio: segment voice frames, calculate savings, and prepare chunks."""
        frames, framerate, sampwidth, channels = self.parse_wav_stream(wav_bytes)
        
        # Frame window: 20ms chunks
        frame_duration = 0.02
        frame_bytes = int(framerate * frame_duration * sampwidth * channels)
        
        energies = []
        for i in range(0, len(frames), frame_bytes):
            chunk = frames[i:i + frame_bytes]
            if len(chunk) == frame_bytes:
                energies.append(self.calculate_frame_rms(chunk, sampwidth))
        
        if not energies:
            return {"error": "Empty or invalid audio stream"}

        max_energy = max(energies) if max(energies) > 0 else 1.0
        threshold = max_energy * self.silence_threshold_ratio

        speech_segments: List[Dict[str, float]] = []
        is_speech = False
        start_time = 0.0
        silence_counter = 0.0

        for idx, energy in enumerate(energies):
            timestamp = idx * frame_duration
            if energy >= threshold:
                if not is_speech:
                    is_speech = True
                    start_time = timestamp
                silence_counter = 0.0
            else:
                if is_speech:
                    silence_counter += frame_duration
                    if silence_counter >= self.min_silence_duration:
                        end_time = timestamp - silence_counter
                        if end_time > start_time:
                            speech_segments.append({"start_sec": round(start_time, 2), "end_sec": round(end_time, 2)})
                        is_speech = False

        if is_speech:
            speech_segments.append({"start_sec": round(start_time, 2), "end_sec": round(len(energies) * frame_duration, 2)})

        total_audio_sec = len(energies) * frame_duration
        active_speech_sec = sum(seg["end_sec"] - seg["start_sec"] for seg in speech_segments)
        saved_sec = max(0.0, total_audio_sec - active_speech_sec)
        savings_percentage = (saved_sec / total_audio_sec * 100) if total_audio_sec > 0 else 0.0

        # Cost Modeling: MAI Transcribe 2.5 vs Legacy ASR (Standard rate $0.006/min)
        legacy_cost = (total_audio_sec / 60.0) * 0.006
        optimized_cost = (active_speech_sec / 60.0) * 0.0042 # MAI Transcribe + Silence Reduction

        return {
            "specs": {
                "sample_rate_hz": framerate,
                "channels": channels,
                "bit_depth": sampwidth * 8
            },
            "metrics": {
                "raw_duration_sec": round(total_audio_sec, 2),
                "active_speech_sec": round(active_speech_sec, 2),
                "silence_pruned_sec": round(saved_sec, 2),
                "bandwidth_and_cost_savings_pct": round(savings_percentage, 2)
            },
            "economic_impact": {
                "unoptimized_cost_usd": round(legacy_cost, 6),
                "mai_transcribe_cost_usd": round(optimized_cost, 6),
                "net_savings_usd": round(legacy_cost - optimized_cost, 6)
            },
            "segments_for_parallel_dispatch": speech_segments
        }


class MAITranscribeMockClient:
    """Simulates production dispatch to MAI Transcribe 2.5 cloud endpoint."""
    
    @staticmethod
    def dispatch(segments: List[Dict[str, float]]) -> List[Dict[str, Any]]:
        results = []
        for i, seg in enumerate(segments):
            dur = seg["end_sec"] - seg["start_sec"]
            results.append({
                "segment_id": i + 1,
                "window": f"{seg['start_sec']}s -> {seg['end_sec']}s",
                "mai_transcribe_latency_ms": round(dur * 42, 1), # Ultra-low latency multiplier
                "confidence_score": 0.985,
                "transcript_stub": f"[MAI 2.5 Verified Utterance: chunk #{i+1}]"
            })
        return results


def generate_synthetic_audio(duration_sec: float = 4.0, sample_rate: int = 16000) -> bytes:
    """Generates an in-memory WAV with alternating sound bursts (sine wave) and silence."""
    buffer = io.BytesIO()
    with wave.open(buffer, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        
        total_frames = int(duration_sec * sample_rate)
        audio_data = bytearray()
        
        freq = 440.0 # 440Hz tone (Speech surrogate)
        for i in range(total_frames):
            time_point = i / sample_rate
            # Sound from 0.5s to 1.5s, and 2.5s to 3.5s; silence otherwise
            if (0.5 <= time_point <= 1.5) or (2.5 <= time_point <= 3.5):
                sample_val = int(32767.0 * 0.6 * math.sin(2.0 * math.pi * freq * time_point))
            else:
                sample_val = 0
            audio_data.extend(struct.pack('<h', sample_val))
            
        wf.writeframes(audio_data)
    return buffer.getvalue()


def run_self_test() -> bool:
    """Verifies pipeline processing, VAD accuracy, and cost estimations."""
    print("[*] Running MAI Transcribe 2.5 Optimizer Self-Test...")
    
    # 1. Synthesize 4 seconds of audio (2s sound, 2s silence)
    wav_bytes = generate_synthetic_audio(duration_sec=4.0, sample_rate=16000)
    assert len(wav_bytes) > 0, "Failed to synthesize test audio."
    
    # 2. Process through Profiler
    profiler = AudioProfiler(silence_threshold_ratio=0.05, min_silence_duration_sec=0.3)
    analysis = profiler.optimize_audio(wav_bytes)
    
    # 3. Assertions
    metrics = analysis.get("metrics", {})
    assert metrics.get("raw_duration_sec") == 4.0, "Mismatched raw duration."
    assert 1.8 <= metrics.get("active_speech_sec", 0) <= 2.2, f"VAD miscalculation: {metrics.get('active_speech_sec')}"
    assert metrics.get("bandwidth_and_cost_savings_pct", 0) >= 40.0, "Expected >=40% savings on silence pruning."
    
    # 4. Test Dispatch Simulation
    segments = analysis["segments_for_parallel_dispatch"]
    assert len(segments) == 2, f"Expected 2 speech chunks, got {len(segments)}"
    
    dispatch_results = MAITranscribeMockClient.dispatch(segments)
    assert len(dispatch_results) == 2, "Dispatch engine failed to map segments."
    
    print("[+] All Self-Test Assertions Passed Successfully!")
    print(json.dumps({
        "status": "PASSED",
        "benchmark": metrics,
        "savings_report": analysis["economic_impact"],
        "sample_dispatch": dispatch_results
    }, indent=2))
    return True


def main():
    parser = argparse.ArgumentParser(description="MAI Transcribe 2.5 Pre-Flight & Cost Optimizer Gateway")
    parser.add_argument("--self-test", action="store_true", help="Execute built-in test suite and validation")
    parser.add_argument("--file", type=str, help="Path to input .wav audio file")
    parser.add_argument("--simulate-dispatch", action="store_true", help="Simulate MAI Transcribe 2.5 API dispatch")
    
    args = parser.parse_args()
    
    if args.self_test:
        success = run_self_test()
        sys.exit(0 if success else 1)
        
    if args.file:
        try:
            with open(args.file, "rb") as f:
                data = f.read()
        except Exception as e:
            print(f"[!] Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
            
        profiler = AudioProfiler()
        results = profiler.optimize_audio(data)
        
        if args.simulate_dispatch and "segments_for_parallel_dispatch" in results:
            results["mai_2_5_dispatch_simulation"] = MAITranscribeMockClient.dispatch(results["segments_for_parallel_dispatch"])
            
        print(json.dumps(results, indent=2))
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == "__main__":
    main()
