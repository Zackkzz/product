"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { responseError } from "./api";

/** Own recording, transcription, playback and cancellation for one consultation. */
export function useLocalVoice(scope: string, onTranscript: (text: string) => void) {
  const version = useRef(0);
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const request = useRef<AbortController | null>(null);
  const audio = useRef<HTMLAudioElement | null>(null);
  const audioUrl = useRef<string | null>(null);
  const transcriptCallback = useRef(onTranscript);
  transcriptCallback.current = onTranscript;
  const [listening, setListening] = useState(false);
  const [transcribing, setTranscribing] = useState(false);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState("");
  const [muted, setMuted] = useState(false);
  const [playback, setPlayback] = useState<{ id: string; loading: boolean } | null>(null);

  const stopAll = useCallback(() => {
    setError("");
    ++version.current;
    request.current?.abort();
    request.current = null;
    if (timer.current) clearTimeout(timer.current);
    timer.current = null;
    if (recorder.current?.state === "recording") recorder.current.stop();
    recorder.current = null;
    stream.current?.getTracks().forEach((track) => track.stop());
    stream.current = null;
    audio.current?.pause();
    audio.current = null;
    if (audioUrl.current) URL.revokeObjectURL(audioUrl.current);
    audioUrl.current = null;
    setListening(false); setTranscribing(false); setStarting(false); setPlayback(null);
  }, []);

  useEffect(() => {
    setError("");
    return stopAll;
  }, [scope, stopAll]);

  const toggleRecording = async () => {
    if (recorder.current?.state === "recording") {
      recorder.current.stop();
      return;
    }
    if (starting || transcribing) return;
    stopAll(); setError(""); setStarting(true);
    const current = version.current;
    try {
      if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
        throw new Error("Recording is unavailable. Use HTTPS or localhost, or type your question.");
      }
      const media = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (current !== version.current) { media.getTracks().forEach((track) => track.stop()); return; }
      stream.current = media;
      const mimeType = ["audio/webm;codecs=opus", "audio/mp4", "audio/ogg;codecs=opus"].find((type) => MediaRecorder.isTypeSupported(type));
      const recording = new MediaRecorder(media, mimeType ? { mimeType } : undefined);
      recorder.current = recording;
      const chunks: Blob[] = [];
      let bytes = 0;
      recording.ondataavailable = (event) => { if (current !== version.current) return; chunks.push(event.data); bytes += event.data.size; if (bytes > 10 * 1024 * 1024) { stopAll(); setError("That recording is too large. Try a shorter question."); } };
      recording.onerror = () => { if (current === version.current) { stopAll(); setError("Recording failed. Try again or type your question."); } };
      recording.onstop = async () => {
        media.getTracks().forEach((track) => track.stop());
        if (current !== version.current) return;
        if (timer.current) clearTimeout(timer.current);
        timer.current = null; recorder.current = null; stream.current = null;
        setListening(false); setTranscribing(true);
        const controller = new AbortController(); request.current = controller;
        try {
          const response = await fetch("/api/speech/transcriptions", { method: "POST", body: new Blob(chunks, { type: recording.mimeType || "audio/webm" }), signal: AbortSignal.any([controller.signal, AbortSignal.timeout(35_000)]) });
          if (!response.ok) throw await responseError(response);
          const result = await response.json() as { text: string };
          if (current === version.current && result.text?.trim()) transcriptCallback.current(result.text.trim());
        } catch (failure) {
          if (current === version.current) setError(failure instanceof Error ? failure.message : "Transcription failed. Try again.");
        } finally {
          if (current === version.current) { request.current = null; setTranscribing(false); }
        }
      };
      recording.start(250); setStarting(false); setListening(true);
      timer.current = setTimeout(() => { if (recording.state === "recording") recording.stop(); }, 59_000);
    } catch (failure) {
      if (current === version.current) { stopAll(); setError(failure instanceof Error ? failure.message : "Microphone access failed."); }
    }
  };

  const play = async (caseId: string, messageId: string, attemptId: string) => {
    if (muted || listening || transcribing || starting) return;
    const same = playback?.id === messageId;
    stopAll(); setError("");
    if (same) return;
    const current = version.current;
    const controller = new AbortController(); request.current = controller;
    setPlayback({ id: messageId, loading: true });
    try {
      const response = await fetch("/api/speech/syntheses", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ caseId, messageId, attemptId }), signal: AbortSignal.any([controller.signal, AbortSignal.timeout(35_000)]) });
      if (!response.ok) throw await responseError(response);
      const blob = await response.blob();
      if (current !== version.current) return;
      const url = URL.createObjectURL(blob); audioUrl.current = url;
      const player = new Audio(url); audio.current = player;
      player.onended = () => { if (current === version.current) stopAll(); };
      player.onerror = () => { if (current === version.current) { stopAll(); setError("Audio playback failed. Select play to retry."); } };
      await player.play();
      if (current === version.current) setPlayback({ id: messageId, loading: false });
    } catch (failure) {
      if (current === version.current) { stopAll(); setError(failure instanceof Error ? failure.message : "Owner audio failed. Select play to retry."); }
    }
  };

  return { listening, transcribing, starting, error, playback, muted, stopAll, toggleRecording, play,
    toggleMute: () => { stopAll(); setMuted((value) => !value); } };
}
