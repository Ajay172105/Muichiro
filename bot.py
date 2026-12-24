"""MuichiroXMusic Telegram bot entrypoint.

Builds the python-telegram-bot Application and registers all command,
message, callback, and chat-member handlers from the organized packages.
"""

# Authorised by NyxLuciferX02

import os

from telegram import BotCommand
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    ChatMemberHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

# core.config calls load_dotenv() before database/client modules read env vars.
from core.config import BOT_TOKEN
from event_handlers.welcome import (
    debug_updates,
    setwelcome,
    welcome_new_members,
    welcome_toggle,
)
from features.demonslayer_hunt import (
    balance_command,
    buy_command,
    ensure_group_scheduler,
    equip_badge_command,
    guess_,
    huntstats_command,
    inventory_command,
    profile_command,
    start_all_hunts_command,
    store_button_callback,
    store_command,
    testhunt_command,
    top5_command,
)
from games.chess_game import chess_callback, chess_command, endchess_command
from games.chessbot import (
    chessbot_callback,
    chessbot_command,
    endchessbot_command,
)
from games.connect4bot import (
    connect4bot_callback,
    connect4bot_command,
    endconnect4bot_command,
)
from games.connect_4 import (
    connect4_callback,
    connect4_command,
    endconnect4_command,
)
from games.rock_paper_scissors import (
    end_rps_command,
    rps_callback,
    rps_command,
)
from games.rpsbot import endrpsbot_command, rpsbot_callback, rpsbot_command
from games.tic_tac_toe import ttt_callback, ttt_command
from games.tttbot import endtttbot_command, tttbot_callback, tttbot_command
from games.uno import enduno_command, uno_callback, uno_command
from handlers.admin import groups_command, sendall, users_command
from handlers.ai_chat import (
    chat,
    creset,
    mood_command,
    personality_command,
    personality_mood_callback,
)
from handlers.awards import awards_command
from handlers.moderation import (
    admins_handler,
    ban,
    demote_handler,
    mute_handler,
    promote_handler,
    unban_handler,
    unmute_handler,
)
from handlers.mystery import guess, mystery_command, reveal
from handlers.solver import solve
from handlers.start_menu import button_callback, help_command, start
from handlers.tagall import stoptag, tagall
from handlers.tracking import (
    bot_membership_update,
    left_member,
    new_members,
    passive_group_tracker,
    save_bot_chat,
    track_bot_groups,
    track_group_activity,
)
from handlers.translate import translate
from handlers.utilities import id, sticker_reply, time_command, user_id_handler, weather
from music.handlers import get_handlers as get_music_handlers

app = None


async def post_init(application):
    """Register a polished Telegram command menu after the application starts."""
    commands = [
        BotCommand("start", "Open Muichiro's main menu"),
        BotCommand("help", "Open help & commands"),
        BotCommand("musicconnection", "Owner: change global music source"),
        BotCommand("play", "Play music in voice chat"),
        BotCommand("audio", "Get a song as audio"),
        BotCommand("pause", "Pause music"),
        BotCommand("resume", "Resume music"),
        BotCommand("skip", "Skip the current track"),
        BotCommand("stop", "Stop music & clear queue"),
        BotCommand("queue", "View the music queue"),
        BotCommand("time", "Show the current time"),
        BotCommand("weather", "Check the weather"),
        BotCommand("personality", "Choose my personality"),
        BotCommand("mood", "Choose my mood"),
        BotCommand("creset", "Reset AI chat history"),
    ]

    try:
        await application.bot.set_my_commands(commands)
        print("Command Menu Loaded ✅")
    except Exception as e:
        print(f"Command Menu Error: {e}")


