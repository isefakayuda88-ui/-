export interface TileSkin {
  background: string;
  text: string;
  highlight: string;
}

export function loadTileSkin(theme = 'mahjong-default'): TileSkin {
  if (theme === 'festival') {
    return { background: '#fef3c7', text: '#7c2d12', highlight: '#ef4444' };
  }
  return { background: '#f8fafc', text: '#111827', highlight: '#22c55e' };
}
