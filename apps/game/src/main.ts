import './styles.css';

import { MockGameGateway } from './api/mockGateway';
import { AnimationScheduler } from './animation/scheduler';
import { loadTileSkin } from './assets/skinLoader';
import { ClickQueue } from './input/clickQueue';
import { CanvasBoardRenderer } from './rendering/canvasRenderer';
import { canClickTile } from './rules/coverDetector';
import { CompletionReporter } from './network/completionReporter';
import { GameStore } from './state/gameStore';
import { SlotController } from './slot/slotController';
import { MoveRecorder } from './telemetry/moveRecorder';
import { modalCopyForStatus } from './ui/modalController';

const root = document.querySelector<HTMLDivElement>('#app');
if (!root) {
  throw new Error('app root missing');
}

root.innerHTML = `
  <main class="game-shell">
    <header class="topbar">
      <strong>麻将胡了</strong>
      <span data-status>启动中</span>
    </header>
    <section class="board-wrap">
      <canvas data-board width="540" height="960"></canvas>
      <div class="modal" data-modal><div class="modal-panel" data-modal-copy></div></div>
    </section>
    <footer class="slotbar" data-slotbar></footer>
  </main>
`;

const canvas = root.querySelector<HTMLCanvasElement>('[data-board]');
const slotbar = root.querySelector<HTMLDivElement>('[data-slotbar]');
const statusText = root.querySelector<HTMLElement>('[data-status]');
const modal = root.querySelector<HTMLElement>('[data-modal]');
const modalCopy = root.querySelector<HTMLElement>('[data-modal-copy]');

if (!canvas || !slotbar || !statusText || !modal || !modalCopy) {
  throw new Error('game shell is incomplete');
}

const gateway = new MockGameGateway();
const store = new GameStore(gateway);
const renderer = new CanvasBoardRenderer(canvas, loadTileSkin());
const slots = new SlotController(store.state);
const recorder = new MoveRecorder(store.state);
const reporter = new CompletionReporter(store.state, gateway);
const clickQueue = new ClickQueue();
const scheduler = new AnimationScheduler();

function render(): void {
  renderer.draw(store.state);
  statusText.textContent = store.state.status;
  slotbar.innerHTML = Array.from({ length: store.state.config.slotCapacity })
    .map((_, index) => `<span class="slot">${store.state.slot[index]?.type ?? ''}</span>`)
    .join('');
  const copy = modalCopyForStatus(store.state.status);
  modal.classList.toggle('is-open', Boolean(copy));
  modalCopy.textContent = copy ?? '';
}

canvas.addEventListener('pointerdown', async (event) => {
  const tile = renderer.hitTest(store.state, event.clientX, event.clientY);
  if (!tile || !canClickTile(tile, store.state.tiles, store.state.config.coverThreshold)) {
    return;
  }
  if (!clickQueue.enqueue(tile.tile_id)) {
    return;
  }
  recorder.recordClick(tile);
  slots.applyClick(tile);
  scheduler.schedule(render);
  scheduler.flush();
  clickQueue.finish(tile.tile_id);

  if (store.state.tiles.every((candidate) => candidate.removed)) {
    await reporter.submit();
    render();
  }
});

void store.boot().then(render);
