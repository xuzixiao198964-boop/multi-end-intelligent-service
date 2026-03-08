"""
PC Agent: long-lived connection to server, receive programming/deploy tasks and debug instructions,
execute Cursor / Wireshark / VLC / console capture, report results.
"""
import asyncio
import logging
from pc_agent.config import SERVER_URL, DEVICE_CODE, MEIS_TOKEN, MEIS_USERNAME, MEIS_PASSWORD
from pc_agent.connection import connect_and_loop, set_token
from pc_agent.ui_login import run_login_register_ui

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main() -> None:
    logger.info("PC Agent starting. SERVER_URL=%s DEVICE_CODE=%s", SERVER_URL, DEVICE_CODE)
    # 未配置 token 且未配置账号密码时，弹出与网页端一致的登录/注册窗口
    if not MEIS_TOKEN and not (MEIS_USERNAME and MEIS_PASSWORD):
        token = run_login_register_ui(SERVER_URL)
        if token:
            set_token(token)
            logger.info("已使用登录 token 建立用户绑定")
    asyncio.run(connect_and_loop())


if __name__ == "__main__":
    main()