def register_handlers(application: Application) -> None:
    """Attach all bot handlers preserving original groups and ordering."""
    # Debug / welcome / membership / passive tracking
    # Keep verbose update logging opt-in to avoid SQLite write amplification on Render.
    if os.getenv("DEBUG_UPDATES", "").strip().lower() in {"1", "true", "yes"}:
        application.add_handler(MessageHandler(filters.ALL, debug_updates), group=-1)
    application.add_handler(CommandHandler("setwelcome", setwelcome))
    application.add_handler(CommandHandler("welcome", welcome_toggle))
    application.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new_members),
        group=-2,
    )
    application.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, save_bot_chat),
        group=2,
    )
    application.add_handler(
        ChatMemberHandler(bot_membership_update, ChatMemberHandler.MY_CHAT_MEMBER)
    )
    application.add_handler(
        ChatMemberHandler(track_bot_groups, ChatMemberHandler.MY_CHAT_MEMBER)
    )
    application.add_handler(
        MessageHandler(filters.ChatType.GROUPS, passive_group_tracker),
        group=-100,
    )

    # Core menus
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    # Music / VC handlers (callback prefix: "music:")
    for music_handler in get_music_handlers():
        application.add_handler(music_handler)

    # AI chat & personality/mood controls
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    # Utilities & moderation
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("id", id))
    application.add_handler(CommandHandler("weather", weather))
    application.add_handler(CommandHandler("ban", ban))
    application.add_handler(mute_handler)
    application.add_handler(unmute_handler)
    application.add_handler(user_id_handler)
    application.add_handler(unban_handler)
    application.add_handler(admins_handler)
    application.add_handler(promote_handler)
    application.add_handler(demote_handler)

    # Activity tracking, stickers, tagall
    application.add_handler(
        MessageHandler(filters.ALL & ~filters.COMMAND, track_group_activity),
        group=-10,
    )
    application.add_handler(MessageHandler(filters.Sticker.ALL, sticker_reply))
    application.add_handler(CommandHandler("tagall", tagall))
    application.add_handler(CommandHandler("stoptag", stoptag))

    # Tic-Tac-Toe, translate, awards, inline callbacks
    application.add_handler(CommandHandler("ttt", ttt_command))
    application.add_handler(CommandHandler("tr", translate))
    application.add_handler(CommandHandler("awards", awards_command))
    application.add_handler(
        CallbackQueryHandler(
            personality_mood_callback,
            pattern=r"^user_(personality|mood)_",
        )
    )
    application.add_handler(
        CallbackQueryHandler(
            button_callback,
            pattern=r"^help_|main_menu",
        )
    )

    # Connect 4 (vs bot)
    application.add_handler(CommandHandler("connect4bot", connect4bot_command))
    application.add_handler(CommandHandler("endconnect4bot", endconnect4bot_command))
    application.add_handler(CallbackQueryHandler(connect4bot_callback, pattern=r"^c4"))

    # Demon Slayer Hunt feature
    application.add_handler(
        CallbackQueryHandler(
            store_button_callback,
            pattern=r"^slayer_(inventory|equip_help|store)$",
        )
    )
    application.add_handler(CommandHandler("g", guess_))
    application.add_handler(CommandHandler("top5", top5_command))
    application.add_handler(CommandHandler("balance", balance_command))
    application.add_handler(
        MessageHandler(filters.ALL, ensure_group_scheduler),
        group=-5,
    )
    application.add_handler(CommandHandler("huntstats", huntstats_command))
    application.add_handler(CommandHandler("testhunt", testhunt_command))
    application.add_handler(CommandHandler("startallhunts", start_all_hunts_command))
    application.add_handler(CommandHandler("store", store_command))
    application.add_handler(CommandHandler("buy", buy_command))
    application.add_handler(CommandHandler("inventory", inventory_command))
    application.add_handler(CommandHandler("equipbadge", equip_badge_command))
    application.add_handler(CommandHandler("profile", profile_command))

    # Remaining Tic-Tac-Toe callback & member join/leave tracking
    application.add_handler(
        CallbackQueryHandler(ttt_callback, pattern=r"^ttt_(join|move|cancel):")
    )
    application.add_handler(
        MessageHandler(filters.StatusUpdate.LEFT_CHAT_MEMBER, left_member)
    )
    application.add_handler(
        MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, new_members)
    )

    # Admin, solver, users/groups
    application.add_handler(CommandHandler("sendall", sendall))
    application.add_handler(CommandHandler("solve", solve))
    application.add_handler(CommandHandler("users", users_command))

    # Multiplayer & bot games
    application.add_handler(CommandHandler("rps", rps_command))
    application.add_handler(CommandHandler("endrps", end_rps_command))
    application.add_handler(
        CallbackQueryHandler(rps_callback, pattern=r"^rps_(join|move:|next|cancel)")
    )

    application.add_handler(CommandHandler("uno", uno_command))
    application.add_handler(CommandHandler("enduno", enduno_command))
    application.add_handler(CallbackQueryHandler(uno_callback, pattern=r"^uno_"))

    application.add_handler(CommandHandler("connect4", connect4_command))
    application.add_handler(CommandHandler("endconnect4", endconnect4_command))
    application.add_handler(
        CallbackQueryHandler(connect4_callback, pattern=r"^c4_(join|move|cancel):")
    )

    application.add_handler(CommandHandler("chess", chess_command))
    application.add_handler(CommandHandler("endchess", endchess_command))
    application.add_handler(
        CallbackQueryHandler(chess_callback, pattern=r"^chess_(join|move|cancel):")
    )

    application.add_handler(CommandHandler("chessbot", chessbot_command))
    application.add_handler(CommandHandler("endchessbot", endchessbot_command))
    application.add_handler(CallbackQueryHandler(chessbot_callback, pattern=r"^cb_"))

    application.add_handler(CommandHandler("tttbot", tttbot_command))
    application.add_handler(CommandHandler("endtttbot", endtttbot_command))
    application.add_handler(CallbackQueryHandler(tttbot_callback, pattern=r"^tttb_"))

    application.add_handler(CommandHandler("rpsbot", rpsbot_command))
    application.add_handler(CommandHandler("endrpsbot", endrpsbot_command))
    application.add_handler(CallbackQueryHandler(rpsbot_callback, pattern=r"^rpsb_"))

    # Chat reset, groups, personality/mood, mystery game
    application.add_handler(CommandHandler("creset", creset))
    application.add_handler(CommandHandler("groups", groups_command))
    application.add_handler(CommandHandler("personality", personality_command))
    application.add_handler(CommandHandler("mood", mood_command))
    application.add_handler(CommandHandler("mystery", mystery_command))
    application.add_handler(CommandHandler("guess", guess))
    application.add_handler(CommandHandler("reveal", reveal))


def main():
    global app

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .updater(None)
        .post_init(post_init)
        .build()
    )

    register_handlers(app)

    print("Database Loaded ✅")
    print("Handlers Loaded ✅")
    print("Webhook mode ready 🌐")
    print("Demonslayer hunt ready")
    return app


if __name__ == "__main__":
    main()
