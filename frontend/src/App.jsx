import React from 'react'
import CameraCapture from './CameraCapture'

export default function App(){
  return (
    <div style={{maxWidth:600, margin:'auto', padding:20}}>
      <h1>ECO Vida</h1>
      <p>Tire uma foto do lixo para identificação e contagem por categoria.</p>
      <CameraCapture />
    </div>
  )
}
