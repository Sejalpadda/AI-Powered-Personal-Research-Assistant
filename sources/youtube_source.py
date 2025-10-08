import yt_dlp
from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
    NoTranscriptFound,
)


def fetch_transcript(video_id):
    """
    Try to fetch transcript (compatible with different versions of youtube-transcript-api).
    """
    try:
        # ✅ Newer versions support classmethod directly
        return YouTubeTranscriptApi.get_transcript(video_id, languages=["en", "en-US", "en-GB"])
    except AttributeError:
        # ✅ Older versions require instantiating the class
        api = YouTubeTranscriptApi()
        return api.get_transcript(video_id, languages=["en", "en-US", "en-GB"])


def fetch_youtube(topic, max_results=1):
    """
    Search YouTube for the topic, fetch transcript if available.
    Returns (text, video_url)
    - If transcript exists → transcript
    - If only auto-captions → auto transcript
    - If no captions → fallback to title + description
    """

    try:
        # --- Search with yt-dlp ---
        ydl_opts = {"quiet": True, "extract_flat": True, "skip_download": True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            search_url = f"ytsearch{max_results}:{topic}"
            info = ydl.extract_info(search_url, download=False)
            if "entries" not in info or len(info["entries"]) == 0:
                return "No videos found.", None

            video = info["entries"][0]
            video_id = video["id"]
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            title = video.get("title", "Unknown Title")
            description = video.get("description", "")

        # --- Try normal transcript ---
        try:
            transcript_data = fetch_transcript(video_id)
            transcript_text = " ".join([entry["text"] for entry in transcript_data])
            return transcript_text, video_url

        # --- Try auto-generated transcript ---
        except (TranscriptsDisabled, NoTranscriptFound):
            try:
                transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
                auto_transcript = transcript_list.find_generated_transcript(["en"])
                transcript_data = auto_transcript.fetch()
                transcript_text = " ".join([entry["text"] for entry in transcript_data])
                return transcript_text, video_url
            except Exception:
                pass

        # --- Fallback: return metadata ---
                # --- Fallback: return metadata ---
        fallback_text = (
            f"Transcript not available.\n\n"
            f"**Video Title:** {title}\n"
            f"**Video URL:** {video_url}\n"
            f"**Description:**\n{description or 'Unavailable.'}"
        )
        return fallback_text, video_url


    except Exception as e:
        return f"Error fetching YouTube content: {str(e)}", None

