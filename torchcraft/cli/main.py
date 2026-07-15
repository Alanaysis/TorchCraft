"""CLI entry point for TorchCraft."""

import typer
import os
import sys

app = typer.Typer(
    name="torchcraft",
    help="PyTorch learning platform with stage-based progression.",
    add_completion=False,
)

# Resolve paths - stages are at project root, one level above the repo root
_REPO_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STAGES_DIR = os.path.join(_REPO_DIR, "stages")
CONFIG_DIR = os.path.join(_REPO_DIR, "config")


def _get_progress_path():
    return os.path.join(os.getcwd(), ".torchcraft", "progress.json")


@app.command()
def list(
    module: str = typer.Option(None, "--module", "-m", help="Filter by module"),
    difficulty: str = typer.Option(None, "--difficulty", "-d", help="Filter by difficulty"),
    all_stages: bool = typer.Option(False, "--all", help="Show all stages including locked"),
):
    """List available stages."""
    from torchcraft.engine.stage import StageManager
    from torchcraft.engine.progress import Progress
    from torchcraft.utils.format import format_stages

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    stages = manager.get_all_stages()

    if not all_stages:
        progress = Progress.load(_get_progress_path()) or Progress(user_id="default")
        unlocked = progress.get_unlocked_stages(stages)
        stages = [s for s in stages if s.id in unlocked]

    if not stages:
        typer.echo("No stages available. Try --all to see all stages.")
        raise typer.Exit(0)

    typer.echo(format_stages(stages, module, difficulty))


@app.command()
def start(stage_id: str):
    """Start a stage."""
    from torchcraft.engine.stage import StageManager
    from torchcraft.engine.progress import Progress, StageStatus
    from torchcraft.stages.loader import CodeLoader

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    stage = manager.get_stage(stage_id)

    if not stage:
        typer.echo(f"Stage '{stage_id}' not found.")
        raise typer.Exit(1)

    progress = Progress.load(_get_progress_path()) or Progress(user_id="default")

    status = progress.get_stage_status(stage_id, manager.get_all_stages())
    if status == StageStatus.LOCKED:
        typer.echo(f"Stage '{stage_id}' is locked. Complete prerequisites first.")
        if stage.prerequisites:
            typer.echo(f"Prerequisites: {', '.join(stage.prerequisites)}")
        raise typer.Exit(1)

    progress.start_stage(stage_id)
    progress.save(_get_progress_path())

    CodeLoader.ensure_submission_dir(stage_id)
    typer.echo(f"Started stage: {stage_id} - {stage.name}")
    typer.echo(f"Description: {stage.description}")
    if stage.prerequisites:
        typer.echo(f"Prerequisites: {', '.join(stage.prerequisites)}")
    typer.echo("")
    typer.echo("Write your solution in: .torchcraft/{stage_id}/solution.py")
    typer.echo("Then run: torchcraft verify {stage_id}")


@app.command()
def show(stage_id: str):
    """Show stage details."""
    from torchcraft.engine.stage import StageManager

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    stage = manager.get_stage(stage_id)

    if not stage:
        typer.echo(f"Stage '{stage_id}' not found.")
        raise typer.Exit(1)

    typer.echo(f"Stage: {stage.id} - {stage.name}")
    typer.echo(f"Module: {stage.module}")
    typer.echo(f"Difficulty: {stage.difficulty}")
    typer.echo(f"\nDescription:\n{stage.description}")
    if stage.prerequisites:
        typer.echo(f"\nPrerequisites: {', '.join(stage.prerequisites)}")
    typer.echo("")
    typer.echo("Hints:")
    for level in sorted(stage.hints.keys()):
        typer.echo(f"  [{level}] {stage.hints[level]}")
    if stage.reference_code:
        typer.echo(f"\nReference Code:\n{stage.reference_code}")


@app.command()
def verify(stage_id: str):
    """Verify current stage solution."""
    from torchcraft.engine.stage import StageManager
    from torchcraft.engine.progress import Progress, StageStatus
    from torchcraft.engine.verify import CodeVerifier
    from torchcraft.stages.loader import CodeLoader
    from torchcraft.utils.format import format_result

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    stage = manager.get_stage(stage_id)

    if not stage:
        typer.echo(f"Stage '{stage_id}' not found.")
        raise typer.Exit(1)

    progress = Progress.load(_get_progress_path()) or Progress(user_id="default")
    status = progress.get_stage_status(stage_id, manager.get_all_stages())
    if status == StageStatus.LOCKED:
        typer.echo(f"Stage '{stage_id}' is locked.")
        raise typer.Exit(1)

    code = CodeLoader.load_code(stage_id)
    if not code:
        typer.echo(f"No solution found. Write your code to .torchcraft/{stage_id}/solution.py")
        raise typer.Exit(1)

    verifier = CodeVerifier(stage)
    result = verifier.verify(code)

    typer.echo(format_result(result, stage_id))

    if result.success:
        progress.complete_stage(stage_id, result.metrics)
        progress.save(_get_progress_path())
        typer.echo("\nStage completed!")


@app.command()
def hint(stage_id: str, level: int = typer.Option(1, "--level", "-l", help="Hint level (1-3)")):
    """Get a hint for the current stage."""
    from torchcraft.engine.stage import StageManager
    from torchcraft.engine.progress import Progress

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    stage = manager.get_stage(stage_id)

    if not stage:
        typer.echo(f"Stage '{stage_id}' not found.")
        raise typer.Exit(1)

    hints = stage.hints
    if not hints:
        typer.echo("No hints available for this stage.")
        return

    if level not in hints:
        typer.echo(f"Hint level {level} not available. Available levels: {sorted(hints.keys())}")
        return

    progress = Progress.load(_get_progress_path()) or Progress(user_id="default")
    progress.use_hint(stage_id, level)
    progress.save(_get_progress_path())

    typer.echo(f"Hint [{level}]: {hints[level]}")


@app.command()
def observe(stage_id: str):
    """Observe intermediate states for a stage."""
    from torchcraft.stages.loader import CodeLoader

    submission_dir = CodeLoader.get_submission_dir(stage_id)
    observer_file = os.path.join(submission_dir, "observer.json")

    if not os.path.exists(observer_file):
        typer.echo("No observer data available for this stage.")
        return

    import json
    with open(observer_file) as f:
        data = json.load(f)

    typer.echo(json.dumps(data, indent=2, default=str))


@app.command()
def progress():
    """Show overall learning progress."""
    from torchcraft.engine.stage import StageManager
    from torchcraft.engine.progress import Progress
    from torchcraft.utils.format import format_progress

    manager = StageManager(STAGES_DIR)
    manager.load_all()
    all_stages = manager.get_all_stages()

    progress = Progress.load(_get_progress_path()) or Progress(user_id="default")
    typer.echo(format_progress(progress, all_stages))


@app.command()
def reset(stage_id: str):
    """Reset a stage's progress."""
    from torchcraft.engine.progress import Progress, StageStatus

    progress = Progress.load(_get_progress_path()) or Progress(user_id="default")
    if stage_id in progress.stage_records:
        progress.stage_records[stage_id].status = StageStatus.AVAILABLE
        progress.stage_records[stage_id].completed_at = None
        progress.stage_records[stage_id].attempts = 0
        progress.stage_records[stage_id].hints_used = []
        progress.save(_get_progress_path())
        typer.echo(f"Stage '{stage_id}' has been reset.")
    else:
        typer.echo(f"Stage '{stage_id}' has not been started.")


if __name__ == "__main__":
    app()
