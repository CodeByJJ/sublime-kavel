"""Sublime Text 4 plugin for authoring and validating AI video shot specifications."""

from __future__ import annotations

import json
import re
import webbrowser
from typing import Any, Dict, List, Tuple

try:
    import sublime
    import sublime_plugin
except ImportError:  # Allows running unit tests outside Sublime Text
    sublime = None
    sublime_plugin = None

VALID_CAMERA_MOVES = {
    "static",
    "dolly-in",
    "dolly-out",
    "pan-left",
    "pan-right",
    "tilt-up",
    "tilt-down",
    "orbit",
    "tracking",
    "handheld",
}
VALID_ASPECT_RATIOS = {"16:9", "9:16", "1:1", "4:3", "21:9"}


def build_shot_spec(
    subject: str = "Cinematic golden-hour coastal highway aerial view",
    camera_move: str = "dolly-in",
    aspect_ratio: str = "16:9",
    duration_sec: int = 6,
    audio_cue: str = "Warm ambient synth swell with subtle ocean waves",
) -> Dict[str, Any]:
    """Build a structured AI video shot specification JSON object."""
    return {
        "schema": "kavel.shot-spec/v1",
        "subject": subject,
        "camera": {
            "move": camera_move,
            "lens_mm": 35,
            "motion_strength": 0.65,
        },
        "frame": {
            "aspect_ratio": aspect_ratio,
            "resolution": "4k",
            "fps": 24,
            "duration_sec": duration_sec,
        },
        "audio": {
            "enabled": True,
            "cue": audio_cue,
        },
        "docs": "https://www.kavel.ai/api-reference",
    }


def validate_shot_spec(raw_text: str) -> Tuple[bool, List[str]]:
    """Validate a JSON string against the Kavel shot specification contract."""
    errors: List[str] = []
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        return False, [f"Invalid JSON at line {exc.lineno}, col {exc.colno}: {exc.msg}"]

    if not isinstance(data, dict):
        return False, ["Root value must be a JSON object."]

    subject = data.get("subject")
    if not isinstance(subject, str) or len(subject.strip()) < 4:
        errors.append("Field 'subject' must be a non-empty string (at least 4 chars).")

    camera = data.get("camera")
    if not isinstance(camera, dict):
        errors.append("Field 'camera' must be an object.")
    else:
        move = camera.get("move")
        if move not in VALID_CAMERA_MOVES:
            errors.append(
                f"Field 'camera.move' must be one of: {', '.join(sorted(VALID_CAMERA_MOVES))}."
            )

    frame = data.get("frame")
    if not isinstance(frame, dict):
        errors.append("Field 'frame' must be an object.")
    else:
        ar = frame.get("aspect_ratio")
        if ar not in VALID_ASPECT_RATIOS:
            errors.append(
                f"Field 'frame.aspect_ratio' must be one of: {', '.join(sorted(VALID_ASPECT_RATIOS))}."
            )
        dur = frame.get("duration_sec")
        if not isinstance(dur, (int, float)) or dur < 1 or dur > 60:
            errors.append("Field 'frame.duration_sec' must be a number between 1 and 60.")

    return len(errors) == 0, errors


def markdown_to_shotlist(markdown_text: str) -> Dict[str, Any]:
    """Parse Markdown scene headings (## Scene ...) into a multi-shot JSON storyboard."""
    shots: List[Dict[str, Any]] = []
    sections = re.split(r"(?m)^##\s+", markdown_text)
    for idx, section in enumerate(sections[1:], start=1):
        lines = [line.strip() for line in section.splitlines() if line.strip()]
        if not lines:
            continue
        heading = lines[0]
        body = " ".join(lines[1:]) if len(lines) > 1 else heading
        camera = "dolly-in"
        for move in VALID_CAMERA_MOVES:
            if move in body.lower():
                camera = move
                break
        shots.append(
            {
                "index": idx,
                "scene": heading,
                "spec": build_shot_spec(subject=body, camera_move=camera),
            }
        )
    return {
        "schema": "kavel.shotlist/v1",
        "shot_count": len(shots),
        "shots": shots,
    }


if sublime_plugin is not None:

    class KavelInsertShotSpecCommand(sublime_plugin.TextCommand):
        """Insert a structured Kavel AI video shot specification JSON block."""

        def run(self, edit: Any) -> None:
            payload = json.dumps(build_shot_spec(), indent=2) + "\n"
            for region in self.view.sel():
                self.view.replace(edit, region, payload)
            sublime.status_message("Kavel: Inserted AI video shot specification JSON.")

    class KavelValidateShotSpecCommand(sublime_plugin.TextCommand):
        """Validate the current buffer as a Kavel shot specification."""

        def run(self, edit: Any) -> None:  # noqa: ARG002
            content = self.view.substr(sublime.Region(0, self.view.size()))
            ok, errors = validate_shot_spec(content)
            window = self.view.window()
            if ok:
                sublime.status_message("Kavel: Shot specification is valid.")
                return
            msg = "Kavel Shot Spec Validation Errors:\n- " + "\n- ".join(errors)
            if window is not None:
                panel = window.create_output_panel("kavel_validation")
                panel.run_command("append", {"characters": msg + "\n"})
                window.run_command("show_panel", {"panel": "output.kavel_validation"})
            sublime.status_message(f"Kavel: {len(errors)} validation error(s) found.")

    class KavelMarkdownToShotlistCommand(sublime_plugin.TextCommand):
        """Convert Markdown scene sections (## headings) to a JSON shotlist view."""

        def run(self, edit: Any) -> None:  # noqa: ARG002
            content = self.view.substr(sublime.Region(0, self.view.size()))
            shotlist = markdown_to_shotlist(content)
            window = self.view.window()
            if window is None:
                return
            out_view = window.new_file()
            out_view.set_scratch(True)
            out_view.set_name("kavel-shotlist.json")
            out_view.assign_syntax("Packages/JSON/JSON.sublime-syntax")
            out_view.run_command(
                "append", {"characters": json.dumps(shotlist, indent=2) + "\n"}
            )
            sublime.status_message(
                f"Kavel: Exported {shotlist['shot_count']} scene(s) to JSON shotlist."
            )

    class KavelOpenDocsCommand(sublime_plugin.WindowCommand):
        """Open the Kavel OpenAPI and MCP developer documentation."""

        def run(self) -> None:
            webbrowser.open("https://www.kavel.ai/api-reference")
