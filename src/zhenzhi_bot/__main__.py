"""Entry point: ``python -m zhenzhi_bot``."""

from __future__ import annotations

import logging

from zhenzhi_bot.bot import build_application, post_init
from zhenzhi_bot.config import get_settings
from zhenzhi_bot.utils.logging import configure_logging

logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    configure_logging(settings.log_level, settings.bot_token.get_secret_value())
    logger.info("Starting zhenzhi_bot …")
    app = build_application(settings)
    app.post_init = post_init  # run DB init before polling
    app.run_polling(allowed_updates=None, close_loop=False)


if __name__ == "__main__":
    main()
