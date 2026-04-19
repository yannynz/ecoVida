import React, { useEffect, useRef, useState } from 'react';
import { detectWaste } from '../services/api';
import { saveHistoryItem } from '../services/history';
import ResultSummary from './ResultSummary';

export default function CameraCapture() {
  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const [photoUrl, setPhotoUrl] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    startCamera();
    return stopCamera;
  }, []);

  async function startCamera() {
    setError('');

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment' },
        audio: false,
      });

      streamRef.current = stream;

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch {
      setError('Nao foi possivel acessar a camera deste dispositivo.');
    }
  }

  function stopCamera() {
    streamRef.current?.getTracks().forEach((track) => track.stop());
    streamRef.current = null;

    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
  }

  async function takePhoto() {
    if (!videoRef.current) return;

    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;

    const context = canvas.getContext('2d');
    context.drawImage(videoRef.current, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(async (blob) => {
      if (!blob) return;

      setLoading(true);
      setError('');

      try {
        const data = await detectWaste(blob);
        const image = data.annotated_image_base64 || canvas.toDataURL('image/jpeg');

        setResult(data);
        setPhotoUrl(image);
        saveHistoryItem({ counts: data.counts, image });
      } catch (err) {
        setError(err.message || 'Erro ao enviar a imagem ao backend.');
      } finally {
        setLoading(false);
      }
    }, 'image/jpeg', 0.9);
  }

  return (
    <div className="camera-layout">
      <section className="panel">
        <video ref={videoRef} autoPlay playsInline muted className="camera-preview" />

        <div className="actions-row">
          <button className="button secondary" type="button" onClick={startCamera}>
            Ligar camera
          </button>
          <button className="button muted" type="button" onClick={stopCamera}>
            Desligar
          </button>
          <button className="button" type="button" onClick={takePhoto} disabled={loading}>
            {loading ? 'Analisando...' : 'Tirar foto'}
          </button>
        </div>

        {error && <p className="message error">{error}</p>}
        {photoUrl && <img className="captured-image" src={photoUrl} alt="Resultado da analise" />}
      </section>

      <ResultSummary counts={result?.counts} />
    </div>
  );
}
