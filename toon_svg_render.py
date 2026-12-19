"""Pure-code SVG/HTML5 2D cartoon renderer matching ig_Df6i_ZyT_eT (1080x1920 @ 30fps).

Matches the reference restaurant/kitchen interior, muted slate-blue & tiled wall
palette, warm #231F20 4.5px outlines, 3-tier steamer with rising steam, plate &
tray props, 3-character cast (Priya, Aarav, Sharma Ji in doorway), smooth camera
pan/zoom motion, animated laptop numbers, speaker pills, and stroked subtitles.
"""
from __future__ import annotations

import json
import math
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np
from playwright.sync_api import sync_playwright

W, H, FPS = 1080, 1920, 30

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #5D738C; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Arial Black', sans-serif; }
  #viewport { position: relative; width: 1080px; height: 1920px; overflow: hidden; }
  #world { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; transform-origin: 0 0; will-change: transform; }
  #vignette { position: absolute; inset: 0; background: radial-gradient(circle at 50% 45%, transparent 45%, rgba(15, 23, 42, 0.34) 100%); pointer-events: none; }
  #dim-overlay { position: absolute; inset: 0; background: rgba(10, 14, 22, 0.42); opacity: 0; pointer-events: none; }
  #poll-layer { position: absolute; inset: 0; display: none; flex-direction: column; align-items: center; justify-content: flex-start; padding-top: 560px; pointer-events: none; }
  .poll-row { display: flex; gap: 28px; width: 920px; justify-content: center; }
  .poll-pill { flex: 1; padding: 34px 20px; border-radius: 22px; border: 5px solid #231F20; text-align: center; font-size: 38px; font-weight: 900; color: #FFFFFF; box-shadow: 0 12px 28px rgba(0,0,0,0.45); letter-spacing: 0.5px; }
  .poll-left { background: #16A34A; }
  .poll-right { background: #EA580C; }
  #poll-arrow { margin-top: 26px; font-size: 62px; color: #FACC15; font-weight: 900; -webkit-text-stroke: 4px #231F20; paint-order: stroke fill; }
  #hud { position: absolute; left: 0; right: 0; bottom: 290px; display: flex; flex-direction: column; align-items: center; pointer-events: none; padding: 0 65px; }
  #speaker-pill { display: inline-block; padding: 5px 20px; border-radius: 8px; border: 3.5px solid #231F20; font-size: 22px; font-weight: 900; color: #231F20; letter-spacing: 0.8px; margin-bottom: 10px; box-shadow: 0 4px 10px rgba(0,0,0,0.28); }
  #subtitle { text-align: center; font-size: 46px; font-weight: 900; line-height: 1.24; color: #FFFFFF; -webkit-text-stroke: 9px #231F20; paint-order: stroke fill; filter: drop-shadow(0 3px 6px rgba(0,0,0,0.55)); max-width: 930px; }
  #subtitle .active-word { color: #FACC15; }
</style>
</head>
<body>
<div id="viewport">
  <div id="world">
    <svg id="scene" viewBox="0 0 1080 1920" width="1080" height="1920" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="wallTiles" width="68" height="68" patternUnits="userSpaceOnUse">
          <rect width="68" height="68" fill="#ECEFF2"/>
          <path d="M 68 0 L 0 0 0 68" fill="none" stroke="#CBD2D9" stroke-width="2.2"/>
        </pattern>
        <linearGradient id="upperWall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#4D6178"/>
          <stop offset="100%" stop-color="#6B829C"/>
        </linearGradient>
        <linearGradient id="counterGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#DCE0E5"/>
          <stop offset="100%" stop-color="#C8CDD4"/>
        </linearGradient>
      </defs>

      <!-- Upper slate-blue wall & lower off-white tiled wall (matches reference y=635 split) -->
      <rect x="-200" y="-200" width="1480" height="835" fill="url(#upperWall)"/>
      <rect x="-200" y="635" width="1480" height="600" fill="url(#wallTiles)"/>
      <line x1="-200" y1="635" x2="1280" y2="635" stroke="#9AA5B1" stroke-width="4"/>

      <!-- Night Window (far left) -->
      <g id="window" transform="translate(18, 250)">
        <rect x="0" y="0" width="146" height="240" rx="6" fill="#0F172A" stroke="#231F20" stroke-width="4.5"/>
        <circle cx="34" cy="36" r="2.5" fill="#FACC15"/>
        <circle cx="108" cy="52" r="2" fill="#FACC15"/>
        <rect x="12" y="135" width="32" height="100" fill="#1E293B"/>
        <rect x="54" y="110" width="38" height="125" fill="#1E293B"/>
        <rect x="100" y="148" width="32" height="87" fill="#1E293B"/>
        <line x1="73" y1="0" x2="73" y2="240" stroke="#231F20" stroke-width="4"/>
        <line x1="0" y1="120" x2="146" y2="120" stroke="#231F20" stroke-width="4"/>
      </g>

      <!-- Wall Clock -->
      <g id="clock" transform="translate(222, 330)">
        <circle cx="0" cy="0" r="40" fill="#F8FAFC" stroke="#231F20" stroke-width="4.5"/>
        <line x1="0" y1="0" x2="0" y2="-22" stroke="#231F20" stroke-width="4" stroke-linecap="round"/>
        <line x1="0" y1="0" x2="16" y2="9" stroke="#DC2626" stroke-width="3.5" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="4" fill="#231F20"/>
      </g>

      <!-- Tube light -->
      <rect x="315" y="210" width="420" height="14" rx="7" fill="#F8FAFC" stroke="#475569" stroke-width="3"/>

      <!-- Whiteboard (WW KITCHEN) -->
      <g id="whiteboard" transform="translate(290, 252)">
        <rect x="0" y="0" width="420" height="245" rx="10" fill="#EDF2F7" stroke="#475569" stroke-width="6"/>
        <text x="26" y="46" font-size="32" font-weight="900" fill="#2D4A8A">WW KITCHEN</text>
        <text x="26" y="96" font-size="26" font-weight="800" fill="#2D4A8A">TARGET:</text>
        <text x="160" y="98" font-size="44" font-weight="900" fill="#2D4A8A">30</text>
        <text x="26" y="132" font-size="22" font-weight="800" fill="#2D4A8A">table / din</text>
        <ellipse id="wb-circle" cx="188" cy="84" rx="52" ry="34" fill="none" stroke="#DC2626" stroke-width="5.5" opacity="0"/>
        <!-- Green tally marks -->
        <g stroke="#16A34A" stroke-width="4.5" stroke-linecap="round">
          <line x1="30" y1="164" x2="30" y2="206"/><line x1="42" y1="164" x2="42" y2="206"/><line x1="54" y1="164" x2="54" y2="206"/><line x1="66" y1="164" x2="66" y2="206"/><line x1="23" y1="198" x2="73" y2="172"/>
          <line x1="100" y1="164" x2="100" y2="206"/><line x1="112" y1="164" x2="112" y2="206"/><line x1="124" y1="164" x2="124" y2="206"/><line x1="136" y1="164" x2="136" y2="206"/><line x1="93" y1="198" x2="143" y2="172"/>
          <line x1="170" y1="164" x2="170" y2="206"/><line x1="182" y1="164" x2="182" y2="206"/><line x1="194" y1="164" x2="194" y2="206"/><line x1="206" y1="164" x2="206" y2="206"/><line x1="163" y1="198" x2="213" y2="172"/>
        </g>
        <!-- Cloche / kitchen icon -->
        <path d="M 270 202 Q 320 142 370 202 Z" fill="none" stroke="#475569" stroke-width="4.5"/>
        <line x1="312" y1="158" x2="328" y2="158" stroke="#475569" stroke-width="4.5"/>
        <!-- Yellow sticky note -->
        <rect x="336" y="16" width="62" height="62" rx="3" fill="#FDE047" stroke="#CA8A04" stroke-width="2.5"/>
        <text x="342" y="54" font-size="18" font-weight="900" fill="#231F20">KOT?</text>
      </g>

      <!-- Calendar (DEC) -->
      <g id="calendar" transform="translate(740, 260)">
        <rect x="0" y="0" width="138" height="186" rx="8" fill="#F8FAFC" stroke="#231F20" stroke-width="4.5"/>
        <rect x="0" y="0" width="138" height="44" rx="6" fill="#C83737" stroke="#231F20" stroke-width="4.5"/>
        <text x="40" y="32" font-size="24" font-weight="900" fill="#FFFFFF">DEC</text>
        <text x="34" y="128" font-size="56" font-weight="900" fill="#231F20">16</text>
        <text x="20" y="168" font-size="17" font-weight="900" fill="#DC2626">RUSH DAY</text>
      </g>

      <!-- Wooden Doorway (right) with dark night corridor & Sharma Ji -->
      <g id="door" transform="translate(900, 275)">
        <rect x="0" y="0" width="175" height="920" fill="#2A2420" stroke="#231F20" stroke-width="5"/>
        <circle cx="56" cy="96" r="9" fill="#FEF08A" opacity="0.8"/>
        <!-- Open wooden door leaf on right -->
        <polygon points="135,4 175,18 175,916 135,916" fill="#78472A" stroke="#231F20" stroke-width="4.5"/>
        <!-- SHARMA JI (3rd character, visible on door_entry) -->
        <g id="sharma" transform="translate(72, 540)" opacity="0">
          <!-- Brown vest & white kurta -->
          <path d="M -72 135 Q -76 80 -34 74 L 34 74 Q 76 80 72 135 L 78 360 L -78 360 Z" fill="#F8FAFC" stroke="#231F20" stroke-width="4.5"/>
          <path d="M -68 82 L -20 74 L -12 360 L -74 360 Z" fill="#8B5A2B" stroke="#231F20" stroke-width="4.5"/>
          <path d="M 68 82 L 20 74 L 12 360 L 74 360 Z" fill="#8B5A2B" stroke="#231F20" stroke-width="4.5"/>
          <path d="M -22 80 Q 0 112 22 80" fill="none" stroke="#FACC15" stroke-width="5"/>
          <!-- Head -->
          <ellipse cx="0" cy="-28" rx="68" ry="74" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
          <!-- White side hair & red tilak -->
          <path d="M -68 -36 Q -72 -62 -54 -62 L -54 -18 Z" fill="#E2E8F0" stroke="#231F20" stroke-width="3.5"/>
          <path d="M 68 -36 Q 72 -62 54 -62 L 54 -18 Z" fill="#E2E8F0" stroke="#231F20" stroke-width="3.5"/>
          <rect x="-3" y="-82" width="6" height="22" rx="2" fill="#DC2626"/>
          <!-- Eyes & eyebrows -->
          <g id="sharma-eyes">
            <circle cx="-26" cy="-32" r="13" fill="#FFFFFF" stroke="#231F20" stroke-width="3.5"/>
            <circle cx="26" cy="-32" r="13" fill="#FFFFFF" stroke="#231F20" stroke-width="3.5"/>
            <circle cx="-26" cy="-32" r="6" fill="#231F20"/>
            <circle cx="26" cy="-32" r="6" fill="#231F20"/>
          </g>
          <line x1="-42" y1="-52" x2="-10" y2="-48" stroke="#231F20" stroke-width="5" stroke-linecap="round"/>
          <line x1="10" y1="-48" x2="42" y2="-52" stroke="#231F20" stroke-width="5" stroke-linecap="round"/>
          <!-- White mustache -->
          <path d="M -42 -4 Q 0 -22 42 -4 Q 20 8 0 -4 Q -20 8 -42 -4 Z" fill="#F8FAFC" stroke="#231F20" stroke-width="3.5"/>
          <g id="sharma-mouth" transform="translate(0, 18)"></g>
        </g>
      </g>

      <!-- Spinning Ceiling Fan -->
      <g id="fan" transform="translate(525, 86)">
        <line x1="0" y1="-90" x2="0" y2="0" stroke="#231F20" stroke-width="8"/>
        <g id="fan-blades">
          <ellipse cx="-95" cy="0" rx="88" ry="12" fill="#3B495E" stroke="#231F20" stroke-width="4"/>
          <ellipse cx="95" cy="0" rx="88" ry="12" fill="#3B495E" stroke="#231F20" stroke-width="4"/>
        </g>
        <ellipse cx="0" cy="0" rx="24" ry="14" fill="#231F20"/>
      </g>

      <!-- PRIYA (Left Character, matching f_001.jpg & f_026.jpg) -->
      <g id="priya" transform="translate(295, 840)">
        <path d="M -105 -50 Q -116 120 -98 240 L 98 240 Q 116 120 105 -50 Z" fill="#1D1A1A" stroke="#231F20" stroke-width="4.5"/>
        <line x1="-84" y1="-200" x2="50" y2="-126" stroke="#FACC15" stroke-width="11" stroke-linecap="round"/>
        <circle cx="0" cy="-176" r="42" fill="#1D1A1A" stroke="#231F20" stroke-width="4.5"/>
        <!-- Teal sweater + subtle polka highlights -->
        <path d="M -112 142 Q -118 72 -52 66 L 52 66 Q 118 72 112 142 L 122 360 L -122 360 Z" fill="#16A085" stroke="#231F20" stroke-width="4.5"/>
        <circle cx="-48" cy="180" r="6" fill="#48C9B0" opacity="0.5"/>
        <circle cx="48" cy="180" r="6" fill="#48C9B0" opacity="0.5"/>
        <circle cx="0" cy="215" r="6" fill="#48C9B0" opacity="0.5"/>
        <path d="M -92 108 Q -138 205 -88 300" fill="none" stroke="#16A085" stroke-width="34" stroke-linecap="round"/>
        <path d="M -92 108 Q -138 205 -88 300" fill="none" stroke="#231F20" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M 92 108 Q 138 205 88 300" fill="none" stroke="#16A085" stroke-width="34" stroke-linecap="round"/>
        <rect x="-22" y="34" width="44" height="42" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <ellipse cx="-96" cy="-35" rx="18" ry="23" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <ellipse cx="96" cy="-35" rx="18" ry="23" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <circle cx="-98" cy="-10" r="7" fill="#FACC15" stroke="#231F20" stroke-width="2.5"/>
        <circle cx="98" cy="-10" r="7" fill="#FACC15" stroke="#231F20" stroke-width="2.5"/>
        <ellipse cx="0" cy="-42" rx="96" ry="102" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <path d="M -98 -50 Q -98 -154 0 -154 Q 98 -154 98 -50 Q 48 -88 0 -78 Q -48 -88 -98 -50 Z" fill="#1D1A1A" stroke="#231F20" stroke-width="4.5"/>
        <circle cx="0" cy="-72" r="5" fill="#DC2626"/>
        <ellipse cx="-54" cy="-10" rx="20" ry="10" fill="#E07A6B" opacity="0.55"/>
        <ellipse cx="54" cy="-10" rx="20" ry="10" fill="#E07A6B" opacity="0.55"/>
        <g id="priya-eyes"></g>
        <circle cx="-38" cy="-40" r="29" fill="none" stroke="#231F20" stroke-width="4.5"/>
        <circle cx="38" cy="-40" r="29" fill="none" stroke="#231F20" stroke-width="4.5"/>
        <line x1="-9" y1="-40" x2="9" y2="-40" stroke="#231F20" stroke-width="4.5"/>
        <g id="priya-brows" stroke="#231F20" stroke-width="5.5" stroke-linecap="round"></g>
        <path d="M -4 -24 Q 4 -14 10 -24" fill="none" stroke="#231F20" stroke-width="4" stroke-linecap="round"/>
        <g id="priya-mouth" transform="translate(0, 18)"></g>
        <path id="priya-sweat" d="M 80 -68 Q 92 -46 80 -40 Q 68 -46 80 -68 Z" fill="#60A5FA" stroke="#231F20" stroke-width="2.5" opacity="0"/>
      </g>

      <!-- AARAV (Right-Center Character, matching f_001.jpg & f_015.jpg) -->
      <g id="aarav" transform="translate(690, 825)">
        <path d="M -118 142 Q -126 74 -58 68 L 58 68 Q 126 74 118 142 L 128 370 L -128 370 Z" fill="#C83737" stroke="#231F20" stroke-width="4.5"/>
        <!-- Cream Apron -->
        <rect x="-74" y="138" width="148" height="230" rx="8" fill="#F5EFE6" stroke="#231F20" stroke-width="4.5"/>
        <text x="0" y="188" text-anchor="middle" font-size="28" font-weight="900" fill="#C83737">WW</text>
        <text x="0" y="218" text-anchor="middle" font-size="20" font-weight="900" fill="#C83737">KITCHEN</text>
        <!-- Right Arm + Phone Prop -->
        <g id="aarav-arm-r">
          <path d="M 100 105 Q 168 158 154 -8" fill="none" stroke="#C83737" stroke-width="36" stroke-linecap="round"/>
          <path d="M 100 105 Q 168 158 154 -8" fill="none" stroke="#231F20" stroke-width="4.5" stroke-linecap="round"/>
          <circle cx="154" cy="-12" r="20" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
          <g id="aarav-phone" transform="translate(108, -138)">
            <rect x="0" y="0" width="94" height="148" rx="14" fill="#1E293B" stroke="#231F20" stroke-width="4.5"/>
            <rect x="9" y="12" width="76" height="124" rx="7" fill="#22C55E"/>
            <text x="47" y="58" text-anchor="middle" font-size="18" font-weight="900" fill="#FFFFFF">TABLE</text>
            <text x="47" y="98" text-anchor="middle" font-size="34" font-weight="900" fill="#FFFFFF">100</text>
          </g>
        </g>
        <!-- Left Arm -->
        <g id="aarav-arm-l">
          <path d="M -100 105 Q -148 195 -106 280" fill="none" stroke="#C83737" stroke-width="36" stroke-linecap="round"/>
          <path d="M -100 105 Q -148 195 -106 280" fill="none" stroke="#231F20" stroke-width="4.5" stroke-linecap="round"/>
          <circle cx="-106" cy="280" r="20" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        </g>
        <rect x="-24" y="34" width="48" height="42" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <ellipse cx="-100" cy="-35" rx="18" ry="23" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <ellipse cx="100" cy="-35" rx="18" ry="23" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <ellipse cx="0" cy="-42" rx="100" ry="104" fill="#C98456" stroke="#231F20" stroke-width="4.5"/>
        <!-- Spiky Hair + shine arc -->
        <path d="M -102 -66 L -118 -134 L -68 -120 L -54 -184 L -12 -138 L 22 -190 L 52 -138 L 98 -172 L 88 -114 L 118 -126 L 102 -66 Z" fill="#1D1A1A" stroke="#231F20" stroke-width="4.5" stroke-linejoin="round"/>
        <path d="M -44 -128 Q -18 -144 6 -128" fill="none" stroke="#4B5563" stroke-width="4" stroke-linecap="round"/>
        <!-- Blue Headband -->
        <rect x="-96" y="-110" width="192" height="24" rx="10" fill="#2563EB" stroke="#231F20" stroke-width="4"/>
        <!-- Blush & Cheek highlight -->
        <ellipse cx="-56" cy="-10" rx="20" ry="10" fill="#E07A6B" opacity="0.55"/>
        <ellipse cx="56" cy="-10" rx="20" ry="10" fill="#E07A6B" opacity="0.55"/>
        <ellipse cx="48" cy="14" rx="16" ry="7" fill="#FFFFFF" opacity="0.42"/>
        <g id="aarav-eyes"></g>
        <g id="aarav-brows" stroke="#231F20" stroke-width="5.5" stroke-linecap="round"></g>
        <path d="M -5 -24 Q 2 -14 9 -24" fill="none" stroke="#231F20" stroke-width="4" stroke-linecap="round"/>
        <g id="aarav-mouth" transform="translate(0, 18)"></g>
        <path id="aarav-sweat" d="M 82 -68 Q 94 -46 82 -40 Q 70 -46 82 -68 Z" fill="#60A5FA" stroke="#231F20" stroke-width="2.5" opacity="0"/>
      </g>

      <!-- FOREGROUND PERSPECTIVE COUNTER (matches f_001.jpg & f_026.jpg) -->
      <g id="counter">
        <rect x="-200" y="1185" width="1480" height="820" fill="url(#counterGrad)"/>
        <rect x="-200" y="1172" width="1480" height="16" fill="#E5E7EB" stroke="#231F20" stroke-width="4.5"/>
        <!-- Perspective lines -->
        <g stroke="#B4BCC4" stroke-width="2.5">
          <line x1="160" y1="1188" x2="30" y2="1920"/>
          <line x1="400" y1="1188" x2="340" y2="1920"/>
          <line x1="650" y1="1188" x2="710" y2="1920"/>
          <line x1="890" y1="1188" x2="1030" y2="1920"/>
        </g>

        <!-- Laptop on left side of counter -->
        <g id="laptop" transform="translate(86, 985)">
          <ellipse cx="180" cy="245" rx="195" ry="18" fill="rgba(0,0,0,0.14)"/>
          <rect x="0" y="0" width="360" height="224" rx="12" fill="#1A2332" stroke="#231F20" stroke-width="5"/>
          <circle cx="180" cy="12" r="4" fill="#22C55E"/>
          <polygon points="-20,224 380,224 398,246 -38,246" fill="#9CA3AF" stroke="#231F20" stroke-width="4.5" stroke-linejoin="round"/>
          <text id="lap-kicker" x="180" y="64" text-anchor="middle" font-size="22" font-weight="800" fill="#CBD5E1">28 MISSED KOT</text>
          <text id="lap-big" x="180" y="128" text-anchor="middle" font-size="42" font-weight="900" fill="#FACC15">₹42,000</text>
          <text id="lap-sub" x="180" y="180" text-anchor="middle" font-size="23" font-weight="900" fill="#F87171">PARCHI FAIL!</text>
        </g>

        <!-- Plate with Sad Samosa / Parchi character (left foreground) -->
        <g transform="translate(220, 1465)">
          <ellipse cx="0" cy="14" rx="96" ry="26" fill="rgba(0,0,0,0.12)"/>
          <ellipse cx="0" cy="4" rx="92" ry="24" fill="#F8FAFC" stroke="#231F20" stroke-width="4.5"/>
          <polygon points="-46,4 0,-74 46,4" fill="#C98A4B" stroke="#231F20" stroke-width="4.5" stroke-linejoin="round"/>
          <circle cx="-13" cy="-28" r="3.5" fill="#231F20"/>
          <circle cx="13" cy="-28" r="3.5" fill="#231F20"/>
          <path d="M -16 -10 Q 0 -22 16 -10" fill="none" stroke="#231F20" stroke-width="3.5" stroke-linecap="round"/>
        </g>

        <!-- 3-Tier Silver Steamer (center) with rising steam -->
        <g id="steamer" transform="translate(530, 1075)">
          <ellipse cx="145" cy="195" rx="155" ry="22" fill="rgba(0,0,0,0.16)"/>
          <rect x="0" y="130" width="290" height="58" rx="12" fill="#D1D5DB" stroke="#231F20" stroke-width="4.5"/>
          <rect x="0" y="74" width="290" height="58" rx="12" fill="#E5E7EB" stroke="#231F20" stroke-width="4.5"/>
          <rect x="0" y="20" width="290" height="56" rx="12" fill="#F3F4F6" stroke="#231F20" stroke-width="4.5"/>
          <rect x="116" y="0" width="58" height="22" rx="7" fill="#231F20"/>
          <g id="steam-wisps" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" fill="none" opacity="0.32">
            <path d="M 80 -18 Q 62 -55 86 -90"/>
            <path d="M 145 -24 Q 165 -65 140 -105"/>
            <path d="M 210 -18 Q 192 -55 216 -90"/>
          </g>
        </g>

        <!-- Counter Phone / Parchi Loss Prop (right) -->
        <g id="desk-phone" transform="translate(868, 1210) rotate(-12)">
          <rect x="0" y="0" width="120" height="196" rx="18" fill="#1E293B" stroke="#231F20" stroke-width="4.5"/>
          <rect x="9" y="14" width="102" height="168" rx="9" fill="#0F172A"/>
          <rect x="16" y="30" width="84" height="44" rx="8" fill="#334155"/>
          <text x="22" y="57" font-size="16" font-weight="800" fill="#F8FAFC">Parchi?</text>
          <rect x="22" y="88" width="84" height="48" rx="8" fill="#DC2626"/>
          <text x="28" y="118" font-size="15" font-weight="900" fill="#FFFFFF">Bill Gaya!</text>
        </g>

        <!-- Foreground Momo Tray (bottom right, matches f_035.jpg) -->
        <g transform="translate(760, 1510)">
          <rect x="0" y="0" width="230" height="118" rx="14" fill="#E5E7EB" stroke="#231F20" stroke-width="4.5"/>
          <g fill="#F5EFE6" stroke="#231F20" stroke-width="3">
            <path d="M 18 46 Q 36 16 54 46 Z"/><path d="M 62 46 Q 80 16 98 46 Z"/><path d="M 106 46 Q 124 16 142 46 Z"/><path d="M 150 46 Q 168 16 186 46 Z"/>
            <path d="M 38 96 Q 56 66 74 96 Z"/><path d="M 82 96 Q 100 66 118 96 Z"/><path d="M 126 96 Q 144 66 162 96 Z"/><path d="M 170 96 Q 188 66 206 96 Z"/>
          </g>
        </g>
      </g>
    </svg>
  </div>

  <div id="vignette"></div>
  <div id="dim-overlay"></div>
  <div id="poll-layer">
    <div class="poll-row">
      <div class="poll-pill poll-left" id="poll-l">PARCHI CHAOS</div>
      <div class="poll-pill poll-right" id="poll-r">CUSTOM CRM</div>
    </div>
    <div id="poll-arrow">↓</div>
  </div>

  <div id="hud">
    <div id="speaker-pill">AARAV</div>
    <div id="subtitle"></div>
  </div>
</div>

<script>
const MOUTHS = {
  closed: '<line x1="-22" y1="0" x2="22" y2="0" stroke="#231F20" stroke-width="4.5" stroke-linecap="round"/>',
  smile: '<path d="M -28 -5 Q 0 22 28 -5" fill="none" stroke="#231F20" stroke-width="4.5" stroke-linecap="round"/>',
  O: '<ellipse cx="0" cy="4" rx="16" ry="18" fill="#5A1A1A" stroke="#231F20" stroke-width="4"/>',
  open: '<path d="M -30 -4 Q 0 -12 30 -4 Q 30 26 0 26 Q -30 26 -30 -4 Z" fill="#5A1A1A" stroke="#231F20" stroke-width="4"/><ellipse cx="0" cy="18" rx="16" ry="6" fill="#E06C75"/>',
  wide: '<path d="M -34 -5 Q 0 -15 34 -5 Q 34 28 0 28 Q -34 28 -34 -5 Z" fill="#5A1A1A" stroke="#231F20" stroke-width="4"/><rect x="-22" y="-7" width="44" height="7" rx="2" fill="#FFFFFF"/><ellipse cx="0" cy="19" rx="19" ry="7" fill="#E06C75"/>'
};

function setChar(prefix, emotion, mouth, blink, t) {
  document.getElementById(prefix + '-mouth').innerHTML = MOUTHS[mouth] || MOUTHS.closed;
  const eyes = document.getElementById(prefix + '-eyes');
  if (blink) {
    eyes.innerHTML = '<line x1="-56" y1="-40" x2="-20" y2="-40" stroke="#231F20" stroke-width="5" stroke-linecap="round"/><line x1="20" y1="-40" x2="56" y2="-40" stroke="#231F20" stroke-width="5" stroke-linecap="round"/>';
  } else if (emotion === 'happy' && mouth === 'smile') {
    eyes.innerHTML = '<path d="M -56 -36 Q -38 -56 -20 -36" fill="none" stroke="#231F20" stroke-width="5" stroke-linecap="round"/><path d="M 20 -36 Q 38 -56 56 -36" fill="none" stroke="#231F20" stroke-width="5" stroke-linecap="round"/>';
  } else {
    eyes.innerHTML = '<circle cx="-38" cy="-40" r="21" fill="#FFFFFF" stroke="#231F20" stroke-width="4"/><circle cx="38" cy="-40" r="21" fill="#FFFFFF" stroke="#231F20" stroke-width="4"/><circle cx="-38" cy="-40" r="8.5" fill="#231F20"/><circle cx="38" cy="-40" r="8.5" fill="#231F20"/>';
  }
  const brows = document.getElementById(prefix + '-brows');
  if (emotion === 'angry') {
    brows.innerHTML = '<line x1="-58" y1="-82" x2="-18" y2="-70"/><line x1="18" y1="-70" x2="58" y2="-82"/>';
  } else if (emotion === 'shock') {
    brows.innerHTML = '<path d="M -56 -80 Q -38 -98 -20 -80" fill="none"/><path d="M 20 -80 Q 38 -98 56 -80" fill="none"/>';
  } else if (emotion === 'sad') {
    brows.innerHTML = '<line x1="-56" y1="-72" x2="-18" y2="-84"/><line x1="18" y1="-84" x2="56" y2="-72"/>';
  } else {
    brows.innerHTML = '<line x1="-56" y1="-76" x2="-20" y2="-76"/><line x1="20" y1="-76" x2="56" y2="-76"/>';
  }
  const sw = document.getElementById(prefix + '-sweat');
  sw.setAttribute('opacity', (emotion === 'shock' || emotion === 'sad') ? '0.92' : '0');
  if (emotion === 'shock' || emotion === 'sad') {
    sw.setAttribute('transform', 'translate(0,' + ((t * 26) % 14).toFixed(1) + ')');
  }
}

window.__renderFrame = function(state) {
  const t = state.t;
  const lt = state.lt;
  const prog = state.prog;
  const comp = state.comp;

  // Fan spin & rising steam
  document.getElementById('fan-blades').setAttribute('transform', 'scale(' + Math.cos(t * 7.5).toFixed(3) + ', 1)');
  document.getElementById('steam-wisps').setAttribute('transform', 'translate(0,' + (-((t * 22) % 24)).toFixed(1) + ')');

  // Laptop screen dynamic text (only show big data on laptop_zoom / left_focus so wide shots stay clean)
  const showLapData = (comp === 'laptop_zoom' || comp === 'left_focus');
  document.getElementById('lap-kicker').textContent = showLapData ? (state.lap_kicker || '28 MISSED KOT / MO') : 'WEB WIZARD';
  document.getElementById('lap-big').textContent = showLapData ? (state.lap_big || '₹42,000') : 'CRM';
  document.getElementById('lap-sub').textContent = showLapData ? (state.lap_sub || 'PARCHI FAIL!') : 'LIVE KITCHEN';

  // Whiteboard red circle & Sharma Ji visibility
  document.getElementById('wb-circle').setAttribute('opacity', (comp === 'whiteboard_zoom' && lt > 0.2) ? '1' : '0');
  document.getElementById('sharma').setAttribute('opacity', (comp === 'door_entry' || comp === 'poll_end') ? '1' : '0');
  document.getElementById('sharma-mouth').innerHTML = MOUTHS[state.sharma_mouth] || MOUTHS.closed;

  // Characters + subtle talking bob
  setChar('aarav', state.aarav_emotion, state.aarav_mouth, state.aarav_blink, t);
  setChar('priya', state.priya_emotion, state.priya_mouth, state.priya_blink, t);
  document.getElementById('aarav-phone').setAttribute('opacity', state.show_phone ? '1' : '0.15');
  const aBob = state.speaker === 'AARAV' ? Math.sin(t * 9) * 3 : 0;
  const pBob = state.speaker === 'PRIYA' ? Math.sin(t * 9) * 3 : 0;
  document.getElementById('aarav').setAttribute('transform', 'translate(690,' + (825 + aBob).toFixed(1) + ')');
  document.getElementById('priya').setAttribute('transform', 'translate(295,' + (840 + pBob).toFixed(1) + ')');

  // Camera pan/zoom transform (exact reference framing)
  const ease = 1 - Math.pow(1 - Math.min(1, Math.max(0, prog)), 3);
  let s = 1.0, tx = 0, ty = 0;
  if (comp === 'right_focus') {
    s = 1.38 + 0.05 * ease;
    tx = -410; ty = -260;
  } else if (comp === 'left_focus') {
    s = 1.40 + 0.05 * ease;
    tx = 80; ty = -280;
  } else if (comp === 'whiteboard_zoom') {
    s = 1.56 + 0.05 * ease;
    tx = -260; ty = -200;
  } else if (comp === 'laptop_zoom') {
    s = 1.72 + 0.05 * ease;
    tx = 20; ty = -1030;
  } else if (comp === 'prop_parchi') {
    s = 2.0 + 0.05 * ease;
    tx = -1180; ty = -1520;
  } else if (comp === 'door_entry') {
    s = 1.38 + 0.04 * ease;
    tx = -460; ty = -260;
  } else {
    s = 1.0 + 0.03 * ease;
    tx = -14 * ease; ty = -16 * ease;
  }
  const driftX = Math.sin(t * 1.6) * 3.5;
  const driftY = Math.cos(t * 1.4) * 2.5;
  document.getElementById('world').style.transform =
    'translate(' + (tx + driftX).toFixed(1) + 'px,' + (ty + driftY).toFixed(1) + 'px) scale(' + s.toFixed(4) + ')';

  // Poll overlay
  const isPoll = comp === 'poll_end';
  document.getElementById('dim-overlay').style.opacity = isPoll ? '1' : '0';
  const pl = document.getElementById('poll-layer');
  pl.style.display = isPoll ? 'flex' : 'none';
  if (isPoll) {
    document.getElementById('poll-l').textContent = state.poll_left || 'PARCHI CHAOS';
    document.getElementById('poll-r').textContent = state.poll_right || 'CUSTOM CRM';
    document.getElementById('poll-arrow').style.transform = 'translateY(' + (Math.sin(t * 6) * 9).toFixed(1) + 'px)';
  }

  // Speaker pill & subtitle
  const spk = state.speaker || 'AARAV';
  const pill = document.getElementById('speaker-pill');
  pill.textContent = spk;
  pill.style.background = spk === 'PRIYA' ? '#4ADE80' : (spk === 'SHARMA JI' ? '#FB923C' : '#FACC15');
  document.getElementById('subtitle').innerHTML = state.subtitle_html || '';
};
</script>
</body>
</html>
"""


def _whisper_word_times(vo_wav: Path, beats: list[dict[str, Any]]) -> tuple[list[tuple[str, float, float]], str]:
    from reelmachine import timing
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("tiny", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(vo_wav), word_timestamps=True)
        items = timing.from_whisper(list(segs))
        if items:
            return items, "faster-whisper"
    except Exception:
        pass
    items = []
    for b in beats:
        items.extend(timing.word_times(b.get("cap") or b.get("vo", ""), float(b.get("start", 0.0)), float(b.get("dur", 3.0))))
    return items, "proportional"


def _mouth_shape_at(t: float, word_items: list[tuple[str, float, float]], emotion: str) -> str:
    for w, t0, t1 in word_items:
        if t0 <= t <= t1:
            wl = w.lower()
            if any(ch in wl for ch in ("o", "u", "0")):
                return "O"
            if any(ch in wl for ch in ("a", "e", "i")):
                return "wide" if (int(t * 15) % 2 == 0) else "open"
            return "open"
    return "smile" if emotion in ("happy", "excited") else "closed"


def _subtitle_html(t: float, word_items: list[tuple[str, float, float]], fallback_cap: str) -> str:
    active_idx = -1
    for idx, (_, t0, t1) in enumerate(word_items):
        if t0 <= t <= t1:
            active_idx = idx
            break
    if active_idx < 0:
        return fallback_cap
    win_start = (active_idx // 5) * 5
    chunk = word_items[win_start:win_start + 5]
    parts = []
    for idx, (w, _, _) in enumerate(chunk):
        esc = w.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if (win_start + idx) == active_idx:
            parts.append(f'<span class="active-word">{esc}</span>')
        else:
            parts.append(esc)
    return " ".join(parts)


def _synth_sfx_and_mix(vo_wav: Path, cut_times: list[float], total_dur: float, out_wav: Path, music_path: Path | None = None) -> None:
    sr = 44100
    n_samples = max(1, int(total_dur * sr))
    with wave.open(str(vo_wav), "rb") as wf:
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() > 1:
            raw = raw.reshape(-1, wf.getnchannels()).mean(axis=1)
    mix = np.zeros(n_samples, dtype=np.float32)
    m_len = min(len(raw), n_samples)
    mix[:m_len] += raw[:m_len]
    for ct in cut_times:
        s0 = int(ct * sr)
        sfx_n = int(0.12 * sr)
        if s0 + sfx_n < n_samples:
            tt = np.arange(sfx_n, dtype=np.float32) / sr
            env = np.exp(-24.0 * tt)
            mix[s0:s0 + sfx_n] += 0.11 * env * np.sin(2 * np.pi * (420.0 + 680.0 * tt) * tt)
    if music_path and music_path.exists():
        tmp_m = out_wav.with_suffix(".bgm.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", str(music_path), "-t", str(total_dur), "-ar", str(sr), "-ac", "1", str(tmp_m)], check=True)
        with wave.open(str(tmp_m), "rb") as mf:
            m_raw = np.frombuffer(mf.readframes(mf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        ml = min(len(m_raw), n_samples)
        mix[:ml] += 0.10 * m_raw[:ml]
        tmp_m.unlink(missing_ok=True)
    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.95:
        mix = mix * (0.95 / peak)
    pcm = (np.clip(mix, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def render_svg_cartoon(script: dict[str, Any], vo_wav: str | Path, out_mp4: str | Path, work_dir: str | Path | None = None, cfg: dict[str, Any] | None = None) -> Path:
    vo_path = Path(vo_wav)
    out_path = Path(out_mp4)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    beats = list(script.get("beats") or [])
    cur_t = 0.0
    for b in beats:
        b.setdefault("start", round(cur_t, 3))
        b.setdefault("dur", 3.0)
        cur_t = float(b["start"]) + float(b["dur"])
    total_dur = max(4.0, cur_t)

    compositions = ["right_focus", "whiteboard_zoom", "two_shot", "prop_parchi", "laptop_zoom", "door_entry", "left_focus"]
    shots: list[dict[str, Any]] = []
    comp_idx = 0
    for b in beats:
        st, du = float(b["start"]), float(b["dur"])
        n_sub = max(1, int(math.ceil(du / 3.6)))
        sub_d = du / n_sub
        explicit_comp = b.get("composition")
        for k in range(n_sub):
            shots.append({
                "beat": b,
                "start": st + k * sub_d,
                "dur": sub_d,
                "composition": explicit_comp if (explicit_comp and (k == 0 or explicit_comp == "poll_end")) else compositions[comp_idx % len(compositions)],
            })
            comp_idx += 1

    word_items, align_backend = _whisper_word_times(vo_path, beats)
    root_dir = Path(__file__).resolve().parent
    music_files = sorted((root_dir / "music").glob("*.mp3")) + sorted((root_dir / "music").glob("*.wav"))
    cut_times = [s["start"] for s in shots[1:]]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        html_path = tmp_dir / "scene.html"
        html_path.write_text(HTML_TEMPLATE, encoding="utf-8")
        mixed_wav = tmp_dir / "mixed.wav"
        _synth_sfx_and_mix(vo_path, cut_times, total_dur, mixed_wav, music_files[0] if music_files else None)

        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "image2pipe", "-vcodec", "mjpeg", "-r", str(FPS), "-i", "-",
                "-i", str(mixed_wav),
                "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                str(out_path),
            ],
            stdin=subprocess.PIPE,
        )

        total_frames = int(round(total_dur * FPS))
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            page.goto(html_path.as_uri(), wait_until="load")

            s_idx = 0
            for fi in range(total_frames):
                t = fi / FPS
                while s_idx + 1 < len(shots) and t >= shots[s_idx + 1]["start"]:
                    s_idx += 1
                sh = shots[s_idx]
                bt = sh["beat"]
                lt = max(0.0, t - sh["start"])
                prog = lt / max(0.1, sh["dur"])
                spk = str(bt.get("speaker") or "AARAV").upper()
                emo = str(bt.get("emotion") or "neutral")
                mouth = _mouth_shape_at(t, word_items, emo)
                data = bt.get("data") or {}
                state = {
                    "t": round(t, 3),
                    "lt": round(lt, 3),
                    "prog": round(prog, 4),
                    "comp": sh["composition"],
                    "speaker": spk,
                    "aarav_emotion": emo if spk == "AARAV" else ("shock" if sh["composition"] == "whiteboard_zoom" else "neutral"),
                    "priya_emotion": emo if spk == "PRIYA" else ("shock" if sh["composition"] == "whiteboard_zoom" else "neutral"),
                    "aarav_mouth": mouth if spk == "AARAV" else "closed",
                    "priya_mouth": mouth if spk == "PRIYA" else "closed",
                    "sharma_mouth": mouth if spk == "SHARMA JI" else "closed",
                    "aarav_blink": (t % 3.7) < 0.14,
                    "priya_blink": ((t + 1.4) % 4.1) < 0.14,
                    "show_phone": bt.get("prop") == "phone_100" or spk == "AARAV",
                    "lap_kicker": str(bt.get("h2") or "28 MISSED KOT / MO")[:20],
                    "lap_big": str(data.get("value") or bt.get("h1") or "₹42,000")[:16],
                    "lap_sub": str(data.get("text") or data.get("label") or "PARCHI FAIL!")[:22],
                    "poll_left": str(data.get("left_choice") or "PARCHI CHAOS"),
                    "poll_right": str(data.get("right_choice") or "CUSTOM CRM"),
                    "subtitle_html": _subtitle_html(t, word_items, str(bt.get("cap") or "")),
                }
                page.evaluate("window.__renderFrame", state)
                ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            browser.close()

        ff.stdin.close()
        rc = ff.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg exited {rc}")

    manifest = {
        "renderer": "puppet",
        "style": "toon_svg_render",
        "route_id": script.get("route_id") or "R2",
        "route_name": script.get("route_name") or "toon_2d",
        "video": str(out_path),
        "duration_sec": round(total_dur, 2),
        "word_alignment": align_backend,
        "references_used": script.get("references_used") or [],
        "cut_count": len(shots),
        "voice_backend": (cfg or {}).get("tts", {}).get("backend", "elevenlabs_web"),
    }
    (out_path.parent / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return out_path
