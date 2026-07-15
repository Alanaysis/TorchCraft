"""Output formatting utilities."""

from ..engine.progress import StageStatus


def format_result(result, stage_id: str = None):
    """Format verification result for display."""
    lines = []
    if stage_id:
        lines.append(f"Stage: {stage_id}")
    lines.append(f"Result: {'PASS' if result.success else 'FAIL'}")
    if result.warnings:
        lines.append(f"\nWarnings ({len(result.warnings)}):")
        for w in result.warnings:
            lines.append(f"  ⚠ {w}")
    if result.errors:
        lines.append(f"\nErrors ({len(result.errors)}):")
        for e in result.errors:
            lines.append(f"  ✗ {e}")
    if result.output:
        lines.append(f"\nOutput:")
        for line in result.output.strip().split("\n"):
            lines.append(f"  {line}")
    if result.metrics:
        lines.append(f"\nMetrics:")
        for k, v in result.metrics.items():
            lines.append(f"  {k}: {v}")
    return "\n".join(lines)


def format_progress(progress, all_stages):
    """Format overall progress for display."""
    lines = []
    lines.append(f"User: {progress.user_id}")
    lines.append(f"Current stage: {progress.current_stage or 'None'}")
    lines.append("")

    total = len(all_stages)
    completed = sum(1 for s in all_stages if progress.get_stage_status(s.id) == StageStatus.COMPLETED)
    in_progress = sum(1 for s in all_stages if progress.get_stage_status(s.id) == StageStatus.IN_PROGRESS)
    available = sum(1 for s in all_stages if progress.get_stage_status(s.id) == StageStatus.AVAILABLE)
    locked = sum(1 for s in all_stages if progress.get_stage_status(s.id) == StageStatus.LOCKED)

    lines.append(f"Progress: {completed}/{total} completed")
    lines.append(f"  In progress: {in_progress}")
    lines.append(f"  Available: {available}")
    lines.append(f"  Locked: {locked}")
    lines.append("")

    # Group by module
    modules = {}
    for stage in all_stages:
        mod = stage.module
        if mod not in modules:
            modules[mod] = []
        modules[mod].append(stage)

    for mod, stages in modules.items():
        lines.append(f"[{mod}]")
        for stage in stages:
            status = progress.get_stage_status(stage.id)
            status_str = {
                StageStatus.COMPLETED: "✓",
                StageStatus.IN_PROGRESS: "▸",
                StageStatus.AVAILABLE: "○",
                StageStatus.LOCKED: "●",
            }[status]
            lines.append(f"  {status_str} {stage.id}: {stage.name} ({stage.difficulty})")
        lines.append("")

    return "\n".join(lines)


def format_stages(stages, filter_module: str = None, filter_difficulty: str = None):
    """Format stage list for display."""
    lines = []
    for stage in stages:
        if filter_module and stage.module != filter_module:
            continue
        if filter_difficulty and stage.difficulty != filter_difficulty:
            continue
        prereqs = f" (prereqs: {', '.join(stage.prerequisites)})" if stage.prerequisites else ""
        lines.append(f"  {stage.id}: {stage.name} [{stage.difficulty}]{prereqs}")
    return "\n".join(lines)
