from __future__ import annotations

from time import perf_counter

from services.api.app.game_rules.models import SlotState, TileState
from services.api.app.game_rules.slot import SlotBuffer


def run_performance_smoke(iterations: int = 200) -> dict[str, float | int | str]:
    started_at = perf_counter()
    for run in range(iterations):
        slot = SlotBuffer(SlotState(capacity=7, match_count=3))
        for index in range(3):
            slot.apply_click(
                TileState(
                    tile_id=f"tile_{run}_{index}",
                    type="bamboo_1",
                    x=index * 80,
                    y=run,
                    layer=0,
                    z_index=index,
                )
            )
    elapsed_ms = (perf_counter() - started_at) * 1000
    return {
        "status": "passed",
        "iterations": iterations,
        "elapsed_ms": elapsed_ms,
    }


if __name__ == "__main__":
    print(run_performance_smoke())
