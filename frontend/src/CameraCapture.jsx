import React, { useRef, useEffect, useState } from 'react';

export default function CameraCapture(){
  const videoRef = useRef(null);
  const [photoUrl, setPhotoUrl] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(()=>{
    async function init(){
      try{
        const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
        if(videoRef.current) videoRef.current.srcObject = stream;
      }catch(e){
        console.error('Erro ao acessar câmera', e);
      }
    }
    init();
    return ()=>{ if(videoRef.current && videoRef.current.srcObject) videoRef.current.srcObject.getTracks().forEach(t=>t.stop()); }
  },[]);

  const takePhoto = async ()=>{
    if(!videoRef.current) return;
    const canvas = document.createElement('canvas');
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(videoRef.current,0,0,canvas.width,canvas.height);
    canvas.toBlob(async (blob)=>{
      setLoading(true);
      const fd = new FormData();
      fd.append('file', blob, 'photo.jpg');
      try{
        const res = await fetch('http://localhost:8000/detect', { method: 'POST', body: fd });
        const json = await res.json();
        setResult(json);
        setPhotoUrl(canvas.toDataURL('image/jpeg'));
      }catch(e){
        console.error(e);
        alert('Erro ao enviar a imagem ao backend. Verifique se o backend está rodando em http://localhost:8000');
      }
      setLoading(false);
    }, 'image/jpeg', 0.9);
  }

  return (
    <div>
      <video ref={videoRef} autoPlay playsInline style={{width:'100%', borderRadius:8, background:'#000'}} />
      <div style={{display:'flex', gap:10, marginTop:10}}>
        <button onClick={takePhoto} disabled={loading}>Tirar foto</button>
      </div>
      {photoUrl && <img src={photoUrl} alt="capturada" style={{width:'100%', marginTop:10}} />}
      {result && (
        <div style={{marginTop:10}}>
          <h3>Resultados</h3>
          <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}
