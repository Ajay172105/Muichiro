Muichiro HQ monitoring + Owner Command Center patch.
See MONITORING_SETUP.txt and OWNER_HQ_UPGRADE.txt before installing.
Owner dashboard URL: /owner (requires owner credentials).
This patch does not replace music/voice.py.


MUICHIRO MUSIC PROVIDER SWITCH
------------------------------
Set ANNIE_API_KEY in Render Environment if you want to use the Annie provider.
ANNIE_BASE_URL defaults to https://api.alonexraj.shop.
HEP_MUSIC_API_KEY / HEP_MUSIC_BASE_URL continue to configure the HEP provider.

The bot owner can switch the GLOBAL provider with:
/musicconnection annie
/musicconnection hep
/musicconnection

The selected provider is stored in PostgreSQL (music_provider_settings), so it
survives bot restarts. New requests use the selected provider; tracks already
queued keep the provider they were resolved with.

Provider routing:
- /play and /audio use the selected global provider (Annie or HEP).
- /video and /vplay always use Annie, regardless of the global provider.
- /playfav keeps its existing behavior and is not changed by this upgrade.

/video downloads and sends a video to the current chat. /vplay plays an Annie
video in the group's voice chat; use /stop to end it. The /audio command sends
a normal Telegram audio file. Existing queued audio tracks retain their provider.

YOUTUBE DATA API METADATA
-------------------------
Set YOUTUBE_API_KEY in Render Environment (or your local .env). The key is read
from the environment and must not be committed to GitHub. The YouTube Data API
is used only to enrich title, channel/artist, duration, and thumbnail metadata;
it does not download media and does not replace Annie or HEP. If the key is
missing, the API quota is exhausted, or the API request fails, yt-dlp metadata
lookup remains the fallback and music playback continues through the selected
provider. Optional localization: YOUTUBE_REGION_CODE=IN and
YOUTUBE_RELEVANCE_LANGUAGE=en.

MUICHIRO WELCOME ARTWORK
------------------------
New members receive the generated Muichiro welcome card by default when no
custom welcome message/media has been configured. The image displays Name,
Username, and User ID. Existing custom /setwelcome settings remain supported.
