export const allowedGameEvents = [
  'app_open',
  'level_start',
  'tile_click',
  'tile_eliminate',
  'slot_full',
  'prop_click',
  'ad_request',
  'ad_complete',
  'level_success',
  'verify_result',
  'share_click',
] as const;

export type GameEventName = (typeof allowedGameEvents)[number];

export class AnalyticsClient {
  readonly events: Array<{ event_name: GameEventName; event_payload: Record<string, unknown> }> =
    [];

  track(eventName: GameEventName, payload: Record<string, unknown>): void {
    this.events.push({ event_name: eventName, event_payload: payload });
  }
}
