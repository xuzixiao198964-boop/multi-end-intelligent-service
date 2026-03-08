"""
Route request by type: conversation -> DeepSeek, image -> img_web_site, video -> Sora, programming -> PC agent.
On failure / video complete: trigger PC debug (wireshark, vlc, console).
"""
# TODO: implement
# - deepseek.chat(text) with retry
# - img_web_site.create_task(prompt), poll, on fail trigger PC capture + console
# - sora.generate(prompt), then send PC VLC verify instruction
# - pc_agent.forward(device_id, task), wait for result + optional debug
# - aggregate result + debug_summary, push to mobile (WebSocket or poll)
pass
