import React from 'react';
import type { KundliChart } from '../types';

interface Props {
  chart: KundliChart;
  styleType: 'north' | 'south';
}

// North Indian diamond chart centers for Houses 1..12 (viewBox 0 0 400 400)
const NORTH_HOUSE_POS: Record<number, { x: number; y: number; signX: number; signY: number }> = {
  1:  { x: 200, y: 100, signX: 200, signY: 165 },
  2:  { x: 100, y: 45,  signX: 100, signY: 82 },
  3:  { x: 45,  y: 100, signX: 82,  signY: 100 },
  4:  { x: 100, y: 200, signX: 165, signY: 200 },
  5:  { x: 45,  y: 300, signX: 82,  signY: 300 },
  6:  { x: 100, y: 355, signX: 100, signY: 318 },
  7:  { x: 200, y: 300, signX: 200, signY: 235 },
  8:  { x: 300, y: 355, signX: 300, signY: 318 },
  9:  { x: 355, y: 300, signX: 318, signY: 300 },
  10: { x: 300, y: 200, signX: 235, signY: 200 },
  11: { x: 355, y: 100, signX: 318, signY: 100 },
  12: { x: 300, y: 45,  signX: 300, signY: 82 },
};

// South Indian fixed sign grid: sign_id 0..11 -> [row, col] in 4x4 grid
const SOUTH_SIGN_CELL: Record<number, [number, number]> = {
  11: [0, 0], 0: [0, 1], 1: [0, 2], 2: [0, 3],
  10: [1, 0],                       3: [1, 3],
  9:  [2, 0],                       4: [2, 3],
  8:  [3, 0], 7: [3, 1], 6: [3, 2], 5: [3, 3],
};

const SIGN_SHORT = ['Ari', 'Tau', 'Gem', 'Can', 'Leo', 'Vir', 'Lib', 'Sco', 'Sag', 'Cap', 'Aqu', 'Pis'];

export const KundliChartSVG: React.FC<Props> = ({ chart, styleType }) => {
  if (styleType === 'north') {
    return (
      <svg viewBox="0 0 400 400" className="w-full max-w-[360px] mx-auto select-none">
        <defs>
          <linearGradient id="chartBg" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#1e1b4b" stopOpacity="0.65" />
            <stop offset="100%" stopColor="#0f172a" stopOpacity="0.9" />
          </linearGradient>
        </defs>
        <rect x="4" y="4" width="392" height="392" rx="10" fill="url(#chartBg)" stroke="#f59e0b" strokeWidth="2" />
        {/* Diagonals */}
        <line x1="4" y1="4" x2="396" y2="396" stroke="#f59e0b" strokeOpacity="0.65" strokeWidth="1.5" />
        <line x1="396" y1="4" x2="4" y2="396" stroke="#f59e0b" strokeOpacity="0.65" strokeWidth="1.5" />
        {/* Inner Diamond */}
        <polygon points="200,4 396,200 200,396 4,200" fill="none" stroke="#f59e0b" strokeOpacity="0.8" strokeWidth="1.5" />

        {chart.houses.map((h) => {
          const pos = NORTH_HOUSE_POS[h.house];
          const planetText = h.planets.join(' ');
          const line1 = h.planets.slice(0, 3).join(' ');
          const line2 = h.planets.slice(3).join(' ');
          return (
            <g key={h.house}>
              <text
                x={pos.signX}
                y={pos.signY}
                textAnchor="middle"
                dominantBaseline="middle"
                fill="#fbbf24"
                fontSize="11"
                fontWeight="600"
                opacity="0.85"
              >
                {h.sign_id + 1}
              </text>
              {planetText && (
                <>
                  <text
                    x={pos.x}
                    y={line2 ? pos.y - 7 : pos.y}
                    textAnchor="middle"
                    dominantBaseline="middle"
                    fill="#f8fafc"
                    fontSize="13"
                    fontWeight="700"
                  >
                    {line1}
                  </text>
                  {line2 && (
                    <text
                      x={pos.x}
                      y={pos.y + 10}
                      textAnchor="middle"
                      dominantBaseline="middle"
                      fill="#cbd5e1"
                      fontSize="12"
                      fontWeight="600"
                    >
                      {line2}
                    </text>
                  )}
                </>
              )}
            </g>
          );
        })}
      </svg>
    );
  }

  // South Indian Chart
  const cell = 96;
  const pad = 8;
  return (
    <svg viewBox="0 0 400 400" className="w-full max-w-[360px] mx-auto select-none">
      <rect x="4" y="4" width="392" height="392" rx="10" fill="#0f172a" stroke="#f59e0b" strokeWidth="2" />
      {/* Center Info Box */}
      <rect x={pad + cell} y={pad + cell} width={cell * 2} height={cell * 2} fill="#1e1b4b" fillOpacity="0.45" stroke="#f59e0b" strokeOpacity="0.5" strokeWidth="1" />
      <text x="200" y="190" textAnchor="middle" fill="#fbbf24" fontSize="14" fontWeight="700">
        {chart.name}
      </text>
      <text x="200" y="212" textAnchor="middle" fill="#94a3b8" fontSize="11">
        South Indian Style
      </text>

      {chart.houses.map((h) => {
        const [r, c] = SOUTH_SIGN_CELL[h.sign_id];
        const x = pad + c * cell;
        const y = pad + r * cell;
        const isLagna = h.house === 1;
        return (
          <g key={h.sign_id}>
            <rect
              x={x}
              y={y}
              width={cell}
              height={cell}
              fill={isLagna ? '#451a03' : 'transparent'}
              fillOpacity={isLagna ? 0.35 : 0}
              stroke="#f59e0b"
              strokeOpacity="0.55"
              strokeWidth="1"
            />
            <text x={x + 6} y={y + 15} fill="#fbbf24" fontSize="10" fontWeight="600">
              {SIGN_SHORT[h.sign_id]} {isLagna ? '• Lagna' : ''}
            </text>
            <text x={x + cell - 6} y={y + 15} textAnchor="end" fill="#64748b" fontSize="10">
              H{h.house}
            </text>
            <text
              x={x + cell / 2}
              y={y + cell / 2 + 2}
              textAnchor="middle"
              dominantBaseline="middle"
              fill="#f8fafc"
              fontSize="13"
              fontWeight="700"
            >
              {h.planets.slice(0, 3).join(' ')}
            </text>
            {h.planets.length > 3 && (
              <text
                x={x + cell / 2}
                y={y + cell / 2 + 20}
                textAnchor="middle"
                dominantBaseline="middle"
                fill="#cbd5e1"
                fontSize="12"
                fontWeight="600"
              >
                {h.planets.slice(3).join(' ')}
              </text>
            )}
          </g>
        );
      })}
    </svg>
  );
};
