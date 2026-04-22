from aiogram import Router
from . import start, dictionary, search, feedback

def get_routers() -> list[Router]:
    return [
        start.router,
        dictionary.router,
        feedback.router,
        search.router  # search router should be last as it catches all text
    ]
