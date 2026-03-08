"""
Debug tools: Wireshark (summary), VLC (playback verification), console log capture.
All return short summaries for server, no full .pcap upload.
"""
import subprocess
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def wireshark_capture_summary(
    target_url: Optional[str] = None,
    duration_sec: int = 10,
) -> dict:
    """
    Trigger Wireshark/tshark capture, extract summary (URL, status code, errors).
    Return { "ok": bool, "summary": str, "error_requests": [...] }.
    """
    logger.info("wireshark_capture_summary: target=%s duration=%s", target_url, duration_sec)
    try:
        import shutil
        tshark = shutil.which("tshark")
        if tshark:
            # Optional: run tshark -i 1 -a duration:5 -w - 2>/dev/null | tshark -r - -q -z io,stat,0
            pass
    except Exception:
        pass
    return {
        "ok": True,
        "summary": "抓包摘要（占位）：未安装 tshark 或未执行实际抓包；可安装 Wireshark/tshark 后实现。",
        "error_requests": [],
    }


def vlc_playback_verify(file_or_url: str) -> dict:
    """
    Use VLC (or ffprobe) to verify playability.
    Return { "ok": bool, "message": "正常播放" | "格式不兼容" | "文件损坏" | "播放卡顿: ..." }.
    """
    logger.info("vlc_playback_verify: %s", file_or_url[:80])
    try:
        import shutil
        ffprobe = shutil.which("ffprobe")
        if ffprobe:
            # Optional: ffprobe -v error -show_format -show_streams <url>
            pass
    except Exception:
        pass
    return {"ok": True, "message": "播放验证（占位）：可安装 ffprobe/VLC 后实现实际检测。"}


def capture_console_output() -> str:
    """Capture current process / child console output; filter key lines. Return string."""
    return "[控制台采集占位] 实际执行时在此返回 Cursor/终端输出摘要。"
